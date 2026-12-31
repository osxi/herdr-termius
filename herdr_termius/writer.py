"""Sends a report to a terminal without blocking or taking control of it.

Decision: docs/records/cdr/0001-keep-the-direct-write-to-the-client-tty.md.
"""

import contextlib
import os
import stat
import time

from herdr_termius.log import Log

log = Log(__name__)

NON_INTRUSIVE_FLAGS = os.O_WRONLY | os.O_NOCTTY | os.O_NONBLOCK | os.O_NOFOLLOW

RETRY_SECONDS = 0.002


def send(tty: str, report: bytes, timeout: float = 0.1) -> bool:
    """Write one report to `tty`. Return True when all of it was written.

    Never wait past `timeout`. Only a terminal owned by this user is written to. That is checked on
    the opened file, because the path can change in between. It is opened so that a write never
    blocks, never makes it our controlling terminal and never follows a link. Failures are logged,
    not raised.
    """
    try:
        fd = os.open(tty, NON_INTRUSIVE_FLAGS)
    except (OSError, ValueError) as error:
        log.warning("cannot open %r: %s", tty, error)
        return False
    try:
        opened = os.fstat(fd)
        if not (stat.S_ISCHR(opened.st_mode) and opened.st_uid == os.getuid() and os.isatty(fd)):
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
            if time.monotonic() + RETRY_SECONDS >= deadline:
                sent = len(report) - len(rest)
                log.warning("gave up on %r after %d of %d bytes", tty, sent, len(report))
                return False
            time.sleep(RETRY_SECONDS)
    return True
