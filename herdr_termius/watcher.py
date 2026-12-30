"""Sends the current status to clients that attach, since Herdr runs no hook then.

One process per Herdr server, run by Herdr from the startup hook (`--startup`) and on a status
change, never detached. Decision: docs/records/adr/0002-watch-for-new-clients-to-restore-status.md.

Known limitations:
- Disabling or unlinking the plugin is noticed within about 30 s, or when a client attaches.
- An update that keeps the plugin's directory keeps the old watcher until the server restarts.
- After 10 looks without success a new client waits for the next status change.
- A cause is logged once in the life of the watcher, also when it returns later.
- macOS: a `ps` or `lsof` that hangs can delay the exit by several seconds.
"""

import logging
import os
import sys
import time
from pathlib import Path

from herdr_termius import main
from herdr_termius.clients import Cache, find_client_processes
from herdr_termius.herdr import read_plugin_enabled

log = logging.getLogger("herdr_termius.watcher")  # __name__ is "__main__" when run as the hook

PLUGIN_ID = "herdr-termius"
# All times in seconds.
INTERVAL = 1.0  # between two looks for new clients
CHECK_EVERY = 30.0  # between two checks that the plugin is still wanted
STARTUP_WAIT = 3.0  # for the watcher of the server before a live handoff to go
# Looks at which a new client is tried.
TRIES = 10
# Checks in a row without a yes that end the watcher. One slow or odd answer must not.
DOUBTS = 3


class Once(logging.Filter):
    """Let each message through once, not at every look."""

    def __init__(self):
        super().__init__()
        self.seen = set()

    def filter(self, record):
        message = record.getMessage()
        if message in self.seen:
            return False
        if len(self.seen) >= 1000:
            self.seen.clear()
        self.seen.add(message)
        return True


def watch_clients(socket_path: str, root: str, parent: int) -> None:
    """Report to each new client until the parent process changes or the plugin is not wanted."""
    cache = Cache()
    known = set()  # the clients at the last look
    pending = {}  # new client -> looks at which it has been tried
    doubts, next_check = 0, time.monotonic()
    while os.getppid() == parent:
        started = time.monotonic()
        clients = set(find_client_processes(socket_path, cache))
        pending = {c: pending.get(c, 0) for c in clients if c in pending or c not in known}
        known = clients
        # A server that is gone does not answer either.
        if pending or doubts or started >= next_check:
            if read_plugin_enabled(PLUGIN_ID, root):
                doubts, next_check = 0, started + CHECK_EVERY
            else:
                doubts += 1
                if doubts >= DOUBTS:
                    log.warning("stopping: Herdr does not show this plugin as enabled here")
                    return
        if pending and not doubts:
            _report(pending, cache)
        time.sleep(max(0.1, INTERVAL - (time.monotonic() - started)))


def _report(pending, cache):
    """Try each client in `pending`; take out those that are done with."""
    wanted = set(pending)

    def find(socket_path):
        # Looked up again under the lock: a tty that a client has left may be anyone's.
        found = find_client_processes(socket_path, cache)
        return sorted({client.tty for client in found if client in wanted})

    took = main.report_to(find) or []
    for client in wanted:
        pending[client] += 1
        if client.tty in took:
            del pending[client]
        elif pending[client] >= TRIES:
            del pending[client]
            log.warning("gave up on a new client after %d looks", TRIES)


def watch(startup: bool) -> int:
    """Run as the session's only watcher. Return at once, or after a wait, if there is another."""
    parent = os.getppid()
    for name in ("HERDR_SOCKET_PATH", "HERDR_PLUGIN_STATE_DIR", "HERDR_PLUGIN_ROOT"):
        if not os.environ.get(name):
            log.error("not run by Herdr: %s is missing", name)
            return 1
    socket_path = os.environ["HERDR_SOCKET_PATH"]
    deadline = time.monotonic() + (STARTUP_WAIT if startup else 0)
    try:
        folder = Path(os.environ["HERDR_PLUGIN_STATE_DIR"])
        lock = main.lock_session(folder, socket_path, deadline, "watcher")
    except TimeoutError:
        return 0
    except OSError as error:
        log.error("cannot lock the session: %s", error.strerror or error)
        return 1
    try:
        watch_clients(socket_path, os.environ["HERDR_PLUGIN_ROOT"], parent)
    finally:
        os.close(lock)
    return 0


def run() -> int:
    logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
    once = Once()
    for handler in logging.getLogger().handlers:
        handler.addFilter(once)
    return watch("--startup" in sys.argv[1:])


if __name__ == "__main__":
    sys.exit(run())
