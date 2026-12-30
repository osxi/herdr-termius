"""Reads agent panes and the plugin's own registration through the Herdr command line."""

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
    return _ask(
        "panes",
        "a pane list",
        command,
        ["pane", "list"],
        timeout,
        lambda result: [
            Pane(_text(pane, "agent"), _text(pane, "agent_status"), _text(pane, "pane_id"))
            for pane in _list(result, "panes")
        ],
    )


def read_started() -> Optional[str]:
    """Return the id of the pane whose agent began to work, if that is the event of this hook."""
    try:
        data = json.loads(os.environ["HERDR_PLUGIN_EVENT_JSON"])["data"]
        return _text(data, "pane_id") if data["agent_status"] == "working" else None
    except (ValueError, KeyError, TypeError, RecursionError):
        return None


def read_plugin_enabled(
    plugin_id: str, root: str, command: Optional[str] = None, timeout: float = 1.0
) -> Optional[bool]:
    """Tell whether Herdr lists the plugin as enabled with `root` as its directory.

    Return None when the list cannot be read. `command` is as in `read_panes`.
    """
    wanted = os.path.realpath(root)

    def enabled(result):
        return any(
            plugin.get("plugin_id") == plugin_id
            and plugin.get("enabled") is True
            and os.path.realpath(_text(plugin, "plugin_root") or "") == wanted
            for plugin in _list(result, "plugins")
        )

    args = ["plugin", "list", "--plugin", plugin_id, "--json"]
    return _ask("plugins", "a plugin list", command, args, timeout, enabled)


def _ask(what, expected, command, args, timeout, parse):
    """Run Herdr and return `parse` of the result in its answer, or None, logged, on failure."""
    command = command or os.environ.get("HERDR_BIN_PATH")
    if not command:
        return _unreadable(what, "HERDR_BIN_PATH is missing")
    try:
        done = subprocess.run([command, *args], capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return _unreadable(what, "herdr did not answer in time")
    except OSError as error:
        return _unreadable(what, f"cannot run herdr: {error.strerror}")
    if done.returncode:
        return _unreadable(what, f"herdr exited with {done.returncode}")
    try:
        return parse(json.loads(done.stdout)["result"])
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
