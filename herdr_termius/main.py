"""Entry point of the plugin's hooks.

Herdr names the session in HERDR_SOCKET_PATH and its own binary in HERDR_BIN_PATH. What goes wrong
is logged to standard error, which `herdr plugin log` shows. The logger has a fixed name because a
hook runs this module as `__main__`. A hook has one second: `REPORT_LIMIT_SECONDS` leaves the rest
to start Python.

Known limitations:
- A hook that waits too long for another one, or for Herdr, sends nothing; the next status change
  corrects it.
- The time limit uses SIGALRM, so `report` runs only in a process's main thread.
- An agent that the user interrupts counts as done, like one that finished (CDR-0002).
- While another agent works, a finish is not announced when the last hook did not see the agent
  working, for example after Herdr showed an unknown status. A hook that runs very late can
  announce one finish twice.
- Detaching clears the status only when Herdr was started through the shell function (ADR-0003).
"""

import contextlib
import fcntl
import hashlib
import json
import os
import signal
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple, Optional

from herdr_termius.clients import find_clients
from herdr_termius.herdr import read_panes, read_started
from herdr_termius.log import Log, use_format
from herdr_termius.osc7501 import APP, encode
from herdr_termius.status import just_finished, mark_finished, to_report, working_panes
from herdr_termius.writer import send

log = Log("herdr_termius.main")

REPORT_LIMIT_SECONDS = 0.8
LOCK_RETRY_SECONDS = 0.01
KIND_WHEN_UNKNOWN = "question"


class _TooSlow(BaseException):
    """Not an Exception, so that no handler on the way swallows it."""


def report() -> bool:
    """Send the session's current status to each of its clients.

    Return within `REPORT_LIMIT_SECONDS`. Return False, and log why, when the status could not be
    read or encoded. A terminal that refuses the report is only logged.
    """
    deadline = time.monotonic() + REPORT_LIMIT_SECONDS
    for name in ("HERDR_SOCKET_PATH", "HERDR_PLUGIN_STATE_DIR"):
        if not os.environ.get(name):
            log.error("not run by Herdr: %s is missing", name)
            return False
    socket_path = os.environ["HERDR_SOCKET_PATH"]
    folder = Path(os.environ["HERDR_PLUGIN_STATE_DIR"])
    try:
        lock = lock_session(folder, socket_path, deadline)
    except OSError as error:
        log.error("cannot lock the session: %s", error.strerror or error)
        return False
    try:
        return send_status(
            find_clients, socket_path, folder, deadline, started=read_started(), announce=True
        )
    finally:
        os.close(lock)


def send_status(
    find: Callable[[str], list[str]],
    socket_path: str,
    folder: Path,
    deadline: float,
    command: Optional[str] = None,
    started: Optional[str] = None,
    announce: bool = False,
) -> bool:
    """Send the status to the terminals that `find(socket_path)` names. See `report`.

    The caller holds the session's lock: the status is read only then, so that the last to hold it
    sends the newest. `command` is Herdr's binary, as in `read_panes`. `started` is the pane whose
    agent has just begun to work: a hook can run so late that the agent has stopped again. With
    `announce`, an agent that has just finished while others work is reported as done first.

    Terminals are written to outside `_time_limit`, which could cut a report in half and garble the
    screen. `send` has its own limit.
    """
    try:
        with _time_limit(deadline):
            panes = read_panes(command, socket_path=socket_path)
            if panes is None:
                return False
            panes, finished = _follow(panes, folder, socket_path, started, announce)
            data = b"".join(map(_encode, to_report(panes, finished)))
            ttys = find(socket_path)
        for tty in ttys:
            send(tty, data, timeout=max(0, min(0.1, deadline - time.monotonic())))
        return True
    except _TooSlow:
        log.error("gave up: reading the status took too long")
        return False
    except ValueError as error:
        log.error("cannot encode the status: %s", error)
        return False


def _encode(summary):
    agent = summary.agent if summary.agent and APP.fullmatch(summary.agent) else None
    kind = KIND_WHEN_UNKNOWN if summary.state == "blocked" else None
    return encode(summary.state, agent, kind)


class _Memory(NamedTuple):
    """Pane ids kept between reports. `working` is what the last hook saw working."""

    worked: set
    working: set


def _follow(panes, folder, socket_path, started, announce):
    """Mark finished agents as done. Return the panes and, with `announce`, the just finished ones.

    Only an announcing report replaces `working`, so that no other one uses up a finish.
    """
    path = folder / f"worked-{_session(socket_path)}.json"
    server = _server_start(socket_path)
    before = _recall(path, server)
    panes, worked = mark_finished(panes, before.worked, started)
    finished, working = [], before.working
    if announce:
        finished = just_finished(panes, before.working, started)
        working = working_panes(panes)
    if _Memory(worked, working) != before:
        try:
            stored = {"server": server, "panes": sorted(worked), "working": sorted(working)}
            _store(path, stored)
        except OSError as error:
            log.warning("cannot remember which agents worked: %s", error.strerror or error)
    return panes, finished


def _recall(path, server):
    """Return what was stored for this server; a missing or damaged file holds nothing."""
    with contextlib.suppress(OSError, ValueError, KeyError, TypeError, RecursionError):
        stored = json.loads(path.read_text(encoding="utf-8"))
        if stored["server"] == server:
            return _Memory(set(stored["panes"]), set(stored.get("working", ())))
    return _Memory(set(), set())


def _server_start(socket_path):
    """Tell one server from the next: a new server makes a new socket."""
    try:
        return Path(socket_path).stat().st_mtime_ns
    except OSError:
        return 0


def _store(path, value):
    """Replace the file in one step, so that a hook that is cut off cannot leave half of it."""
    new = path.with_suffix(".new")
    new.unlink(missing_ok=True)
    fd = os.open(new, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        json.dump(value, file)
    new.replace(path)


def _session(socket_path):
    return hashlib.sha256(os.fsencode(os.path.realpath(socket_path))).hexdigest()[:16]


def lock_session(folder: Path, socket_path: str, deadline: float) -> int:
    """Take the session's lock. Return its descriptor; closing it lets go.

    Raise TimeoutError when it is still taken at `deadline`. The file stays empty.
    """
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / f"report-{_session(socket_path)}.lock"
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        while True:
            with contextlib.suppress(BlockingIOError):
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            if time.monotonic() + LOCK_RETRY_SECONDS >= deadline:
                raise TimeoutError("another process still holds it")
            time.sleep(LOCK_RETRY_SECONDS)
    except OSError:
        os.close(fd)
        raise


@contextlib.contextmanager
def _time_limit(deadline: float):
    """Raise _TooSlow in the block at `deadline`."""

    def stop(*_):
        raise _TooSlow

    previous = signal.signal(signal.SIGALRM, stop)
    try:
        signal.setitimer(signal.ITIMER_REAL, max(0.001, deadline - time.monotonic()))
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def main() -> int:
    use_format("%(levelname)s %(name)s: %(message)s")
    return 0 if report() else 1


if __name__ == "__main__":
    sys.exit(main())
