import itertools
import unittest

from herdr_termius.status import CLEAR, Pane, Summary, summarize

ORDER = ["blocked", "working", "done", "idle"]


class SummarizeTest(unittest.TestCase):
    def test_every_pair_follows_the_documented_order(self):
        for first, second in itertools.product(ORDER, repeat=2):
            with self.subTest(first=first, second=second):
                winner = min(first, second, key=ORDER.index)
                panes = [Pane("claude", first), Pane("claude", second)]
                self.assertEqual(summarize(panes), Summary(winner, "claude"))

    def test_no_agent_panes_means_clear(self):
        self.assertEqual(summarize([]), CLEAR)
        self.assertEqual(summarize([Pane(None, "blocked"), Pane("", "working")]), CLEAR)

    def test_unknown_and_unrecognized_statuses_are_left_out(self):
        for status in ["unknown", "error", "", None, 7, ["idle"], "clear"]:
            with self.subTest(status=status):
                self.assertEqual(summarize([Pane("claude", status)]), CLEAR)
                panes = [Pane("codex", status), Pane("claude", "idle")]
                self.assertEqual(summarize(panes), Summary("idle", "claude"))

    def test_agent_is_the_one_with_the_winning_status(self):
        panes = [Pane("claude", "idle"), Pane("codex", "blocked"), Pane("claude", "working")]
        self.assertEqual(summarize(panes), Summary("blocked", "codex"))

    def test_agent_is_left_out_when_several_share_the_winning_status(self):
        panes = [Pane("claude", "blocked"), Pane("codex", "blocked")]
        self.assertEqual(summarize(panes), Summary("blocked", None))

    def test_accepts_any_iterable(self):
        self.assertEqual(summarize(iter([Pane("pi", "done")])), Summary("done", "pi"))
