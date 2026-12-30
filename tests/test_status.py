import itertools
import unittest

from herdr_termius.status import CLEAR, Pane, Summary, mark_finished, summarize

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


class MarkFinishedTest(unittest.TestCase):
    def follow(self, *steps, worked=()):
        """Run one pane through Herdr's statuses; return what each is reported as."""
        reported = []
        for status in steps:
            (pane,), worked = mark_finished([Pane("claude", status, "p1")], worked)
            reported.append(pane.status)
        return reported

    def test_working_then_idle_is_done_until_it_works_again(self):
        self.assertEqual(
            self.follow("working", "idle", "idle", "working", "idle"),
            ["working", "done", "done", "working", "done"],
        )

    def test_an_agent_that_never_worked_is_idle(self):
        self.assertEqual(self.follow("idle", "idle"), ["idle", "idle"])

    def test_a_refused_request_is_idle_and_an_approved_one_ends_in_done(self):
        self.assertEqual(self.follow("working", "blocked", "idle")[-1], "idle")
        self.assertEqual(self.follow("working", "blocked", "working", "idle")[-1], "done")

    def test_done_from_herdr_becomes_idle_once_seen(self):
        self.assertEqual(self.follow("working", "done", "idle"), ["working", "done", "idle"])

    def test_an_unknown_status_in_between_changes_nothing(self):
        self.assertEqual(self.follow("working", "unknown", "idle")[-1], "done")

    def test_a_start_that_was_only_seen_as_an_event_counts(self):
        panes, worked = mark_finished([Pane("claude", "idle", "p1")], (), started="p1")
        self.assertEqual((panes[0].status, worked), ("done", {"p1"}))

    def test_panes_are_followed_one_by_one_and_forgotten_when_gone(self):
        panes = [Pane("claude", "idle", "p1"), Pane("codex", "idle", "p2"), Pane(None, "x", "p3")]
        marked, worked = mark_finished(panes, {"p1", "p3", "p4"}, started="p5")
        self.assertEqual([pane.status for pane in marked], ["done", "idle", "x"])
        self.assertEqual(worked, {"p1"})

    def test_a_pane_without_an_id_is_left_alone(self):
        panes = [Pane("claude", "idle")]
        self.assertEqual(mark_finished(panes, {None}), (panes, set()))
