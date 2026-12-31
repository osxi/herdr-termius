import os
import pty
import tempfile
import time
import tty
import unittest
from pathlib import Path
from unittest import mock

from herdr_termius import writer
from herdr_termius.writer import send

REPORT = b"\x1b]7501;state=working:app=claude\x1b\\"
LOGGER = "herdr_termius.writer"
DEFAULT_LIMIT = 0.1
ROOM_FOR_A_LOADED_MACHINE = 0.05
SLOWEST = DEFAULT_LIMIT + ROOM_FOR_A_LOADED_MACHINE


class PtyTest(unittest.TestCase):
    def setUp(self):
        self.master, self.slave = pty.openpty()
        self.addCleanup(self.close_master)
        self.addCleanup(os.close, self.slave)
        tty.setraw(self.slave)
        os.set_blocking(self.master, False)
        self.path = os.ttyname(self.slave)

    def close_master(self):
        if self.master is not None:
            os.close(self.master)
            self.master = None

    def received(self):
        data = b""
        deadline = time.monotonic() + 1
        while time.monotonic() < deadline:
            try:
                data += os.read(self.master, 65536)
            except BlockingIOError:
                if data:
                    break
                time.sleep(0.001)
        return data

    def fill(self):
        """Write to the terminal until it takes not even one more byte."""
        os.set_blocking(self.slave, False)
        quiet = 0
        while quiet < 3:
            wrote = False
            for size in (4096, 1):
                try:
                    while True:
                        os.write(self.slave, b"x" * size)
                        wrote = True
                except BlockingIOError:
                    pass
            quiet = 0 if wrote else quiet + 1
            self.let_the_kernel_free_space()

    @staticmethod
    def let_the_kernel_free_space():
        """It moves bytes to the reading end on its own."""
        time.sleep(0.01)

    def timed_send(self):
        start = time.monotonic()
        result = send(self.path, REPORT)
        return result, time.monotonic() - start

    def writes(self, *first):
        """Watch os.write; `first` replaces calls: an error, or a byte count to cut at."""
        real, plan, calls = os.write, list(first), []

        def write(fd, data):
            calls.append(bytes(data))
            step = plan.pop(0) if plan else None
            if isinstance(step, BaseException):
                raise step
            return real(fd, data[:step])

        patcher = mock.patch.object(writer.os, "write", write)
        patcher.start()
        self.addCleanup(patcher.stop)
        return calls


class SendTest(PtyTest):
    def test_the_report_arrives_in_exactly_one_write(self):
        calls = self.writes()
        self.assertTrue(send(self.path, REPORT))
        self.assertEqual(calls, [REPORT])
        self.assertEqual(self.received(), REPORT)

    def test_opens_without_blocking_or_taking_control(self):
        with mock.patch.object(writer.os, "open", wraps=os.open) as opened:
            self.assertTrue(send(self.path, REPORT))
        flags = opened.call_args.args[1]
        for flag in (os.O_WRONLY, os.O_NOCTTY, os.O_NONBLOCK, os.O_NOFOLLOW):
            self.assertEqual(flags & flag, flag)

    def test_the_descriptor_is_closed_after_success_and_failure(self):
        for first in ([], [OSError(5, "gone")]):
            with self.subTest(first=first), mock.patch.object(os, "close", wraps=os.close) as close:
                self.writes(*first)
                if first:
                    with self.assertLogs(LOGGER):
                        send(self.path, REPORT)
                else:
                    send(self.path, REPORT)
                close.assert_called_once()

    def test_a_refused_write_is_tried_again(self):
        calls = self.writes(BlockingIOError(), BlockingIOError())
        self.assertTrue(send(self.path, REPORT))
        self.assertEqual(calls, [REPORT] * 3)
        self.assertEqual(self.received(), REPORT)

    def test_a_short_write_is_followed_by_only_the_missing_rest(self):
        calls = self.writes(5, BlockingIOError(), 3)
        self.assertTrue(send(self.path, REPORT))
        self.assertEqual(calls, [REPORT, REPORT[5:], REPORT[5:], REPORT[8:]])
        self.assertEqual(self.received(), REPORT)

    def test_a_cut_report_that_cannot_be_finished_fails_in_time(self):
        calls = self.writes(5, *[BlockingIOError()] * 1000)
        with self.assertLogs(LOGGER, "WARNING") as logs:
            result, elapsed = self.timed_send()
        self.assertFalse(result)
        self.assertLess(elapsed, SLOWEST)
        self.assertEqual(set(calls[1:]), {REPORT[5:]})
        self.assertIn(f"5 of {len(REPORT)} bytes", logs.output[0])

    def test_a_full_terminal_fails_in_time_and_is_logged(self):
        self.fill()
        with self.assertLogs(LOGGER, "WARNING"):
            result, elapsed = self.timed_send()
        self.assertFalse(result)
        self.assertLess(elapsed, SLOWEST)

    def test_a_shorter_timeout_is_honored(self):
        self.fill()
        start = time.monotonic()
        with self.assertLogs(LOGGER, "WARNING"):
            self.assertFalse(send(self.path, REPORT, timeout=0))
        self.assertLess(time.monotonic() - start, 0.05)

    def test_a_terminal_that_vanished_before_the_open(self):
        self.close_master()
        with self.assertLogs(LOGGER, "WARNING"):
            result, elapsed = self.timed_send()
        self.assertFalse(result)
        self.assertLess(elapsed, SLOWEST)

    def test_a_terminal_that_vanishes_before_the_write(self):
        real = os.write

        def hang_up_first(fd, data):
            self.close_master()
            return real(fd, data)

        patched = mock.patch.object(writer.os, "write", hang_up_first)
        with patched, self.assertLogs(LOGGER, "WARNING"):
            result, elapsed = self.timed_send()
        self.assertFalse(result)
        self.assertLess(elapsed, SLOWEST)


class RefusedPathTest(PtyTest):
    def setUp(self):
        super().setUp()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def assert_refused(self, path):
        calls = self.writes()
        with self.assertLogs(LOGGER, "WARNING"):
            self.assertFalse(send(path, REPORT))
        self.assertEqual(calls, [])

    def test_a_regular_file_is_left_alone(self):
        path = self.directory / "file"
        path.write_bytes(b"keep")
        self.assert_refused(str(path))
        self.assertEqual(path.read_bytes(), b"keep")

    def test_a_link_to_a_terminal(self):
        path = self.directory / "link"
        path.symlink_to(self.path)
        self.assert_refused(str(path))

    def test_missing_paths_directories_and_bad_names(self):
        for path in (str(self.directory / "missing"), str(self.directory), "", "a\0b"):
            with self.subTest(path=path):
                self.assert_refused(path)

    def test_a_named_pipe_with_or_without_a_reader(self):
        path = str(self.directory / "pipe")
        os.mkfifo(path)
        self.assert_refused(path)
        reader = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, reader)
        self.assert_refused(path)

    def test_a_device_that_is_not_a_terminal(self):
        with mock.patch.object(writer.os, "getuid", return_value=Path(os.devnull).stat().st_uid):
            self.assert_refused(os.devnull)

    def test_another_users_terminal(self):
        with mock.patch.object(writer.os, "getuid", return_value=os.getuid() + 1):
            self.assert_refused(self.path)


if __name__ == "__main__":
    unittest.main()
