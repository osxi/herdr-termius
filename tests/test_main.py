"""The hook from end to end: the manifest's command, a fake `herdr` and a pseudo-terminal.

The Herdr client is a stand-in: `cat` started under the name `herdr`, drawing on the
pseudo-terminal and keeping the session's `herdr-client.log` open.
"""

import fcntl
import json
import os
import pty
import shutil
import subprocess
import sys
import tempfile
import time
import tty
import unittest
from pathlib import Path
from unittest import mock

from herdr_termius import main

ROOT = Path(__file__).resolve().parent.parent
HOOK = [sys.executable, "-m", "herdr_termius.main"]
EVENTS_THAT_CAN_REMOVE_AN_AGENT = (
    "pane.closed",
    "pane.exited",
    "pane.agent_detected",
    "tab.closed",
    "workspace.closed",
)
LIVE = os.environ.get("HERDR_TERMIUS_LIVE") and shutil.which("herdr")


def report(state):
    return f"\x1b]7501;{state}\x1b\\".encode()


class Session(unittest.TestCase):
    """A session directory with one attached client and a fake `herdr`."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name).resolve()
        self.state = self.directory / "state"
        self.master, slave = pty.openpty()
        self.addCleanup(os.close, self.master)
        self.addCleanup(os.close, slave)
        tty.setraw(slave)
        os.set_blocking(self.master, False)
        self.tty = os.ttyname(slave)
        self.slave = slave
        self.attach()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("HERDR_")}
        self.env.update(
            HERDR_BIN_PATH=str(self.directory / "fake"),
            HERDR_SOCKET_PATH=str(self.directory / "herdr.sock"),
            HERDR_PLUGIN_STATE_DIR=str(self.state),
        )
        self.fake(f'cat "{self.directory}/panes"')

    def attach(self):
        """Start a client on the pseudo-terminal."""
        with (self.directory / "herdr-client.log").open("w") as log:
            self.client = subprocess.Popen(
                ["herdr"],
                executable=shutil.which("cat"),
                stdin=subprocess.PIPE,
                stdout=self.slave,
                pass_fds=[log.fileno()],
                env={},
            )
        self.addCleanup(self.client.wait)
        self.addCleanup(self.client.stdin.close)

    def detach(self):
        self.client.stdin.close()
        self.client.wait(5)

    def fake(self, body):
        path = self.directory / "fake"
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o700)

    def panes(self, *panes):
        keys = ("agent_status", "agent", "pane_id")
        listed = [dict(zip(keys, pane)) for pane in panes]
        (self.directory / "panes").write_text(json.dumps({"result": {"panes": listed}}))

    def start(self, command=HOOK):
        process = subprocess.Popen(
            command, cwd=ROOT, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        self.addCleanup(process.wait)
        return process

    def finish(self, process):
        out, err = process.communicate(timeout=10)
        self.assertEqual(out, b"")
        return process.returncode, err.decode()

    def hook(self, command=HOOK):
        return self.finish(self.start(command))

    def received(self):
        data = b""
        deadline = time.monotonic() + 0.2
        while time.monotonic() < deadline:
            try:
                data += os.read(self.master, 65536)
            except BlockingIOError:
                time.sleep(0.005)
        return data


class HookTest(Session):
    def test_the_status_reaches_the_client_terminal_within_two_seconds(self):
        self.panes(("working", "claude"), ("unknown",))
        start = time.monotonic()
        code, err = self.hook()
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(self.received(), report("state=working:app=claude"))
        self.assertLess(time.monotonic() - start, 2)

    def test_what_is_sent_for_each_kind_of_pane_list(self):
        cases = [
            ([("blocked", "codex")], "state=blocked:kind=question:app=codex"),
            ([("done", "an agent")], "state=done"),
            ([("blocked", "a:b")], "state=blocked:kind=question"),
            ([("unknown",)], "state=clear"),
            ([], "state=clear"),
        ]
        for panes, expected in cases:
            with self.subTest(panes=panes):
                self.panes(*panes)
                self.assertEqual(self.hook()[0], 0)
                self.assertEqual(self.received(), report(expected))

    def test_nothing_is_sent_when_the_panes_cannot_be_read(self):
        self.fake("echo secret; exit 1")
        code, err = self.hook()
        self.assertNotEqual(code, 0)
        self.assertIn("cannot read panes", err)
        self.assertNotIn("secret", err)
        self.assertEqual(self.received(), b"")

    def test_a_hook_that_herdr_did_not_start_says_so(self):
        for name in ("HERDR_SOCKET_PATH", "HERDR_PLUGIN_STATE_DIR"):
            with self.subTest(name=name), mock.patch.dict(self.env):
                del self.env[name]
                code, err = self.hook()
                self.assertNotEqual(code, 0)
                self.assertIn(name, err)

    def test_a_state_directory_that_cannot_be_used_is_logged(self):
        self.state.write_text("in the way")
        code, err = self.hook()
        self.assertNotEqual(code, 0)
        self.assertIn("cannot lock", err)

    def test_a_slow_herdr_does_not_keep_the_hook_alive(self):
        self.fake("exec sleep 5")
        start = time.monotonic()
        code, err = self.hook()
        self.assertLess(time.monotonic() - start, 1)
        self.assertNotEqual(code, 0)
        self.assertIn("cannot read panes", err)

    def lock_file(self):
        self.panes()
        self.hook()
        self.received()
        (path,) = self.state.glob("report-*.lock")
        return path

    def test_the_lock_file_holds_no_data_and_belongs_to_one_session(self):
        path = self.lock_file()
        self.assertEqual(path.read_bytes(), b"")
        self.env["HERDR_SOCKET_PATH"] = str(self.directory / "other" / "herdr.sock")
        self.hook()
        self.assertEqual(len(list(self.state.iterdir())), 2)

    def test_a_lock_that_stays_taken_ends_the_hook_within_one_second(self):
        with self.lock_file().open() as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            start = time.monotonic()
            code, err = self.hook()
            self.assertLess(time.monotonic() - start, 1)
        self.assertNotEqual(code, 0)
        self.assertIn("cannot lock", err)
        self.assertEqual(self.received(), b"")

    def test_a_hook_with_a_slow_read_does_not_overwrite_a_newer_status(self):
        started = self.directory / "started"
        self.fake(
            f'answer=$(cat "{self.directory}/panes")\n'
            f'if mkdir "{started}" 2>/dev/null; then sleep 0.3; fi\n'
            'echo "$answer"'
        )
        self.panes(("working", "claude"))
        first = self.start()
        deadline = time.monotonic() + 5
        while not started.exists() and time.monotonic() < deadline:
            time.sleep(0.005)
        self.panes(("done", "claude"))
        second = self.start()
        self.assertEqual(self.finish(first), (0, ""))
        self.assertEqual(self.finish(second), (0, ""))
        self.assertEqual(
            self.received(),
            report("state=working:app=claude") + report("state=done:app=claude"),
        )


class DoneTest(Session):
    """An agent that stops working counts as done (CDR-0002)."""

    def step(self, status, event=None):
        self.panes((status, "claude", "w1:p1"))
        data = {"pane_id": "w1:p1", "agent_status": event or status}
        self.env["HERDR_PLUGIN_EVENT_JSON"] = json.dumps({"event": "x", "data": data})
        self.assertEqual(self.hook(), (0, ""))
        return self.received()

    def state_file(self):
        (path,) = self.state.glob("worked-*.json")
        return path

    def test_working_then_idle_is_reported_as_done(self):
        self.assertEqual(self.step("idle"), report("state=idle:app=claude"))
        self.assertEqual(self.step("working"), report("state=working:app=claude"))
        self.assertEqual(self.step("idle"), report("state=done:app=claude"))

    def test_a_hook_for_working_that_runs_after_the_agent_stopped(self):
        self.assertEqual(self.step("idle", event="working"), report("state=done:app=claude"))

    def test_the_file_holds_pane_ids_only(self):
        self.step("working")
        stored = json.loads(self.state_file().read_text())
        self.assertEqual(stored["panes"], ["w1:p1"])
        self.assertEqual(set(stored), {"server", "panes", "working"})
        self.assertEqual(self.state_file().stat().st_mode & 0o777, 0o600)

    def test_a_restarted_server_starts_afresh(self):
        socket = self.directory / "herdr.sock"
        socket.touch()
        self.step("working")
        os.utime(socket, ns=(1, 1))
        self.assertEqual(self.step("idle"), report("state=idle:app=claude"))

    def test_a_damaged_file_counts_as_empty(self):
        self.step("working")
        for text in ("", "nonsense", "[]", '{"server": 0, "panes": 7}', '{"panes": [["x"]]}'):
            with self.subTest(text=text):
                self.state_file().write_text(text)
                self.assertEqual(self.step("idle"), report("state=idle:app=claude"))

    def test_a_file_that_cannot_be_written_does_not_stop_the_report(self):
        self.step("working")
        path = self.state_file()
        path.unlink()
        path.mkdir()
        self.panes(("working", "claude", "w1:p1"))
        code, err = self.hook()
        self.assertEqual(code, 0)
        self.assertIn("cannot remember", err)
        self.assertEqual(self.received(), report("state=working:app=claude"))


class FinishWhileOthersWorkTest(Session):
    """A finished agent is announced although another one keeps the status at working."""

    DONE = report("state=done:app=claude")
    WORKING = report("state=working:app=codex")
    BOTH_WORKING = report("state=working")

    def step(self, claude, codex="working", event=None):
        self.panes((claude, "claude", "w1:p1"), (codex, "codex", "w1:p2"))
        self.env.pop("HERDR_PLUGIN_EVENT_JSON", None)
        if event:
            data = {"pane_id": event, "agent_status": "working"}
            self.env["HERDR_PLUGIN_EVENT_JSON"] = json.dumps({"event": "x", "data": data})
        self.assertEqual(self.hook(), (0, ""))
        return self.received()

    def attach_report(self):
        with mock.patch.dict(os.environ, self.env, clear=True):
            sent = main.send_status(
                lambda _: [self.tty],
                self.env["HERDR_SOCKET_PATH"],
                self.state,
                time.monotonic() + 2,
                self.env["HERDR_BIN_PATH"],
            )
        self.assertTrue(sent)
        return self.received()

    def state_file(self):
        (path,) = self.state.glob("worked-*.json")
        return path

    def test_done_then_working_is_sent_once(self):
        self.assertEqual(self.step("working"), self.BOTH_WORKING)
        self.assertEqual(self.step("idle"), self.DONE + self.WORKING)
        self.assertEqual(self.step("idle"), self.WORKING)

    def test_an_agent_that_works_again_is_announced_again(self):
        self.step("working")
        self.step("idle")
        self.assertEqual(self.step("working"), self.BOTH_WORKING)
        self.assertEqual(self.step("idle"), self.DONE + self.WORKING)

    def test_a_done_that_herdr_reports_is_announced(self):
        self.step("working")
        self.assertEqual(self.step("done"), self.DONE + self.WORKING)
        self.assertEqual(self.step("idle"), self.WORKING)

    def test_a_start_that_was_only_seen_as_an_event_is_announced(self):
        self.assertEqual(self.step("idle", event="w1:p1"), self.DONE + self.WORKING)

    def test_two_agents_that_finish_together_leave_the_true_status_last(self):
        self.step("working")
        self.assertEqual(self.step("idle", "idle"), report("state=done"))

    def test_two_kinds_that_finish_together_are_not_named(self):
        def step(claude, codex):
            self.panes(
                (claude, "claude", "w1:p1"),
                (codex, "codex", "w1:p2"),
                ("working", "pi", "w1:p3"),
            )
            self.assertEqual(self.hook(), (0, ""))
            return self.received()

        step("working", "working")
        self.assertEqual(
            step("idle", "idle"), report("state=done") + report("state=working:app=pi")
        )

    def test_a_blocked_agent_is_not_hidden(self):
        self.step("working")
        self.assertEqual(
            self.step("idle", "blocked"), report("state=blocked:kind=question:app=codex")
        )
        self.assertEqual(self.step("idle"), self.WORKING)

    def test_blocked_then_idle_is_not_a_finish(self):
        self.step("working")
        self.step("blocked")
        self.assertEqual(self.step("idle"), self.WORKING)

    def test_a_closed_pane_is_not_a_finish(self):
        self.step("working")
        self.panes(("working", "codex", "w1:p2"))
        self.assertEqual(self.hook(), (0, ""))
        self.assertEqual(self.received(), self.WORKING)

    def test_an_attach_neither_announces_a_finish_nor_uses_it_up(self):
        self.step("working")
        self.panes(("idle", "claude", "w1:p1"), ("working", "codex", "w1:p2"))
        self.assertEqual(self.attach_report(), self.WORKING)
        self.assertEqual(self.step("idle"), self.DONE + self.WORKING)
        self.assertEqual(self.attach_report(), self.WORKING)

    def test_the_file_still_holds_pane_ids_only(self):
        self.step("working")
        stored = json.loads(self.state_file().read_text())
        self.assertEqual(set(stored), {"server", "panes", "working"})
        self.assertEqual(stored["working"], ["w1:p1", "w1:p2"])
        self.assertEqual(self.state_file().stat().st_mode & 0o777, 0o600)

    def test_a_file_from_the_previous_version_still_loads(self):
        self.step("working")
        stored = json.loads(self.state_file().read_text())
        del stored["working"]
        self.state_file().write_text(json.dumps(stored))
        self.assertEqual(self.step("idle"), report("state=working:app=codex"))
        self.assertEqual(self.step("idle", "idle"), report("state=done"))

    def test_a_restarted_server_announces_nothing_from_before(self):
        socket = self.directory / "herdr.sock"
        socket.touch()
        self.step("working")
        os.utime(socket, ns=(1, 1))
        self.assertEqual(self.step("idle"), self.WORKING)


class ReportTest(Session):
    """The reusable step, run in this process."""

    def setUp(self):
        super().setUp()
        self.panes(("idle", "claude"))
        patcher = mock.patch.dict(os.environ, self.env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_it_can_be_called_again(self):
        self.assertTrue(main.report())
        self.assertTrue(main.report())
        self.assertEqual(self.received(), report("state=idle:app=claude") * 2)

    def test_a_terminal_that_refuses_a_report_is_not_a_failure(self):
        missing = str(self.directory / "gone")
        found = mock.patch.object(main, "find_clients", return_value=[missing, self.tty])
        with found, self.assertLogs("herdr_termius.writer"):
            self.assertTrue(main.report())
        self.assertEqual(self.received(), report("state=idle:app=claude"))

    def test_a_slow_search_for_clients_is_cut_off(self):
        with mock.patch.object(main, "find_clients", lambda _: time.sleep(5)):
            start = time.monotonic()
            with self.assertLogs("herdr_termius.main") as logs:
                self.assertFalse(main.report())
        self.assertLess(time.monotonic() - start, 1)
        self.assertIn("too long", logs.output[0])


@unittest.skipUnless(sys.version_info >= (3, 11), "needs Python 3.11 to read TOML")
class ManifestTest(Session):
    def manifest(self):
        import tomllib

        return tomllib.loads((ROOT / "herdr-plugin.toml").read_text(encoding="utf-8"))

    def test_the_manifest_follows_the_contract(self):
        manifest = self.manifest()
        self.assertEqual(manifest["id"], "herdr-termius")
        self.assertEqual(manifest["min_herdr_version"], "0.9.5")
        self.assertEqual(manifest["platforms"], ["linux", "macos"])
        self.assertTrue(manifest["name"] and manifest["version"])
        self.assertNotIn("build", manifest)
        self.assertEqual(
            manifest["events"][0],
            {"on": "pane.agent_status_changed", "command": ["python3", "-m", "herdr_termius.main"]},
        )
        hook = ["python3", "-m", "herdr_termius.main"]
        for event in EVENTS_THAT_CAN_REMOVE_AN_AGENT:
            self.assertIn({"on": event, "command": hook}, manifest["events"])
        self.assertEqual(len(manifest["events"]), 1 + len(EVENTS_THAT_CAN_REMOVE_AN_AGENT))
        self.assertNotIn("startup", manifest)

    def hook_for(self, event):
        """Run what the manifest names for `event` to send the status."""
        (command,) = (
            entry["command"]
            for entry in self.manifest()["events"]
            if entry["on"] == event and entry["command"][-1] == "herdr_termius.main"
        )
        self.assertEqual(self.hook(command), (0, ""))

    def test_each_way_to_close_a_pane_updates_the_status_through_its_own_event(self):
        for event in ("pane.closed", "tab.closed", "workspace.closed"):
            for others, expected in (
                ([("working", "codex")], "state=working:app=codex"),
                ([("unknown",)], "state=clear"),
            ):
                with self.subTest(event=event, others=others):
                    self.panes(("blocked", "claude"), *others)
                    self.hook_for("pane.agent_status_changed")
                    self.assertEqual(
                        self.received(), report("state=blocked:kind=question:app=claude")
                    )
                    self.panes(*others)
                    start = time.monotonic()
                    self.hook_for(event)
                    self.assertEqual(self.received(), report(expected))
                    self.assertLess(time.monotonic() - start, 2)

    def test_an_agent_that_exits_clears_the_status(self):
        for event in ("pane.agent_detected", "pane.exited"):
            with self.subTest(event=event):
                self.panes(("blocked", "claude"))
                self.hook_for("pane.agent_status_changed")
                self.received()
                self.panes(("unknown",))
                self.hook_for(event)
                self.assertEqual(self.received(), report("state=clear"))

    def test_the_manifests_command_runs_in_the_plugin_directory_as_it_is(self):
        self.panes(("working", "claude"))
        self.assertEqual(self.hook(self.manifest()["events"][0]["command"]), (0, ""))
        self.assertEqual(self.received(), report("state=working:app=claude"))


@unittest.skipUnless(LIVE, "set HERDR_TERMIUS_LIVE=1 to run against an isolated Herdr")
class LiveTest(unittest.TestCase):
    def test_a_status_change_reaches_the_linked_plugins_client(self):
        from tools.herdr_lab import Lab

        with Lab() as lab:
            client = lab.attach()
            lab.cli("plugin", "link", str(ROOT))
            pane = lab.panes()[0]["pane_id"]
            for state, expected in (
                ("working", "state=working:app=claude"),
                ("blocked", "state=blocked:kind=question:app=claude"),
                ("idle", "state=idle:app=claude"),
                ("working", "state=working:app=claude"),
                ("idle", "state=done:app=claude"),
            ):
                lab.report(pane, "claude", state)
                deadline = time.monotonic() + 2
                while report(expected) not in client.output() and time.monotonic() < deadline:
                    time.sleep(0.05)
                self.assertIn(report(expected), client.output(), lab.cli("plugin", "log", "list"))

    def test_an_agent_that_finishes_while_another_works_is_announced(self):
        from tools.herdr_lab import Lab

        with Lab() as lab:
            client = lab.attach()
            lab.cli("plugin", "link", str(ROOT))
            first = lab.panes()[0]["pane_id"]
            lab.cli("pane", "split", first, "--direction", "right")
            (second,) = (p["pane_id"] for p in lab.panes() if p["pane_id"] != first)
            done = report("state=done:app=claude")
            for pane, agent, state, expected in (
                (first, "claude", "working", report("state=working:app=claude")),
                (second, "codex", "working", report("state=working")),
                (first, "claude", "idle", done + report("state=working:app=codex")),
                (second, "codex", "idle", report("state=done")),
            ):
                mark = len(client.output())
                lab.report(pane, agent, state)
                deadline = time.monotonic() + 2
                while expected not in client.output()[mark:] and time.monotonic() < deadline:
                    time.sleep(0.05)
                self.assertIn(expected, client.output()[mark:], lab.cli("plugin", "log", "list"))

    def test_an_agent_that_goes_away_clears_the_status(self):
        from tools.herdr_lab import Lab

        with Lab() as lab:
            client = lab.attach()
            lab.cli("plugin", "link", str(ROOT))
            first = lab.panes()[0]["pane_id"]

            def create(*args):
                before = {pane["pane_id"] for pane in lab.panes()}
                lab.cli(*args)
                (new,) = (pane for pane in lab.panes() if pane["pane_id"] not in before)
                return new

            def blocked_then_gone(pane, *args):
                for expected, action in (
                    (
                        "state=blocked:kind=question:app=claude",
                        lambda: lab.report(pane, "claude", "blocked"),
                    ),
                    ("state=clear", lambda: lab.cli(*args)),
                ):
                    mark = len(client.output())
                    action()
                    deadline = time.monotonic() + 2
                    while report(expected) not in client.output()[mark:]:
                        if time.monotonic() >= deadline:
                            self.fail(f"{args}: no {expected}\n{lab.cli('plugin', 'log', 'list')}")
                        time.sleep(0.05)

            pane = create("pane", "split", first, "--direction", "right")["pane_id"]
            blocked_then_gone(pane, "pane", "close", pane)
            new = create("tab", "create")
            blocked_then_gone(new["pane_id"], "tab", "close", new["tab_id"])
            new = create("workspace", "create")
            blocked_then_gone(new["pane_id"], "workspace", "close", new["workspace_id"])
            release = ("pane", "release-agent", first, "--source", "lab", "--agent", "claude")
            blocked_then_gone(first, *release)


if __name__ == "__main__":
    unittest.main()
