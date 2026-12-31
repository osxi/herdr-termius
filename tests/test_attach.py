"""Attaching through the shell function: first the status, then Herdr in the same process."""

import fcntl
import json
import os
import pty
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tty
import unittest
from pathlib import Path

from tests.test_main import LIVE, ROOT, report
from tools.herdr_lab import take_terminal_like_a_login_shell

WORKING = report("state=working:app=claude")
BLOCKED = report("state=blocked:kind=question:app=claude")
DONE = report("state=done:app=claude")
CLEAR = report("state=clear")
STATUS = re.compile(rb"\x1b\]7501;[^\x1b]*\x1b\\")
STARTUP_LINE = re.compile(r"^herdr_termius=.*$", re.MULTILINE)
LIVE_SHELL = os.environ.get("HERDR_TERMIUS_LIVE_SHELL", "bash")

RECORD_SIGNALS = """#!/bin/sh
[ -r /proc/self/status ] && grep SigIgn /proc/self/status >"{home}/signals"
env | grep -v '^_=' | sort >"{home}/env"
exec "{python}" "{home}/fake.py" "$@"
"""

FAKE_HERDR = """\
import json, os, sys
from pathlib import Path
home = Path({home!r})
args = sys.argv[1:]
if args[:2] == ["session", "list"]:
    print((home / "sessions").read_text())
elif args[:2] == ["plugin", "list"]:
    print((home / "plugins").read_text())
elif args[:2] == ["pane", "list"]:
    if (home / "panes-fail").exists():
        sys.exit(1)
    folder = Path(os.environ["HERDR_SOCKET_PATH"]).parent
    print((folder / "panes").read_text())
else:
    (home / "started").write_text(json.dumps(dict(
        args=args,
        cwd=os.getcwd(),
        env=(home / "env").read_text(),
        signals=(home / "signals").read_text() if (home / "signals").exists() else None,
        fds=sorted(os.listdir("/dev/fd")),
    )))
    os.write(1, b"<herdr>")
    sys.exit(7)
"""


def startup_line_in_the_readme():
    (line,) = STARTUP_LINE.findall((ROOT / "README.md").read_text(encoding="utf-8"))
    return line


class Terminal:
    def __init__(self, test):
        self.master, self.slave = pty.openpty()
        test.addCleanup(os.close, self.master)
        test.addCleanup(os.close, self.slave)
        tty.setraw(self.slave)
        os.set_blocking(self.master, False)

    def received(self):
        data = b""
        while True:
            try:
                data += os.read(self.master, 65536)
            except BlockingIOError:
                return data


