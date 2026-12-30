"""The watcher: end to end with the stand-ins of test_main, and its rules in this process."""

import fcntl
import json
import logging
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

from herdr_termius import main, watcher
from herdr_termius.clients import Terminal
from tests.test_main import LIVE, ROOT, Session, report

WATCHER = [sys.executable, "-m", "herdr_termius.watcher"]
# Starts the watcher as its child, so that killing this process changes the watcher's parent.
PARENT = f"import subprocess, time; subprocess.Popen({WATCHER!r}); time.sleep(60)"
WORKING = report("state=working:app=claude")
DONE = report("state=done:app=claude")


class WatcherSession(Session):
    def setUp(self):
        super().setUp()
        self.env["HERDR_PLUGIN_ROOT"] = str(ROOT)
        self.plugins()
        self.fake(
            f'if [ "$1" = plugin ]; then cat "{self.directory}/plugins"\n'
            f'else cat "{self.directory}/panes"; fi'
        )
        self.panes(("working", "claude"))

    def plugins(self, enabled=True, root=ROOT):
        plugin = {"plugin_id": "herdr-termius", "enabled": enabled, "plugin_root": str(root)}
        (self.directory / "plugins").write_text(json.dumps({"result": {"plugins": [plugin]}}))

    def watch(self, *args, command=None):
        process = self.start(command or [*WATCHER, *args])
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.stderr.close)
        self.addCleanup(process.kill)
        return process

    def wait_for(self, expected, timeout=2):
        data = b""
        deadline = time.monotonic() + timeout
        while expected not in data and time.monotonic() < deadline:
            try:
                data += os.read(self.master, 65536)
            except BlockingIOError:
                time.sleep(0.005)
        return data

    def locked(self):
        """Wait until a watcher holds the session's lock."""
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            for path in self.state.glob("watcher-*.lock"):
                with path.open() as file:
                    try:
                        fcntl.flock(file, fcntl.LOCK_SH | fcntl.LOCK_NB)
                    except BlockingIOError:
                        return path
            time.sleep(0.02)
        raise AssertionError("no watcher took the lock")


class EndToEndTest(WatcherSession):
    def test_detach_change_the_status_and_attach_again(self):
        self.watch()
        self.assertEqual(self.wait_for(WORKING), WORKING)
        self.detach()
        self.panes(("done", "claude"))
        self.assertEqual(self.received(), b"")  # nobody is attached
        start = time.monotonic()
        self.attach()  # the same tty number as before
        self.assertEqual(self.wait_for(DONE), DONE)
        self.assertLess(time.monotonic() - start, 2)

    def test_a_finished_agent_is_still_done_after_a_reconnect(self):
        self.panes(("idle", "claude", "w1:p1"))
        started = {"data": {"pane_id": "w1:p1", "agent_status": "working"}}
        self.env["HERDR_PLUGIN_EVENT_JSON"] = json.dumps(started)
        self.assertEqual(self.hook()[0], 0)
        self.assertEqual(self.received(), DONE)
        self.watch()
        self.assertEqual(self.wait_for(DONE), DONE)

    def test_the_event_that_started_the_watcher_is_not_taken_for_news(self):
        self.panes(("idle", "claude", "w1:p1"))
        started = {"data": {"pane_id": "w1:p1", "agent_status": "working"}}
        self.env["HERDR_PLUGIN_EVENT_JSON"] = json.dumps(started)
        self.watch()
        idle = report("state=idle:app=claude")
        self.assertEqual(self.wait_for(idle), idle)

    def test_a_reconnect_between_two_looks_is_still_a_new_client(self):
        self.watch()
        self.assertEqual(self.wait_for(WORKING), WORKING)
        self.detach()
        self.attach()
        self.assertEqual(self.wait_for(WORKING), WORKING)

    def test_a_client_that_stays_is_reported_to_once(self):
        self.watch()
        self.assertEqual(self.wait_for(WORKING), WORKING)
        self.assertEqual(self.wait_for(WORKING, timeout=2.2), b"")

    def test_it_exits_within_two_seconds_when_its_parent_goes(self):
        parent = self.watch(command=[sys.executable, "-c", PARENT])
        self.assertEqual(self.wait_for(WORKING, timeout=5), WORKING)
        parent.kill()
        start = time.monotonic()
        parent.communicate(timeout=10)  # returns when the watcher has closed the pipes too
        self.assertLess(time.monotonic() - start, 2)

    def test_a_disabled_plugin_ends_it_without_a_report(self):
        self.plugins(enabled=False)
        code, err = self.finish(self.watch())
        self.assertEqual(code, 0)
        self.assertEqual(err.count("stopping"), 1)
        self.assertEqual(self.received(), b"")

    def test_a_second_watcher_started_by_an_event_exits_at_once(self):
        self.watch()
        self.locked()
        start = time.monotonic()
        self.assertEqual(self.finish(self.watch()), (0, ""))
        self.assertLess(time.monotonic() - start, 1)

    def test_a_startup_watcher_takes_over_from_one_that_is_going(self):
        first = self.watch()
        self.locked()
        second = self.watch("--startup")
        time.sleep(0.5)
        self.assertIsNone(second.poll())
        first.kill()
        first.wait()
        self.received()
        self.detach()
        self.attach()
        self.assertEqual(self.wait_for(WORKING), WORKING)
        self.assertIsNone(second.poll())

    def test_a_startup_watcher_gives_up_after_three_seconds(self):
        self.watch()
        self.locked()
        start = time.monotonic()
        self.assertEqual(self.finish(self.watch("--startup"))[0], 0)
        self.assertTrue(2.5 < time.monotonic() - start < 4)

    def test_a_watcher_that_herdr_did_not_start_says_so(self):
        del self.env["HERDR_PLUGIN_ROOT"]
        code, err = self.finish(self.watch())
        self.assertNotEqual(code, 0)
        self.assertIn("HERDR_PLUGIN_ROOT", err)

    def test_a_cause_is_logged_once(self):
        self.fake(f'if [ "$1" = plugin ]; then cat "{self.directory}/plugins"; else exit 1; fi')
        process = self.watch()
        time.sleep(2.5)
        process.kill()
        err = process.communicate()[1].decode()
        self.assertEqual(err.count("cannot read panes"), 1, err)


