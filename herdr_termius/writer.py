"""Sends a report to a terminal without blocking or taking control of it.

Decision: docs/records/cdr/0001-keep-the-direct-write-to-the-client-tty.md.
"""

import contextlib
import logging
import os
import stat
import time

log = logging.getLogger(__name__)

# Never block, never become the controlling terminal, never follow a link.
FLAGS = os.O_WRONLY | os.O_NOCTTY | os.O_NONBLOCK | os.O_NOFOLLOW

# Between two attempts at a refused write, in seconds.
PAUSE = 0.002


def send(tty: str, report: bytes, timeout: float = 0.1) -> bool:
    """Write one report to `tty`. Return True when all of it was written; never wait past `timeout`.

    Only a terminal owned by this user is written to. Failures are logged, not raised.
    """
    try:
        fd = os.open(tty, FLAGS)
    except (OSError, ValueError) as error:
        log.warning("cannot open %r: %s", tty, error)
        return False
    try:
        # Check what was opened, not the path: the path can change under us.
        info = os.fstat(fd)
        if not (stat.S_ISCHR(info.st_mode) and info.st_uid == os.getuid() and os.isatty(fd)):
            log.warning("refused %r: not a terminal owned by this user", tty)
            return False
        return _write(fd, tty, report, time.monotonic() + timeout)
    except OSError as error:
        log.warning("cannot write to %r: %s", tty, error)
        return False
    finally:
        os.close(fd)


def _write(fd: int, tty: str, report: bytes, deadline: float) -> bool:
    """One write; repeat only for what the terminal did not take, until the deadline (CDR-0001)."""
    rest = report
    while rest:
        with contextlib.suppress(BlockingIOError):
            rest = rest[os.write(fd, rest) :]
        if rest:
            if time.monotonic() + PAUSE >= deadline:
                sent = len(report) - len(rest)
                log.warning("gave up on %r after %d of %d bytes", tty, sent, len(report))
                return False
            time.sleep(PAUSE)
    return True
