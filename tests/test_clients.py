"""Finding the client terminals, from synthetic process lists in the Linux and macOS formats."""

import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from herdr_termius import clients

UID = 1000
HOME = "/srv/demo/config/herdr"
SOCKET = f"{HOME}/herdr.sock"
ONE = f"{HOME}/sessions/one"
LOGGER = "herdr_termius.clients"


class LinuxTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.proc = Path(temp.name)
        for patch in (
            mock.patch.object(clients, "PROC", str(self.proc)),
            mock.patch.object(clients.sys, "platform", "linux"),
            mock.patch.object(clients.os, "getuid", return_value=UID),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def process(self, pid, *args, tty="/dev/pts/1", log=HOME, uid=UID, env=()):
        folder = self.proc / str(pid)
        (folder / "fd").mkdir(parents=True)
        argv = args or ("herdr",)
        (folder / "cmdline").write_bytes(b"".join(a.encode() + b"\0" for a in argv))
        (folder / "status").write_text(f"Name:\therdr\nUid:\t{uid}\t{uid}\t{uid}\t{uid}\n")
        (folder / "environ").write_bytes(b"".join(e.encode() + b"\0" for e in env))
        for number in (0, 1, 2):
            (folder / "fd" / str(number)).symlink_to(tty)
        if log:
            (folder / "fd" / "3").symlink_to(f"{log}/herdr-client.log")
        return folder

    def assert_skipped_and_logged(self, socket_path=SOCKET):
        with self.assertLogs(LOGGER) as logs:
            self.assertEqual(clients.find_clients(socket_path), [])
        self.assertNotIn("/srv/demo", "\n".join(logs.output))
        self.assertNotIn("/dev/", "\n".join(logs.output))

    def test_two_clients_on_one_session_and_one_on_another(self):
        self.process(11, "/usr/local/bin/herdr", tty="/dev/pts/1")
        self.process(12, "herdr", "session", "attach", "default", tty="/dev/pts/2")
        self.process(13, "herdr", "--session", "one", tty="/dev/pts/3", log=ONE)
        self.assertEqual(clients.find_clients(SOCKET), ["/dev/pts/1", "/dev/pts/2"])
        self.assertEqual(clients.find_clients(f"{ONE}/herdr.sock"), ["/dev/pts/3"])

    def test_the_same_terminal_is_returned_once(self):
        self.process(11)
        self.process(12, "herdr", "--session=default")
        self.assertEqual(clients.find_clients(SOCKET), ["/dev/pts/1"])

    def test_servers_short_commands_and_other_programs_are_not_clients(self):
        self.process(11, "herdr", "server")
        self.process(12, "herdr", "pane", "list")
        self.process(13, "herdr", "--session", "one", "server")
        self.process(14, "herdr", "server", "stop")
        self.process(15, "tail", "-f", "herdr-client.log")
        self.process(16, "herdr", "--version")
        self.assertEqual(clients.find_clients(SOCKET), [])

    def test_other_users_processes_are_never_returned(self):
        self.process(11, uid=UID + 1)
        self.process(12, uid=0)
        self.assertEqual(clients.find_clients(SOCKET), [])

    def test_a_remote_client_is_never_returned(self):
        self.process(11, "herdr", "--remote", "host")
        self.process(12, "herdr", "--remote=host")
        self.assertEqual(clients.find_clients(SOCKET), [])
        self.process(13, env=["HERDR_CLIENT_SOCKET_PATH=/srv/demo/forwarded.sock"])
        self.assert_skipped_and_logged()

    def test_a_client_without_a_log_is_skipped_and_logged(self):
        self.process(11, log=None)
        self.assert_skipped_and_logged()

    def test_a_client_with_logs_of_two_sessions_is_skipped_and_logged(self):
        folder = self.process(11)
        (folder / "fd" / "4").symlink_to(f"{ONE}/herdr-client.log")
        self.assert_skipped_and_logged()

    def test_a_client_with_another_socket_path_is_skipped_and_logged(self):
        self.process(11, env=["HERDR_SOCKET_PATH=/srv/demo/custom.sock"])
        self.assert_skipped_and_logged()

    def test_a_client_with_its_sessions_own_socket_path_is_returned(self):
        self.process(11, env=["TERM=xterm", f"HERDR_SOCKET_PATH={SOCKET}"])
        self.assertEqual(clients.find_clients(SOCKET), ["/dev/pts/1"])

    def test_a_client_with_an_unreadable_environment_is_skipped_and_logged(self):
        (self.process(11) / "environ").unlink()
        self.assert_skipped_and_logged()

    def test_a_client_without_a_terminal_is_skipped(self):
        self.process(11, tty="/dev/null")
        self.assert_skipped_and_logged()

    def test_a_custom_socket_path_of_the_hook_matches_nothing(self):
        self.process(11)
        self.assert_skipped_and_logged(f"{HOME}/custom.sock")

    def test_a_deleted_or_rotated_log_still_names_the_session(self):
        folder = self.process(11, log=None)
        (folder / "fd" / "3").symlink_to(f"{HOME}/herdr-client.log.1 (deleted)")
        self.assertEqual(clients.find_clients(SOCKET), ["/dev/pts/1"])

    def test_a_symlinked_config_directory_matches(self):
        real = self.proc / "real"
        real.mkdir()
        (self.proc / "link").symlink_to(real)
        self.process(11, log=os.path.realpath(real))
        self.assertEqual(clients.find_clients(f"{self.proc}/link/herdr.sock"), ["/dev/pts/1"])

    def test_each_client_process_is_told_apart_even_on_one_tty(self):
        self.process(11)
        first = clients.find_client_processes(SOCKET)
        self.assertEqual(first, [clients.Terminal(11, "/dev/pts/1")])
        shutil.rmtree(self.proc / "11")
        self.process(12)
        second = clients.find_client_processes(SOCKET)
        self.assertEqual(second, [clients.Terminal(12, "/dev/pts/1")])

    def test_a_process_that_has_gone_is_ignored(self):
        (self.proc / "99").mkdir()
        self.process(11)
        self.assertEqual(clients.find_clients(SOCKET), ["/dev/pts/1"])


PS = """\
    1     0 /sbin/launchd
  501  1000 herdr
  502  1000 /opt/homebrew/bin/herdr server
  503  1000 herdr --session one
  504  1000 herdr session attach default
  505  1001 herdr
  506  1000 herdr pane list
  507  1000 herdr --remote host
"""


def lsof(pid, tty, log):
    lines = [f"p{pid}", "fcwd", "n/srv/demo", "f0", f"n{tty}", "f1", f"n{tty}"]
    if log:
        lines += ["f3", f"n{log}/herdr-client.log"]
    return "".join(line + "\n" for line in lines)


class MacTest(unittest.TestCase):
    def setUp(self):
        self.ps = PS
        self.files = {
            501: lsof(501, "/dev/ttys001", HOME),
            503: lsof(503, "/dev/ttys003", ONE),
            504: lsof(504, "/dev/ttys004", HOME),
        }
        self.commands = []
        for patch in (
            mock.patch.object(clients.sys, "platform", "darwin"),
            mock.patch.object(clients.os, "getuid", return_value=UID),
            mock.patch.object(clients.subprocess, "run", self.run_command),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def run_command(self, command, **_):
        self.commands.append(command)
        if Path(command[0]).name == "ps":
            return subprocess.CompletedProcess(command, 0, self.ps, "")
        pids = [int(pid) for pid in command[command.index("-p") + 1].split(",")]
        out = "".join(self.files.get(pid, "") for pid in pids)
        return subprocess.CompletedProcess(command, 0 if out else 1, out, "")

    def test_clients_of_each_session(self):
        self.assertEqual(clients.find_clients(SOCKET), ["/dev/ttys001", "/dev/ttys004"])
        self.assertEqual(clients.find_clients(f"{ONE}/herdr.sock"), ["/dev/ttys003"])

    def test_lsof_is_asked_only_about_this_users_clients(self):
        clients.find_clients(SOCKET)
        self.assertEqual(self.commands[-1][1:], ["-nP", "-a", "-p", "501,503,504", "-F", "pfn"])

    def test_a_client_that_lsof_cannot_describe_is_skipped_and_logged(self):
        del self.files[501]
        with self.assertLogs(LOGGER):
            self.assertEqual(clients.find_clients(SOCKET), ["/dev/ttys004"])

    def lsof_runs(self):
        return sum(Path(command[0]).name == "lsof" for command in self.commands)

    def test_lsof_runs_only_when_the_client_processes_change(self):
        cache = clients.Cache()
        expected = [clients.Terminal(501, "/dev/ttys001"), clients.Terminal(504, "/dev/ttys004")]
        for _ in range(3):
            self.assertEqual(clients.find_client_processes(SOCKET, cache), expected)
        self.assertEqual(self.lsof_runs(), 1)
        self.ps = PS.replace("  501  1000 herdr\n", "  601  1000 herdr\n")
        self.files[601] = lsof(601, "/dev/ttys001", HOME)
        found = clients.find_client_processes(SOCKET, cache)
        self.assertIn(clients.Terminal(601, "/dev/ttys001"), found)
        self.assertEqual(self.lsof_runs(), 2)

    def test_lsof_is_asked_again_about_a_client_that_has_no_log_yet(self):
        cache = clients.Cache()
        self.files[501] = lsof(501, "/dev/ttys001", None)
        with self.assertLogs(LOGGER):
            clients.find_client_processes(SOCKET, cache)
        self.files[501] = lsof(501, "/dev/ttys001", HOME)
        self.assertEqual(len(clients.find_client_processes(SOCKET, cache)), 2)
        clients.find_client_processes(SOCKET, cache)
        self.assertEqual(self.lsof_runs(), 2)

    def test_a_client_that_never_opens_a_log_stops_costing_lsof(self):
        cache = clients.Cache()
        self.files[501] = lsof(501, "/dev/ttys001", None)
        with self.assertLogs(LOGGER):
            for _ in range(30):
                clients.find_client_processes(SOCKET, cache)
        self.assertEqual(self.lsof_runs(), 10)

    def test_a_failed_lsof_is_not_remembered(self):
        cache = clients.Cache()
        files, self.files = self.files, {}
        with self.assertLogs(LOGGER):
            for _ in range(12):
                clients.find_client_processes(SOCKET, cache)
        self.files = files
        self.assertEqual(len(clients.find_client_processes(SOCKET, cache)), 2)

    def test_no_lsof_without_clients(self):
        self.ps = "  502  1000 herdr server\n"
        self.assertEqual(clients.find_clients(SOCKET), [])
        self.assertEqual(len(self.commands), 1)

    def test_a_failing_command_is_logged(self):
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("ps", 5)):
            run = mock.patch.object(clients.subprocess, "run", side_effect=error)
            with run, self.assertLogs(LOGGER):
                self.assertEqual(clients.find_clients(SOCKET), [])


@unittest.skipUnless(
    os.environ.get("HERDR_TERMIUS_LIVE") and shutil.which("herdr"),
    "set HERDR_TERMIUS_LIVE=1 to run against an isolated Herdr",
)
class LiveTest(unittest.TestCase):
    def test_each_session_lists_exactly_its_clients(self):
        from tools.herdr_lab import Lab

        with Lab() as lab:
            default = [lab.attach(), lab.attach("session", "attach", "default")]
            named = lab.attach("--session", "one")
            lab.env["HERDR_SESSION"] = "two"
            from_env = lab.attach()
            del lab.env["HERDR_SESSION"]
            time.sleep(1)
            root = lab.dir / "co" / "herdr"
            for folder, expected in (
                (root, default),
                (root / "sessions" / "one", [named]),
                (root / "sessions" / "two", [from_env]),
            ):
                found = clients.find_clients(str(folder / "herdr.sock"))
                self.assertEqual(found, sorted(client.tty for client in expected))


if __name__ == "__main__":
    unittest.main()
