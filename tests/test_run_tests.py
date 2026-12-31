import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

from tools import run_tests

RUNNER = Path(__file__).resolve().parent.parent / "tools" / "run_tests.py"

PASSING = """
    import unittest

    class PassingTest(unittest.TestCase):
        def test_one(self):
            print("noise of a passing test")

        @unittest.skip("not here")
        def test_two(self):
            pass
"""

RENDEZVOUS = """
    import os
    import time
    import unittest
    from pathlib import Path

    class Rendezvous(unittest.TestCase):
        def test_how_many_run_at_once(self):
            mine = Path("running", str(os.getpid()))
            mine.touch()
            deadline = time.monotonic() + float(os.environ["WAIT_FOR_OTHERS"])
            seen = 1
            while seen < 3 and time.monotonic() < deadline:
                seen = max(seen, len(list(mine.parent.iterdir())))
                time.sleep(0.01)
            Path("seen", str(os.getpid())).write_text(str(seen))
            mine.unlink()

    class First(Rendezvous):
        pass

    class Second(Rendezvous):
        pass

    class Third(Rendezvous):
        pass

    del Rendezvous
"""


class RunnerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve()
        (self.project / "tests").mkdir()
        (self.project / "tests" / "__init__.py").touch()

    def module(self, name, source):
        (self.project / "tests" / f"{name}.py").write_text(textwrap.dedent(source))

    def run_tests(self, **env):
        return subprocess.run(
            [sys.executable, str(RUNNER)],
            cwd=self.project,
            env={**os.environ, **env},
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=30,
        )

    def test_passing_tests_are_counted_and_their_output_is_left_out(self):
        self.module("test_passing", PASSING)
        result = self.run_tests()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertRegex(result.stdout, r"Ran 2 tests .*\nOK \(skipped=1\)\n$")
        self.assertNotIn("noise", result.stdout)

    def test_a_failing_test_fails_the_command_and_shows_all_its_output(self):
        self.module("test_passing", PASSING)
        self.module(
            "test_failing",
            """
            import sys
            import unittest

            class FailingTest(unittest.TestCase):
                def test_wrong(self):
                    print("written to stdout")
                    print("written to stderr", file=sys.stderr)
                    self.assertEqual(1, 2, "the reason")
            """,
        )
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stdout)
        for expected in ("written to stdout", "written to stderr", "Traceback", "the reason"):
            self.assertIn(expected, result.stdout)
        self.assertRegex(result.stdout, r"Ran 3 tests")
        self.assertTrue(result.stdout.endswith("FAILED: tests.test_failing.FailingTest\n"))

    def test_a_process_that_ends_without_a_result_fails_the_command(self):
        self.module(
            "test_gone",
            """
            import os
            import unittest

            class GoneTest(unittest.TestCase):
                def test_gone(self):
                    os._exit(0)
            """,
        )
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("FAILED: tests.test_gone.GoneTest", result.stdout)

    def test_a_module_that_does_not_load_fails_the_command(self):
        self.module("test_passing", PASSING)
        self.module("test_broken", "import no_such_module\n")
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("No module named 'no_such_module'", result.stdout)

    def test_a_module_that_skips_itself_counts_as_one_skipped_test(self):
        self.module("test_passing", PASSING)
        self.module("test_absent", "import unittest\nraise unittest.SkipTest('absent')\n")
        result = self.run_tests()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertRegex(result.stdout, r"Ran 3 tests .*\nOK \(skipped=2\)\n$")

    def test_finding_no_tests_fails_the_command(self):
        result = self.run_tests()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("No tests found", result.stdout)

    def test_a_class_imported_by_another_module_runs_once(self):
        self.module("test_passing", PASSING)
        self.module("test_importing", "from tests.test_passing import PassingTest\n")
        result = self.run_tests()
        self.assertRegex(result.stdout, r"Ran 2 tests")
        self.assertEqual(len(re.findall(r"PassingTest", result.stdout)), 1, result.stdout)

    def most_at_once(self, jobs, wait_for_others):
        self.module("test_rendezvous", RENDEZVOUS)
        (self.project / "running").mkdir()
        (self.project / "seen").mkdir()
        result = self.run_tests(RAVDO_JOBS=jobs, WAIT_FOR_OTHERS=wait_for_others)
        self.assertEqual(result.returncode, 0, result.stdout)
        return max(int(path.read_text()) for path in (self.project / "seen").iterdir())

    def test_ravdo_jobs_of_three_runs_three_classes_at_once(self):
        self.assertEqual(self.most_at_once("3", wait_for_others="10"), 3)

    def test_ravdo_jobs_of_one_runs_one_class_at_a_time(self):
        self.assertEqual(self.most_at_once("1", wait_for_others="0.3"), 1)


class ProcessesAtOnceTest(unittest.TestCase):
    def test_ravdo_jobs_sets_the_number(self):
        self.assertEqual(run_tests.processes_at_once({"RAVDO_JOBS": "12"}, cpus=2), 12)

    def test_without_ravdo_jobs_the_cpus_set_it_up_to_a_limit(self):
        for cpus, expected in ((None, 1), (2, 2), (64, run_tests.MOST_BY_DEFAULT)):
            with self.subTest(cpus=cpus):
                self.assertEqual(run_tests.processes_at_once({}, cpus), expected)

    def test_a_ravdo_jobs_that_is_not_a_positive_number_is_ignored(self):
        for value in ("", "0", "-1", "many"):
            with self.subTest(value=value):
                self.assertEqual(run_tests.processes_at_once({"RAVDO_JOBS": value}, cpus=2), 2)
