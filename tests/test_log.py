import subprocess
import sys
import unittest

from tests.test_main import ROOT


class LogTest(unittest.TestCase):
    def printed(self, code):
        done = subprocess.run(
            [sys.executable, "-c", f"from herdr_termius import log; {code}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(done.stdout, "")
        return done.stderr

    def test_the_first_message_is_formatted_like_the_later_ones(self):
        line = "log.Log('some.name').{}('{} of %d', 3); "
        code = line.format("warning", "one") + line.format("error", "two")
        self.assertEqual(
            self.printed("log.use_format('%(levelname)s %(name)s: %(message)s'); " + code),
            "WARNING some.name: one of 3\nERROR some.name: two of 3\n",
        )

    def test_without_a_format_only_the_message_is_printed(self):
        self.assertEqual(self.printed("log.Log('some.name').error('trouble')"), "trouble\n")


if __name__ == "__main__":
    unittest.main()