class AttachTest(unittest.TestCase):
    SHELL = "bash"

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.bin = self.home / "bin"
        self.bin.mkdir()
        fake = self.bin / "herdr"
        names = {"python": sys.executable, "home": str(self.home)}
        fake.write_text(RECORD_SIGNALS.format(**names))
        (self.home / "fake.py").write_text(FAKE_HERDR.format(**names))
        fake.chmod(0o700)
        (self.bin / "python3").symlink_to(sys.executable)
        self.state = self.home / "state" / "herdr" / "plugins" / "herdr-termius"
        self.env = {
            "PATH": f"{self.bin}:/usr/bin:/bin",
            "HOME": str(self.home),
            "XDG_STATE_HOME": str(self.home / "state"),
        }
        self.terminal = Terminal(self)
        self.sessions = []
        self.session("default", "working")
        self.plugin(enabled=True)

    def session(self, name, status, running=True):
        folder = self.home / name
        folder.mkdir()
        (folder / "herdr.sock").touch()
        self.panes(name, status)
        socket_path = str(folder / "herdr.sock")
        self.sessions.append({"name": name, "running": running, "socket_path": socket_path})
        (self.home / "sessions").write_text(json.dumps({"sessions": self.sessions}))

    def panes(self, name, status):
        pane = {"agent": "claude", "agent_status": status, "pane_id": "w1:p1"}
        (self.home / name / "panes").write_text(json.dumps({"result": {"panes": [pane]}}))

    def plugin(self, enabled):
        plugin = {"plugin_id": "herdr-termius", "enabled": enabled, "plugin_root": str(ROOT)}
        (self.home / "plugins").write_text(json.dumps({"result": {"plugins": [plugin]}}))

    def shell(self, command, stdout=None, cwd=None):
        return subprocess.run(
            [shutil.which(self.SHELL), "-c", f'. "{ROOT}/shell/herdr.sh"; {command}'],
            stdin=self.terminal.slave,
            stdout=self.terminal.slave if stdout is None else stdout,
            stderr=subprocess.PIPE,
            env=self.env,
            cwd=cwd or self.home,
            timeout=20,
        )

    def started(self):
        return json.loads((self.home / "started").read_text())

    def test_the_status_arrives_before_herdr_draws_and_is_cleared_after(self):
        done = self.shell("herdr")
        self.assertEqual(self.terminal.received(), WORKING + b"<herdr>" + CLEAR)
        self.assertEqual((done.returncode, done.stderr), (7, b""))

    def test_the_line_in_the_shell_startup_works_when_a_person_types_herdr(self):
        for startup in (".bashrc", ".zshrc"):
            (self.home / startup).write_text(startup_line_in_the_readme() + "\n")
        self.keep_ubuntus_zsh_from_asking_about_insecure_completion_directories()
        os.write(self.terminal.master, b"herdr; herdr; exit\n")
        subprocess.run(
            [shutil.which(self.SHELL), "-i"],
            stdin=self.terminal.slave,
            stdout=self.terminal.slave,
            stderr=self.terminal.slave,
            env={**self.env, "TERM": "dumb"},
            cwd=self.home,
            timeout=20,
            start_new_session=True,
            preexec_fn=take_terminal_like_a_login_shell,
        )
        seen = re.findall(STATUS.pattern + rb"|<herdr>", self.terminal.received())
        self.assertEqual(seen, [WORKING, b"<herdr>", CLEAR] * 2)

    def keep_ubuntus_zsh_from_asking_about_insecure_completion_directories(self):
        (self.home / ".zshenv").write_text("skip_global_compinit=1\n")

    def test_the_line_in_the_shell_startup_is_quiet_once_the_plugin_is_removed(self):
        (self.home / "plugins").write_text(json.dumps({"result": {"plugins": []}}))
        done = subprocess.run(
            [shutil.which(self.SHELL), "-c", f"{startup_line_in_the_readme()}\nherdr"],
            stdin=self.terminal.slave,
            stdout=self.terminal.slave,
            stderr=subprocess.PIPE,
            env=self.env,
            cwd=self.home,
            timeout=20,
        )
        self.assertEqual((done.returncode, done.stderr), (7, b""))
        self.assertEqual(self.terminal.received(), b"<herdr>")

    def test_each_way_to_name_a_session_reports_that_session(self):
        self.session("one", "blocked")
        for command in (
            "herdr --session one",
            "herdr --session=one",
            "herdr session attach one",
            "HERDR_SESSION=one herdr",
        ):
            with self.subTest(command=command):
                self.shell(command)
                self.assertEqual(self.terminal.received(), BLOCKED + b"<herdr>" + CLEAR)

    def test_an_agent_that_finished_while_away_is_reported_as_done(self):
        self.shell("herdr")
        self.terminal.received()
        self.panes("default", "idle")
        self.shell("herdr")
        self.assertEqual(self.terminal.received(), DONE + b"<herdr>" + CLEAR)

    def test_an_attach_does_not_announce_a_finish_while_another_agent_works(self):
        def panes(first):
            listed = [
                {"agent": "claude", "agent_status": status, "pane_id": pane_id}
                for pane_id, status in (("w1:p1", first), ("w1:p2", "working"))
            ]
            (self.home / "default" / "panes").write_text(json.dumps({"result": {"panes": listed}}))

        for status in ("working", "idle"):
            panes(status)
            self.shell("herdr")
            self.assertEqual(self.terminal.received(), WORKING + b"<herdr>" + CLEAR)

    def test_herdr_starts_as_if_it_had_been_called_directly(self):
        elsewhere = self.home / "a project"
        elsewhere.mkdir()
        self.shell("command herdr --session 'two words'; :", cwd=elsewhere)
        direct = self.started()
        self.shell("herdr --session 'two words'; :", cwd=elsewhere)
        self.assertEqual(self.started(), direct)

    def test_other_commands_go_straight_to_herdr(self):
        for command in ("herdr status", "herdr --remote host", "herdr session stop one"):
            with self.subTest(command=command):
                self.assertEqual(self.shell(command).returncode, 7)
                self.assertEqual(self.terminal.received(), b"<herdr>")

    def test_nothing_is_sent_to_something_that_is_not_a_terminal(self):
        done = self.shell("herdr", stdout=subprocess.PIPE)
        self.assertEqual(done.stdout, b"<herdr>")

    def test_nothing_is_sent_from_inside_a_herdr_pane(self):
        self.env["HERDR_ENV"] = "1"
        self.shell("herdr")
        self.assertEqual(self.terminal.received(), b"<herdr>")

    def test_herdr_starts_whatever_goes_wrong(self):
        def no_python():
            (self.bin / "python3").unlink()
            (self.bin / "python3").write_text("#!/bin/sh\nexit 126\n")
            (self.bin / "python3").chmod(0o700)

        def state_is_a_file():
            shutil.rmtree(self.home / "state", ignore_errors=True)
            (self.home / "state").touch()

        for break_it in (
            lambda: self.plugin(enabled=False),
            lambda: (self.home / "panes-fail").touch(),
            lambda: (self.home / "sessions").write_text("nonsense"),
            state_is_a_file,
            no_python,
        ):
            with self.subTest(cause=break_it):
                break_it()
                self.assertEqual(self.shell("herdr").returncode, 7)
                self.assertNotIn(b"working", self.terminal.received())

    def test_nothing_is_reported_for_a_server_that_is_not_running(self):
        self.session("cold", "working", running=False)
        self.shell("herdr --session cold")
        self.assertEqual(self.terminal.received(), b"<herdr>" + CLEAR)

    @unittest.skipUnless(shutil.which("flock"), "needs the flock command")
    def test_a_status_hook_waits_until_herdr_has_taken_over(self):
        self.shell("herdr")
        (lock,) = self.state.glob("report-*.lock")
        held = self.home / "held"
        probe = f'flock -n "{lock}" true; echo $? >"{held}"'
        code = (
            "import subprocess, sys; from herdr_termius import attach; lock = attach.before([]); "
            "subprocess.run(sys.argv[1], shell=True); print(lock is not None, file=sys.stderr)"
        )
        done = subprocess.run(
            [sys.executable, "-c", code, probe],
            cwd=ROOT,
            env=self.env,
            stdin=self.terminal.slave,
            stdout=self.terminal.slave,
            stderr=subprocess.PIPE,
            timeout=20,
        )
        self.assertEqual((done.stderr, held.read_text()), (b"True\n", "1\n"))
        (self.bin / "herdr").write_text(
            (self.bin / "herdr").read_text().replace("exec ", f'[ "$1" ] || {{ {probe}; }}\nexec ')
        )
        self.shell("herdr")
        self.assertEqual(held.read_text(), "0\n")

    def test_a_lock_that_stays_taken_delays_herdr_by_two_seconds_at_most(self):
        self.shell("herdr")
        (lock,) = self.state.glob("report-*.lock")
        with lock.open() as file:
            fcntl.flock(file, fcntl.LOCK_EX)
            start = time.monotonic()
            self.shell("herdr --session default")
            self.assertLess(time.monotonic() - start, 5)
        self.assertIn(b"<herdr>", self.terminal.received())


