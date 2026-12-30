"""Entry point of the plugin's hooks.

Herdr names the session in HERDR_SOCKET_PATH and its own binary in HERDR_BIN_PATH. What goes wrong
is logged to standard error, which `herdr plugin log` shows.

Known limitations:
- A hook that waits too long for another one, or for Herdr, sends nothing; the next status change
  corrects it.
- The time limit uses SIGALRM, so `report` runs only in a process's main thread.
- Detaching from Herdr sends nothing: the terminal then belongs to the shell, and only terminals of
  Herdr clients are written to (ADR-0001). The last status can stay visible. By the OSC 7501
  specification the terminal drops working and blocked when the program exits or a new prompt
  appears, if it can tell, but keeps done.
"""

import contextlib
import fcntl
import hashlib
import logging
import os
import signal
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Optional

from herdr_termius.clients import find_clients
from herdr_termius.herdr import read_panes
from herdr_termius.osc7501 import APP, encode
from herdr_termius.status import summarize
from herdr_termius.writer import send

log = logging.getLogger("herdr_termius.main")  # __name__ is "__main__" when run as the hook

# Seconds for one report. The rest of the hook's one second is for starting Python.
LIMIT = 0.8
# Between two attempts at the lock, in seconds.
PAUSE = 0.01


class _TooSlow(BaseException):
    """Not an Exception, so that no handler on the way swallows it."""


def report() -> bool:
    """Send the session's current status to each of its clients. Return within `LIMIT`.

    Return False, and log why, when the status could not be read or encoded. A terminal that
    refuses the report is only logged.
    """
    return report_to(find_clients) is not None


def report_to(find: Callable[[str], list[str]]) -> Optional[list[str]]:
    """The locked step of `report`, for the terminals that `find(socket_path)` names.

    Return those that took the whole report, or None, logged, when the status could not be read or
    encoded. `find` runs under the lock and within the time limit.
    """
    deadline = time.monotonic() + LIMIT
    for name in ("HERDR_SOCKET_PATH", "HERDR_PLUGIN_STATE_DIR"):
        if not os.environ.get(name):
            log.error("not run by Herdr: %s is missing", name)
            return None
    socket_path = os.environ["HERDR_SOCKET_PATH"]
    try:
        lock = lock_session(Path(os.environ["HERDR_PLUGIN_STATE_DIR"]), socket_path, deadline)
    except OSError as error:
        log.error("cannot lock the session: %s", error.strerror or error)
        return None
    # Read only now and send before letting go: the last to hold the lock sends the newest state.
    try:
        with _time_limit(deadline):
            panes = read_panes()
            if panes is None:
                return None
            summary = summarize(panes)
            agent = summary.agent if summary.agent and APP.fullmatch(summary.agent) else None
            # Herdr does not say why an agent is blocked.
            kind = "question" if summary.state == "blocked" else None
            data = encode(summary.state, agent, kind)
            ttys = find(socket_path)
        # Outside the time limit, which could cut a report in half. `send` has its own.
        return [
            tty
            for tty in ttys
            if send(tty, data, timeout=max(0, min(0.1, deadline - time.monotonic())))
        ]
    except _TooSlow:
        log.error("gave up: reading the status took too long")
        return None
    except ValueError as error:
        log.error("cannot encode the status: %s", error)
        return None
    finally:
        os.close(lock)


def lock_session(folder: Path, socket_path: str, deadline: float, name: str = "report") -> int:
    """Take one of the session's locks. Return its descriptor; closing it lets go.

    Raise TimeoutError when it is still taken at `deadline`. The file stays empty.
    """
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    session = hashlib.sha256(os.fsencode(os.path.realpath(socket_path))).hexdigest()[:16]
    fd = os.open(folder / f"{name}-{session}.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        while True:
            with contextlib.suppress(BlockingIOError):
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            if time.monotonic() + PAUSE >= deadline:
                raise TimeoutError("another process still holds it")
            time.sleep(PAUSE)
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
    logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
    return 0 if report() else 1


if __name__ == "__main__":
    sys.exit(main())
