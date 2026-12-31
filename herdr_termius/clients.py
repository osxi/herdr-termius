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
- A client that shows no log within `STARTING_SECONDS` seconds is skipped.
"""

import contextlib
import os
import re
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import NamedTuple, Optional

from herdr_termius.log import Log

log = Log(__name__)

PROC = "/proc"
SOCKET_NAME = "herdr.sock"
LOG_NAME = "herdr-client.log"
DEFAULT_SESSION = "default"
STDIN, STDOUT = 0, 1
TERMINAL = re.compile(r"/dev/(pts/\d+|tty\w+)")
STARTING_SECONDS = 0.2
RETRY_SECONDS = 0.01


class _Client(NamedTuple):
    pid: int
    path_by_descriptor: dict
    env: dict


def find_clients(socket_path: str) -> list[str]:
    """Return the ttys of this user's clients attached to the session behind `socket_path`.

    A client that has just started has no log yet; wait up to `STARTING_SECONDS` seconds for it.
    """
    if Path(socket_path).name != SOCKET_NAME:
        log.warning("custom socket path: cannot tell which clients belong to this session")
        return []
    wanted = os.path.realpath(Path(socket_path).parent)
    if sys.platform.startswith("linux"):
        list_clients = _linux_clients
    elif sys.platform == "darwin":
        list_clients = _mac_clients
    else:
        log.warning("cannot find clients on this system")
        return []
    deadline = time.monotonic() + STARTING_SECONDS
    found = list(list_clients())
    while not all(map(_has_log, found)) and time.monotonic() < deadline:
        time.sleep(RETRY_SECONDS)
        found = list(list_clients())
    return sorted({tty for client in found if (tty := _tty_in_session(client, wanted))})


def attach_session(args: Sequence[str], env: Mapping[str, str]) -> Optional[str]:
    """Return the session that `herdr` attaches to with these arguments, or None if it does not."""
    if not _is_client(["herdr", *args]):
        return None
    name = env.get("HERDR_SESSION")
    rest = iter(args)
    for arg in rest:
        if arg == "--session":
            name = next(rest, None)
        elif arg.startswith("--session="):
            name = arg.partition("=")[2]
        elif arg == "attach":
            name = next(rest, None)
    return name or DEFAULT_SESSION


def _is_client(argv):
    """Tell a command line that attaches to a local session from the server and short commands.

    An option not listed here, `--remote` among them, means that it is not a local client.
    """
    if not argv or Path(argv[0]).name != "herdr":
        return False
    words = []
    rest = iter(argv[1:])
    for arg in rest:
        if arg == "--session":
            next(rest, None)
        elif arg.startswith("-"):
            if not (arg.startswith("--session=") or arg == "--handoff"):
                return False
        else:
            words.append(arg)
    return not words or (len(words) == 3 and words[:2] == ["session", "attach"])


def _tty_in_session(client: _Client, wanted: str) -> Optional[str]:
    """Return the client's tty if it is in the session directory `wanted`.

    A log that was rotated or deleted still counts. Herdr draws on standard output.
    """
    folders = {
        os.path.realpath(Path(path).parent)
        for path in client.path_by_descriptor.values()
        if Path(path).name.startswith(LOG_NAME)
    }
    if len(folders) != 1:
        return _skip(client.pid, "session unknown")
    folder = folders.pop()
    if _shows_another_host(client):
        return _skip(client.pid, "custom client socket")
    override = client.env.get("HERDR_SOCKET_PATH")
    if override and os.path.realpath(override) != str(Path(folder, SOCKET_NAME)):
        return _skip(client.pid, "custom socket")
    if folder != wanted:
        return None
    for number in (STDOUT, STDIN):
        path = client.path_by_descriptor.get(number, "")
        if TERMINAL.fullmatch(path):
            return path
    return _skip(client.pid, "no terminal")


def _shows_another_host(client):
    """A forwarded client socket leads to a session on another host."""
    return "HERDR_CLIENT_SOCKET_PATH" in client.env


def _skip(pid, reason):
    """Log only the pid and the reason: arguments and paths are private."""
    log.warning("skipped Herdr client %d: %s", pid, reason)


def _linux_clients():
    """Read `/proc`. Processes and files that go away meanwhile are left out."""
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
            uids = next(line for line in status.splitlines() if line.startswith("Uid:")).split()
            real_and_effective = uids[1:3]
            if real_and_effective != [uid, uid]:
                continue
        except (OSError, StopIteration):
            continue
        try:
            environ = _read(folder / "environ").split("\0")
            files = {}
            for link in (folder / "fd").iterdir():
                with contextlib.suppress(FileNotFoundError):
                    files[int(link.name)] = str(link.readlink())
        except OSError:
            if not _has_ended(folder):
                _skip(int(folder.name), "cannot inspect")
            continue
        if _has_ended(folder):
            continue
        yield _Client(int(folder.name), files, dict(e.split("=", 1) for e in environ if "=" in e))


def _has_ended(folder):
    """A process that is gone or a zombie has no command line."""
    try:
        return not _read(folder / "cmdline")
    except OSError:
        return True


def _read(path):
    return os.fsdecode(path.read_bytes())


def _mac_clients():
    """Ask `ps`, then `lsof`, which is in /usr/sbin: a hook's PATH may lack that."""
    import shutil

    uid = str(os.getuid())
    pids = []
    for line in _run(["ps", "-axww", "-o", "pid=,uid=,args="]).splitlines():
        fields = line.split()
        if len(fields) > 2 and fields[1] == uid and _is_client(fields[2:]):
            pids.append(int(fields[0]))
    if not pids:
        return []
    lsof = shutil.which("lsof") or "/usr/sbin/lsof"
    wanted = ",".join(map(str, pids))
    files = {pid: {} for pid in pids}
    pid = number = None
    for line in _run([lsof, "-nP", "-a", "-p", wanted, "-F", "pfn"]).splitlines():
        kind, value = line[:1], line[1:]
        if kind == "p":
            pid, number = int(value), None
        elif kind == "f":
            is_descriptor = value.isdigit()
            number = int(value) if is_descriptor else None
        elif kind == "n" and number is not None and pid in files:
            files[pid][number] = value
    return [_Client(pid, files[pid], {}) for pid in pids]


def _has_log(client):
    return any(Path(path).name.startswith(LOG_NAME) for path in client.path_by_descriptor.values())


def _run(command):
    """Return the output of a command, or nothing if it cannot run.

    The exit code is ignored: lsof exits with 1 when one process has gone, but still describes the
    others.
    """
    try:
        return subprocess.run(
            command, capture_output=True, text=True, errors="replace", timeout=5
        ).stdout
    except (OSError, subprocess.SubprocessError):
        log.warning("cannot run %s", Path(command[0]).name)
        return ""
