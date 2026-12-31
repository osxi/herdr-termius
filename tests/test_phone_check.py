import json
import tempfile
import unittest
from pathlib import Path

from tools import phone_check

CLEAR = b"\x1b]7501;state=clear\x1b\\"
WORKING = b"\x1b]7501;state=working:app=claude\x1b\\"
DONE = b"\x1b]7501;state=done:app=claude\x1b\\"


class Phone:
    """Plays the terminal, the clock and a person who sees what `notifies` says."""

    def __init__(self, notifies):
        self.notifies = notifies
        self.events = []
        self.asked = []

    def write(self, data):
        self.events += [CLEAR, data[len(CLEAR) :]] if data.startswith(CLEAR) else [data]
        self.events = [event for event in self.events if event != b""]

    def sleep(self, seconds):
        self.events.append(seconds)

    def ask(self, question):
        self.asked.append(question)
        if not question.endswith(phone_check.YES_OR_NO):
            return "seen"
        started = len(self.events) - 1 - self.events[::-1].index(CLEAR)
        return "y" if self.notifies(self.events[started:]) else "n"


def length_of_done(events):
    """Return how long done lasted, None when it stayed, or raise ValueError without a done."""
    after = events[events.index(DONE) + 1 :]
    if WORKING not in after:
        return None
    return sum(event for event in after[: after.index(WORKING)] if not isinstance(event, bytes))


def notifies_from(shortest):
    def notifies(events):
        if DONE not in events:
            return False
        length = length_of_done(events)
        return length is None or length >= shortest

    return notifies


class PhoneCheckTest(unittest.TestCase):
    def run_check(self, notifies, part="short"):
        self.phone = Phone(notifies)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "answers.json")
            phone_check.run(part, self.phone.write, self.phone.sleep, self.phone.ask, path)
            return json.loads(path.read_text(encoding="utf-8"))

    def test_finds_the_shortest_done_that_notifies_and_confirms_it(self):
        for shortest, expected in ((0, 0), (0.1, 0.2), (0.3, 0.5)):
            with self.subTest(shortest=shortest):
                answers = self.run_check(notifies_from(shortest))
                self.assertEqual(answers["shortest_done"], expected)
                self.assertNotIn("second_record", answers)
                self.assertTrue(answers["finished"])

    def test_tries_a_second_record_when_no_short_done_notifies(self):
        def only_records(events):
            stays = DONE in events and length_of_done(events) is None
            return stays or phone_check.FINISHED_RECORD in events

        answers = self.run_check(only_records)
        self.assertIsNone(answers["shortest_done"])
        self.assertTrue(answers["second_record"])

    def test_stops_when_even_a_lasting_done_does_not_notify(self):
        answers = self.run_check(lambda events: phone_check.BLOCKED in events)
        self.assertFalse(answers["lasting_done"])
        self.assertTrue(answers["blocked"])
        self.assertNotIn("shortest_done", answers)

    def test_works_longer_before_each_done_when_that_makes_it_notify(self):
        def only_after_long_work(events):
            return (
                DONE in events and events[events.index(DONE) - 1] >= phone_check.LONG_WORK_SECONDS
            )

        answers = self.run_check(only_after_long_work)
        self.assertTrue(answers["lasting_done"])
        self.assertEqual(answers["work_seconds"], phone_check.LONG_WORK_SECONDS)
        self.assertEqual(answers["shortest_done"], 0)

    def test_says_how_long_to_stay_away_and_keeps_every_answer(self):
        answers = self.run_check(notifies_from(0))
        away = phone_check.LEAVE_SECONDS + phone_check.SETTLE_SECONDS
        self.assertIn(f"stay there for {away} seconds", self.phone.asked[0])
        self.assertEqual(answers["trials"][0], ["Done that stays", True])

    def test_a_short_done_that_works_only_once_does_not_count(self):
        seen = []

        def flaky(events):
            if DONE not in events or length_of_done(events) is None:
                return True
            seen.append(length_of_done(events))
            return seen.count(seen[-1]) == 1

        self.assertIsNone(self.run_check(flaky)["shortest_done"])

    def test_the_person_has_time_to_leave_termius_before_each_change(self):
        self.run_check(notifies_from(0))
        change = self.phone.events.index(DONE)
        self.assertEqual(self.phone.events[change - 1], phone_check.LEAVE_SECONDS)

    def test_shows_every_status_and_two_records(self):
        answers = self.run_check(lambda events: True, part="screens")
        shown = {"working", "blocked", "done", "idle", "two_records"}
        self.assertEqual(set(answers["screens"]), shown)
        self.assertIn("done_after_reconnect", answers)
        self.assertIn("termius_version", answers)

    def test_a_reconnect_reports_done_without_working_before_it(self):
        self.run_check(lambda events: True, part="screens")
        last_clear = [i for i, event in enumerate(self.phone.events) if event == CLEAR][-2]
        self.assertEqual(
            self.phone.events[last_clear + 1 :],
            [phone_check.LEAVE_SECONDS, DONE, phone_check.SETTLE_SECONDS, CLEAR],
        )

    def test_always_clears_the_status_at_the_end(self):
        def interrupt(_):
            raise KeyboardInterrupt

        self.phone = Phone(None)
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(KeyboardInterrupt):
            path = Path(folder, "answers.json")
            phone_check.run("short", self.phone.write, self.phone.sleep, interrupt, path)
        self.assertEqual(self.phone.events[-1], CLEAR)


if __name__ == "__main__":
    unittest.main()