@unittest.skipUnless(shutil.which("zsh"), "needs zsh")
class ZshAttachTest(AttachTest):
    SHELL = "zsh"


@unittest.skipUnless(LIVE, "set HERDR_TERMIUS_LIVE=1 to run against an isolated Herdr")
class LiveTest(unittest.TestCase):
    """What Termius would show last must match Herdr, also when a change races with the attach."""

    ATTACHES = 40

    def test_the_last_status_is_right_when_it_changes_during_an_attach(self):
        from tools.herdr_lab import Client, Lab

        with Lab() as lab:
            first = lab.attach()
            lab.cli("plugin", "link", str(ROOT))
            pane = lab.panes()[0]["pane_id"]
            lab.report(pane, "claude", "working")
            first.close()
            herdr, lab.herdr = lab.herdr, shutil.which(LIVE_SHELL)
            wrong = []
            for number in range(self.ATTACHES):
                before, after = ("working", "blocked") if number % 2 else ("blocked", "working")
                subprocess.run([herdr, *self.agent(pane, before)], env=lab.env, check=True)
                time.sleep(0.2)
                client = Client(lab, ["-c", f'. "{ROOT}/shell/herdr.sh"; herdr'])
                lab.clients.append(client)
                time.sleep(0.3 * number / self.ATTACHES)
                subprocess.run([herdr, *self.agent(pane, after)], env=lab.env, check=True)
                last = self.last_status(client, after.encode())
                if after.encode() not in last:
                    wrong.append((number, after, last))
                client.close()
            lab.herdr = herdr
            self.assertEqual(wrong, [])

    @staticmethod
    def last_status(client, expected):
        """Return the last status once it is the expected one and stays so, or after 2 s."""
        deadline = time.monotonic() + 2
        while True:
            last = (STATUS.findall(client.output()) or [b"nothing"])[-1]
            if expected in last or time.monotonic() > deadline:
                time.sleep(0.2)
                return (STATUS.findall(client.output()) or [b"nothing"])[-1]
            time.sleep(0.02)

    @staticmethod
    def agent(pane, state):
        source = ("--source", "lab", "--agent", "claude", "--state", state)
        return ("pane", "report-agent", pane, *source)


if __name__ == "__main__":
    unittest.main()
