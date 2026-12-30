"""Reads agent panes through the Herdr command line."""

import json
import logging
import os
import subprocess
from typing import Optional

from herdr_termius.status import Pane

log = logging.getLogger(__name__)


def read_panes(command: Optional[str] = None, timeout: float = 0.5) -> Optional[list[Pane]]:
    """Return the session's panes, or None when they cannot be read.

    `command` is Herdr's binary, by default the one Herdr names in HERDR_BIN_PATH. The session is
    the one in HERDR_SOCKET_PATH. Herdr's output is never logged: it holds titles and directories.
    """
    command = command or os.environ.get("HERDR_BIN_PATH")
    if not command:
        return _unreadable("HERDR_BIN_PATH is missing")
    try:
        done = subprocess.run([command, "pane", "list"], capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return _unreadable("herdr did not answer in time")
    except OSError as error:
        return _unreadable(f"cannot run herdr: {error.strerror}")
    if done.returncode:
        return _unreadable(f"herdr exited with {done.returncode}")
    try:
        panes = json.loads(done.stdout)["result"]["panes"]
        if not isinstance(panes, list):
            raise TypeError
        return [Pane(_text(pane, "agent"), _text(pane, "agent_status")) for pane in panes]
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return _unreadable("herdr's answer is not a pane list")


def _text(pane, key):
    value = pane.get(key)
    return value if isinstance(value, str) else None


def _unreadable(reason):
    log.error("cannot read panes: %s", reason)
