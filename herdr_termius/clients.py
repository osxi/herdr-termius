"""Finds the terminals of this user's Herdr clients.

A client belongs to the session whose directory holds the `herdr-client.log` it keeps open; the
session's API socket is `herdr.sock` in the same directory. Linux reads `/proc`, macOS asks `ps`
and `lsof`. Anything in doubt is skipped: a missing status is better than one on the wrong screen.

Known limitations:
- A hook or client with a custom socket path is not matched.
- `herdr terminal attach` and `herdr agent attach` are not treated as clients.
- A client started with an option not listed in `_is_client` is not found.
- macOS: a client's environment is not read, so a custom socket path of a client goes unnoticed,
  and a program path with spaces is not recognized.
- macOS with a `Cache`: a client that shows no log within `LOOKS` calls is not asked about again
  until the set of client processes changes.
"""

import contextlib
import logging
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple, Optional

log = logging.getLogger(__name__)

PROC = "/proc"
SOCKET_NAME = "herdr.sock"
LOG_NAME = "herdr-client.log"
TERMINAL = re.compile(r"/dev/(pts/\d+|tty\w+)")
# macOS: how often lsof is asked about the same processes while one of them shows no log.
LOOKS = 10


class Terminal(NamedTuple):
    """One client process and its tty. A reconnect often gets the same tty, not the same pid."""

    pid: int
    tty: str


class Cache:
    """What lsof said last (macOS), so that it runs only when the client processes change."""

    def __init__(self):
        self.pids = None
        self.found = []
        self.looks = 0
        self.complete = False


class _Client(NamedTuple):
    pid: int
    files: dict  # descriptor number -> path
    env: dict


def find_clients(socket_path: str) -> list[str]:
    """Return the ttys of this user's clients attached to the session behind `socket_path`."""
    return sorted({client.tty for client in find_client_processes(socket_path)})


def find_client_processes(socket_path: str, cache: Optional[Cache] = None) -> list[Terminal]:
    """Like `find_clients`, but one entry for each client process.

    Pass the same `cache` on every call when asking again and again.
    """
    if Path(socket_path).name != SOCKET_NAME:
        log.warning("custom socket path: cannot tell which clients belong to this session")
        return []
    wanted = os.path.realpath(Path(socket_path).parent)
    if sys.platform.startswith("linux"):
        found = _linux_clients()
    elif sys.platform == "darwin":
        found = _mac_clients(cache)
    else:
        log.warning("cannot find clients on this system")
        return []
    ttys = ((client.pid, _tty_in_session(client, wanted)) for client in found)
    return sorted(Terminal(pid, tty) for pid, tty in ttys if tty)


def _is_client(argv):
    """Tell a command line that attaches to a local session from the server and short commands."""
    if not argv or Path(argv[0]).name != "herdr":
        return False
    words = []
    rest = iter(argv[1:])
    for arg in rest:
        if arg == "--session":
            next(rest, None)
        elif arg.startswith("-"):
            # Any other option, `--remote` among them, means this is not a local client.
            if not (arg.startswith("--session=") or arg == "--handoff"):
                return False
        else:
            words.append(arg)
    return not words or (len(words) == 3 and words[:2] == ["session", "attach"])


def _tty_in_session(client: _Client, wanted: str) -> Optional[str]:
    """Return the client's tty if it is in the session directory `wanted`."""
    folders = {
        os.path.realpath(Path(path).parent)
        for path in client.files.values()
        if Path(path).name.startswith(LOG_NAME)  # also when rotated or deleted
    }
    if len(folders) != 1:
        return _skip(client.pid, "session unknown")
    folder = folders.pop()
    # A forwarded client socket shows a session on another host.
    if "HERDR_CLIENT_SOCKET_PATH" in client.env:
        return _skip(client.pid, "custom client socket")
    override = client.env.get("HERDR_SOCKET_PATH")
    if override and os.path.realpath(override) != str(Path(folder, SOCKET_NAME)):
        return _skip(client.pid, "custom socket")
    if folder != wanted:
        return None
    # Standard output is where Herdr draws.
    for number in (1, 0):
        path = client.files.get(number, "")
        if TERMINAL.fullmatch(path):
            return path
    return _skip(client.pid, "no terminal")


def _skip(pid, reason):
    # Never log arguments or paths.
    log.warning("skipped Herdr client %d: %s", pid, reason)


def _linux_clients():
    uid = str(os.getuid())
    try:
        folders = list(Path(PROC).iterdir())
    except OSError:
        log.warning("cannot list processes")
        return
    for folder in folders:
        if not folder.name.isdigit():
            continue
        try:
            argv = _read(folder / "cmdline").split("\0")[:-1]
            if not _is_client(argv):
                continue
            status = _read(folder / "status")
            ids = next(line for line in status.splitlines() if line.startswith("Uid:")).split()
            if ids[1:3] != [uid, uid]:  # real and effective user
                continue
        except (OSError, StopIteration):
            continue  # gone, or not ours to look at
        try:
            environ = _read(folder / "environ").split("\0")
            files = {}
            for link in (folder / "fd").iterdir():
                with contextlib.suppress(FileNotFoundError):  # closed while we looked
                    files[int(link.name)] = str(link.readlink())
        except OSError:
            _skip(int(folder.name), "cannot inspect")
            continue
        yield _Client(int(folder.name), files, dict(e.split("=", 1) for e in environ if "=" in e))


def _read(path):
    return os.fsdecode(path.read_bytes())


def _mac_clients(cache):
    uid = str(os.getuid())
    pids = []
    for line in _run(["ps", "-axww", "-o", "pid=,uid=,args="]).splitlines():
        fields = line.split()
        if len(fields) > 2 and fields[1] == uid and _is_client(fields[2:]):
            pids.append(int(fields[0]))
    if not pids:
        return []
    if cache and cache.pids == pids and (cache.complete or cache.looks >= LOOKS):
        return cache.found
    # lsof is in /usr/sbin, which a hook's PATH may lack.
    lsof = shutil.which("lsof") or "/usr/sbin/lsof"
    wanted = ",".join(map(str, pids))
    files = {pid: {} for pid in pids}
    pid = number = None
    for line in _run([lsof, "-nP", "-a", "-p", wanted, "-F", "pfn"]).splitlines():
        kind, value = line[:1], line[1:]
        if kind == "p":
            pid, number = int(value), None
        elif kind == "f":
            number = int(value) if value.isdigit() else None  # not cwd, txt and the like
        elif kind == "n" and number is not None and pid in files:
            files[pid][number] = value
    found = [_Client(pid, files[pid], {}) for pid in pids]
    # An lsof that described nothing failed; do not remember that.
    if cache and any(files.values()):
        cache.looks = cache.looks + 1 if cache.pids == pids else 1
        cache.pids, cache.found = pids, found
        cache.complete = all(map(_has_log, found))
    return found


def _has_log(client):
    return any(Path(path).name.startswith(LOG_NAME) for path in client.files.values())


def _run(command):
    """Return the output of a command, or nothing if it cannot run."""
    try:
        # lsof exits with 1 when one process has gone, but still describes the others.
        return subprocess.run(
            command, capture_output=True, text=True, errors="replace", timeout=5
        ).stdout
    except (OSError, subprocess.SubprocessError):
        log.warning("cannot run %s", Path(command[0]).name)
        return ""
