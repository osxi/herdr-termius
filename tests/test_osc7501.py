import inspect
import unittest

from herdr_termius import osc7501
from herdr_termius.osc7501 import encode


class EncodeTest(unittest.TestCase):
    def test_exact_bytes(self):
        cases = [
            (("working", "claude"), b"\x1b]7501;state=working:app=claude\x1b\\"),
            (("blocked", "codex"), b"\x1b]7501;state=blocked:app=codex\x1b\\"),
            (
                ("blocked", "claude", "question"),
                b"\x1b]7501;state=blocked:kind=question:app=claude\x1b\\",
            ),
            (("done", "claude"), b"\x1b]7501;state=done:app=claude\x1b\\"),
            (("idle", "claude"), b"\x1b]7501;state=idle:app=claude\x1b\\"),
            (("idle",), b"\x1b]7501;state=idle\x1b\\"),
            (("clear",), b"\x1b]7501;state=clear\x1b\\"),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertEqual(encode(*args), expected)

    def test_app_uses_the_allowed_characters_and_length(self):
        self.assertIn(b"app=A-z_0.9+", encode("idle", "A-z_0.9+"))
        self.assertIn(b"a" * 32, encode("idle", "a" * 32))
        for app in [
            "",
            "a" * 33,
            "two words",
            "a:b",
            "a\x1b",
            "a\n",
            "a\x07",
            "caf\u00e9",
            "a/b",
            7,
        ]:
            with self.subTest(app=app), self.assertRaises(ValueError):
                encode("idle", app)

    def test_unknown_states_are_refused(self):
        for state in ["", "unknown", "BLOCKED", "idle\n", "idle:id=x", None]:
            with self.subTest(state=state), self.assertRaises(ValueError):
                encode(state)

    def test_kind_only_goes_with_blocked_and_must_be_known(self):
        for args in [("idle", None, "question"), ("blocked", None, "other")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                encode(*args)

    def test_clear_takes_nothing_else(self):
        with self.assertRaises(ValueError):
            encode("clear", "claude")

    def test_no_function_accepts_prompts_paths_or_titles(self):
        functions = inspect.getmembers(osc7501, inspect.isfunction)
        self.assertEqual([name for name, _ in functions], ["encode"])
        self.assertEqual(list(inspect.signature(encode).parameters), ["state", "app", "kind"])
