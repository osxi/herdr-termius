"""Reading panes through a fake `herdr` command."""

import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from herdr_termius import herdr
from herdr_termius.status import Pane

LOGGER = "herdr_termius.herdr"


class ReadPanesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def fake(self, body):
        path = self.directory / "herdr"
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o700)
        return str(path)

    def answer(self, text, status=0):
        (self.directory / "answer").write_text(text)
        return self.fake(f'cat "{self.directory}/answer"; exit {status}')

    def assert_unreadable(self, command, timeout=5):
        with self.assertLogs(LOGGER) as logs:
            self.assertIsNone(herdr.read_panes(command, timeout))
        self.assertNotIn("secret", "\n".join(logs.output))

    def test_panes_with_and_without_an_agent(self):
        command = self.answer(
            '{"result": {"panes": [{"agent": "claude", "agent_status": "working",'
            ' "pane_id": "w1:p1", "title": "secret"}, {"agent_status": "unknown"}]}}'
        )
        self.assertEqual(
            herdr.read_panes(command), [Pane("claude", "working", "w1:p1"), Pane(None, "unknown")]
        )

    def test_it_asks_for_the_pane_list(self):
        command = self.fake('[ "$*" = "pane list" ] && echo \'{"result": {"panes": []}}\'')
        self.assertEqual(herdr.read_panes(command), [])

    def test_an_answer_that_is_not_a_pane_list_is_unreadable(self):
        for text in (
            "secret",
            "",
            "[]",
            "{}",
            '{"error": "secret"}',
            '{"result": {"panes": "secret"}}',
            '{"result": {"panes": ["secret"]}}',
        ):
            with self.subTest(text=text):
                self.assert_unreadable(self.answer(text))

    def test_values_of_the_wrong_type_are_dropped(self):
        command = self.answer('{"result": {"panes": [{"agent": ["x"], "agent_status": 7}]}}')
        self.assertEqual(herdr.read_panes(command), [Pane(None, None)])

    def test_a_failing_command_is_unreadable(self):
        self.assert_unreadable(self.answer('{"result": {"panes": []}}', status=1))

    def test_a_missing_command_is_unreadable(self):
        self.assert_unreadable(str(self.directory / "missing"))

    def test_a_slow_command_is_stopped(self):
        start = time.monotonic()
        self.assert_unreadable(self.fake("exec sleep 5"), timeout=0.1)
        self.assertLess(time.monotonic() - start, 1)

    def test_the_command_comes_from_the_environment(self):
        command = self.answer('{"result": {"panes": []}}')
        with mock.patch.dict(herdr.os.environ, {"HERDR_BIN_PATH": command}):
            self.assertEqual(herdr.read_panes(), [])


class ReadPluginTest(unittest.TestCase):
    ROOT = "/srv/demo/plugin"
    setUp = ReadPanesTest.setUp
    fake = ReadPanesTest.fake
    answer = ReadPanesTest.answer

    def listed(self, *plugins, status=0):
        keys = ("plugin_id", "enabled", "plugin_root")
        listed = [dict(zip(keys, plugin)) for plugin in plugins]
        return self.answer(json.dumps({"result": {"plugins": listed}}), status)

    def read(self, command, timeout=5):
        return herdr.read_plugin_enabled("herdr-termius", self.ROOT, command, timeout)

    def test_the_plugin_enabled_with_the_same_root(self):
        command = self.listed(("other", False, "/x"), ("herdr-termius", True, self.ROOT + "/"))
        self.assertIs(self.read(command), True)

    def test_the_plugin_disabled_removed_or_installed_elsewhere(self):
        for plugins in (
            [("herdr-termius", False, self.ROOT)],
            [("herdr-termius", True, "/srv/demo/other")],
            [],
        ):
            with self.subTest(plugins=plugins):
                self.assertIs(self.read(self.listed(*plugins)), False)

    def test_an_answer_that_cannot_be_read_is_neither(self):
        for command, timeout in (
            (lambda: self.answer("secret"), 5),
            (lambda: self.answer('{"result": {"plugins": ["secret"]}}'), 5),
            (lambda: self.listed(status=1), 5),
            (lambda: self.fake("exec sleep 5"), 0.1),
        ):
            with self.assertLogs(LOGGER) as logs:
                self.assertIsNone(self.read(command(), timeout))
            self.assertNotIn("secret", "\n".join(logs.output))


class ReadStartedTest(unittest.TestCase):
    def read(self, text):
        with mock.patch.dict(herdr.os.environ, {"HERDR_PLUGIN_EVENT_JSON": text}):
            return herdr.read_started()

    def test_the_pane_whose_agent_started_working(self):
        event = '{"event": "x", "data": {"pane_id": "w1:p1", "agent_status": "%s"}}'
        self.assertEqual(self.read(event % "working"), "w1:p1")
        self.assertIsNone(self.read(event % "idle"))

    def test_anything_else_is_no_start(self):
        for text in (
            "",
            "secret",
            "[]",
            "{}",
            '{"data": 7}',
            '{"data": {"agent_status": "working"}}',
        ):
            with self.subTest(text=text):
                self.assertIsNone(self.read(text))
        with mock.patch.dict(herdr.os.environ, clear=True):
            self.assertIsNone(herdr.read_started())


if __name__ == "__main__":
    unittest.main()