class Stop(Exception):
    pass


class LoopTest(unittest.TestCase):
    """The loop with a clock, clients, answers and reports made up: one look per second."""

    def setUp(self):
        self.now = 0.0
        self.looks = 0
        self.last = 100
        self.clients = lambda look: [Terminal(1, "/dev/pts/1")]
        self.enabled = lambda look: True
        self.takes = lambda look, tty: True
        self.checked, self.reported = [], []
        for patch in (
            mock.patch.object(watcher.time, "monotonic", lambda: self.now),
            mock.patch.object(watcher.time, "sleep", self.sleep),
            mock.patch.object(watcher.os, "getppid", return_value=7),
            mock.patch.object(watcher, "find_client_processes", self.find),
            mock.patch.object(watcher, "read_plugin_enabled", self.check),
            mock.patch.object(watcher.main, "report_to", self.report_to),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def sleep(self, seconds):
        self.now += seconds
        self.looks += 1
        if self.looks >= self.last:
            raise Stop

    def find(self, socket_path, cache=None):
        return self.clients(self.looks)

    def check(self, *_):
        self.checked.append(self.looks)
        return self.enabled(self.looks)

    def report_to(self, find):
        ttys = find("socket")
        self.reported.append((self.looks, ttys))
        return [tty for tty in ttys if self.takes(self.looks, tty)]

    def run_loop(self):
        """Return True when the watcher stopped by itself."""
        try:
            watcher.watch_clients("socket", str(ROOT), 7)
        except Stop:
            return False
        return True

    def test_the_plugin_is_checked_every_thirty_seconds(self):
        self.assertFalse(self.run_loop())
        self.assertEqual(self.checked, [0, 30, 60, 90])
        self.assertEqual(self.reported, [(0, ["/dev/pts/1"])])

    def test_the_plugin_is_checked_before_reporting_to_a_new_client(self):
        self.clients = lambda look: [Terminal(1 if look < 5 else 2, "/dev/pts/1")]
        self.last = 10
        self.run_loop()
        self.assertEqual(self.checked, [0, 5])
        self.assertEqual([look for look, _ in self.reported], [0, 5])

    def test_one_slow_or_odd_answer_is_not_a_reason_to_exit(self):
        for answer in (None, False):
            with self.subTest(answer=answer):
                self.looks, self.checked, self.reported = 0, [], []
                self.enabled = lambda look, answer=answer: answer if look == 0 else True
                self.last = 5
                self.assertFalse(self.run_loop())
                self.assertEqual(self.reported, [(1, ["/dev/pts/1"])])

    def test_it_exits_after_three_answers_in_a_row_that_are_not_yes(self):
        for answer in (None, False):
            with self.subTest(answer=answer):
                self.looks, self.checked, self.reported = 0, [], []
                self.enabled = lambda look, answer=answer: True if look < 30 else answer
                with self.assertLogs("herdr_termius.watcher"):
                    self.assertTrue(self.run_loop())
                self.assertEqual(self.checked, [0, 30, 31, 32])

    def test_a_refused_report_is_tried_again_on_the_next_looks(self):
        self.takes = lambda look, tty: look == 3
        self.run_loop()
        self.assertEqual([look for look, _ in self.reported], [0, 1, 2, 3])

    def test_it_gives_up_on_a_client_after_ten_looks(self):
        self.takes = lambda look, tty: False
        with self.assertLogs("herdr_termius.watcher"):
            self.run_loop()
        self.assertEqual([look for look, _ in self.reported], list(range(10)))

    def test_only_the_client_that_refused_is_tried_again(self):
        self.clients = lambda look: [Terminal(1, "/dev/pts/1"), Terminal(2, "/dev/pts/2")]
        self.takes = lambda look, tty: tty == "/dev/pts/1" or look == 1
        self.run_loop()
        self.assertEqual(self.reported, [(0, ["/dev/pts/1", "/dev/pts/2"]), (1, ["/dev/pts/2"])])

    def test_a_status_that_cannot_be_read_is_tried_again(self):
        answers = iter([None, ["/dev/pts/1"]])
        with mock.patch.object(watcher.main, "report_to", lambda find: next(answers)):
            self.run_loop()

    def test_it_stops_when_the_parent_changes(self):
        with mock.patch.object(watcher.os, "getppid", lambda: 7 if self.looks < 4 else 1):
            self.assertTrue(self.run_loop())
        self.assertEqual(self.looks, 4)


class OnceTest(unittest.TestCase):
    def test_a_repeated_message_passes_once(self):
        once = watcher.Once()

        def passes(message, *args):
            return bool(once.filter(logging.LogRecord("a", 30, "", 0, message, args, None)))

        self.assertTrue(passes("cannot %s", "a"))
        self.assertFalse(passes("cannot %s", "a"))
        self.assertTrue(passes("cannot %s", "b"))


@unittest.skipUnless(sys.version_info >= (3, 11), "needs Python 3.11 to read TOML")
class ManifestTest(unittest.TestCase):
    def test_the_watcher_starts_with_the_server_and_on_a_status_change(self):
        import tomllib

        manifest = tomllib.loads((ROOT / "herdr-plugin.toml").read_text(encoding="utf-8"))
        command = ["python3", "-m", "herdr_termius.watcher"]
        self.assertEqual(manifest["startup"], [{"command": [*command, "--startup"]}])
        self.assertIn({"on": "pane.agent_status_changed", "command": command}, manifest["events"])
        self.assertEqual(manifest["id"], watcher.PLUGIN_ID)


def watchers(directory):
    """Return the pids of the watchers of the Herdr under `directory`. Linux only."""
    found = []
    for folder in Path("/proc").iterdir():
        try:
            if b"herdr_termius.watcher" not in (folder / "cmdline").read_bytes():
                continue
            if os.fsencode(str(directory)) in (folder / "environ").read_bytes():
                found.append(int(folder.name))
        except OSError:
            continue
    return found


@unittest.skipUnless(LIVE and sys.platform == "linux", "set HERDR_TERMIUS_LIVE=1 on Linux")
class LiveTest(unittest.TestCase):
    """Against an isolated Herdr: reconnect, stop the server, unlink."""

    def assert_receives(self, lab, client, expected, timeout=2):
        deadline = time.monotonic() + timeout
        while expected not in client.output() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertIn(expected, client.output(), lab.cli("plugin", "log", "list"))

    def assert_gone(self, lab, timeout):
        deadline = time.monotonic() + timeout
        while watchers(lab.dir) and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertEqual(watchers(lab.dir), [])

    def start(self, lab):
        """Link the plugin, change a status and attach a client that must hear of it."""
        first = lab.attach()
        lab.cli("plugin", "link", str(ROOT))
        lab.report(lab.panes()[0]["pane_id"], "claude", "working")
        self.assert_receives(lab, first, WORKING)
        first.close()
        lab.report(lab.panes()[0]["pane_id"], "claude", "blocked")
        time.sleep(1)  # let the status hook finish, so that only the watcher can tell the next one
        second = lab.attach()
        self.assert_receives(lab, second, report("state=blocked:kind=question:app=claude"))
        self.assertEqual(len(watchers(lab.dir)), 1)
        return second

    def test_the_status_returns_and_no_watcher_outlives_the_server(self):
        from tools.herdr_lab import Lab

        with Lab() as lab:
            client = self.start(lab)
            lab.cli("server", "stop")
            client.close()
            self.assert_gone(lab, 2)

    def test_unlinking_ends_the_watcher(self):
        from tools.herdr_lab import Lab

        with Lab() as lab:
            self.start(lab)
            lab.cli("plugin", "unlink", "herdr-termius")
            lab.attach()  # a new client makes the watcher look at once
            self.assert_gone(lab, 5)


class ReportToTest(Session):
    def test_it_names_the_terminals_that_took_the_report(self):
        self.panes(("done", "claude"))
        missing = str(self.directory / "gone")
        with mock.patch.dict(os.environ, self.env, clear=True), self.assertLogs("herdr_termius"):
            self.assertEqual(main.report_to(lambda _: [missing, self.tty]), [self.tty])
        self.assertEqual(self.received(), DONE)

    def test_nothing_to_read_is_told_apart_from_no_terminals(self):
        self.fake("exit 1")
        with mock.patch.dict(os.environ, self.env, clear=True), self.assertLogs("herdr_termius"):
            self.assertIsNone(main.report_to(lambda _: [self.tty]))


if __name__ == "__main__":
    unittest.main()
