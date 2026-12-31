"""Reads agent panes, sessions and the plugin's own registration through the Herdr command line."""

import json
import os
import subprocess
from typing import Optional

from herdr_termius.log import Log
from herdr_termius.status import Pane

log = Log(__name__)


def read_panes(
    command: Optional[str] = None, timeout: float = 0.5, socket_path: Optional[str] = None
) -> Optional[list[Pane]]:
    """Return the session's panes, or None when they cannot be read.

    `command` is Herdr's binary, by default the one Herdr names in HERDR_BIN_PATH. The session is
    the one behind `socket_path`, by default HERDR_SOCKET_PATH. Herdr's output is never logged: it
    holds titles and directories.
    """
    return _ask(
        "panes",
        "a pane list",
        command,
        ["pane", "list"],
        timeout,
        lambda result: [
            Pane(_text(pane, "agent"), _text(pane, "agent_status"), _text(pane, "pane_id"))
            for pane in _list(result["result"], "panes")
        ],
        socket_path,
    )


def read_started() -> Optional[str]:
    """Return the id of the pane whose agent began to work, if that is the event of this hook."""
    try:
        data = json.loads(os.environ["HERDR_PLUGIN_EVENT_JSON"])["data"]
        return _text(data, "pane_id") if data["agent_status"] == "working" else None
    except (ValueError, KeyError, TypeError, RecursionError):
        return None


def read_plugin_enabled(
    plugin_id: str, command: Optional[str] = None, timeout: float = 1.0
) -> Optional[bool]:
    """Tell whether Herdr lists the plugin as enabled, or None when the list cannot be read."""

    def enabled(result):
        return any(
            plugin.get("plugin_id") == plugin_id and plugin.get("enabled") is True
            for plugin in _list(result["result"], "plugins")
        )

    args = ["plugin", "list", "--plugin", plugin_id, "--json"]
    return _ask("plugins", "a plugin list", command, args, timeout, enabled)


def read_session_socket(
    name: str, command: str, running: bool = True, timeout: float = 1.0
) -> Optional[str]:
    """Return the socket path of the session, or None when there is none.

    With `running`, a session whose server does not run counts as none.
    """

    def socket_path(result):
        for session in _list(result, "sessions"):
            if session.get("name") == name and (session.get("running") is True or not running):
                return _text(session, "socket_path")
        return None

    args = ["session", "list", "--json"]
    return _ask("sessions", "a session list", command, args, timeout, socket_path)


def _ask(what, expected, command, args, timeout, parse, socket_path=None):
    """Run Herdr and return `parse` of the result in its answer, or None, logged, on failure."""
    command = command or os.environ.get("HERDR_BIN_PATH")
    if not command:
        return _unreadable(what, "HERDR_BIN_PATH is missing")
    env = {**os.environ, "HERDR_SOCKET_PATH": socket_path} if socket_path else None
    try:
        done = subprocess.run([command, *args], capture_output=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return _unreadable(what, "herdr did not answer in time")
    except OSError as error:
        return _unreadable(what, f"cannot run herdr: {error.strerror}")
    if done.returncode:
        return _unreadable(what, f"herdr exited with {done.returncode}")
    try:
        return parse(json.loads(done.stdout))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return _unreadable(what, f"herdr's answer is not {expected}")


def _list(result, key):
    value = result[key]
    if not isinstance(value, list):
        raise TypeError
    return value


def _text(item, key):
    value = item.get(key)
    return value if isinstance(value, str) else None


def _unreadable(what, reason):
    log.error("cannot read %s: %s", what, reason)
