"""Sends the status to the terminal that is about to attach, and clears it after Herdr has ended.

Decision: docs/records/adr/0003-report-the-status-when-a-client-attaches.md.

Known limitations:
- Only `herdr` started through the shell function reports on attach.
- The login shell and the Herdr server must agree on XDG_STATE_HOME.
"""

import os
import shutil
import time
from pathlib import Path
from typing import Optional

from herdr_termius import main
from herdr_termius.clients import attach_session
from herdr_termius.herdr import read_plugin_enabled, read_session_socket
from herdr_termius.log import use_format
from herdr_termius.osc7501 import encode
from herdr_termius.writer import send

PLUGIN_ID = "herdr-termius"
ATTACH_LIMIT_SECONDS = 2.0
STDOUT = 1


def before(args: list[str]) -> Optional[int]:
    """Report the session's status here. Return the lock, which `exec` releases.

    A status change during the attach waits for that lock, and by then this process is a client.
    """
    use_format("herdr-termius: %(message)s")
    herdr = shutil.which("herdr")
    session = attach_session(args, os.environ)
    if not herdr or not session or not os.isatty(STDOUT):
        return None
    socket_path = read_session_socket(session, herdr)
    if not socket_path or not read_plugin_enabled(PLUGIN_ID, herdr):
        return None
    deadline = time.monotonic() + ATTACH_LIMIT_SECONDS
    folder = state_folder()
    lock = main.lock_session(folder, socket_path, deadline)
    terminal = os.ttyname(STDOUT)
    main.send_status(lambda _: [terminal], socket_path, folder, deadline, herdr)
    return lock


def after(args: list[str]) -> None:
    """Clear the status: this terminal belongs to the shell again."""
    herdr = shutil.which("herdr")
    session = attach_session(args, os.environ)
    if not herdr or not session or not os.isatty(STDOUT):
        return
    socket_path = read_session_socket(session, herdr, running=False)
    lock = None
    try:
        if socket_path:
            lock = main.lock_session(
                state_folder(), socket_path, time.monotonic() + ATTACH_LIMIT_SECONDS
            )
    except OSError:
        pass
    finally:
        send(os.ttyname(STDOUT), encode("clear"))
        if lock is not None:
            os.close(lock)


def state_folder() -> Path:
    """Return the directory that Herdr names in HERDR_PLUGIN_STATE_DIR for the plugin's hooks."""
    state = os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state"
    return Path(state) / "herdr" / "plugins" / PLUGIN_ID
