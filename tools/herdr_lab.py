"""An isolated Herdr for experiments and live runs. It never touches a person's own session.

    with Lab() as lab:
        client = lab.attach()
        pane = lab.panes()[0]["pane_id"]
        lab.report(pane, "claude", "blocked")
        client.output()

`attach` takes Herdr's arguments, such as `"--session", "one"`. `report` imitates an agent. `output`
returns every byte the client's terminal has received.

It has its own HOME, XDG directories and server, and each client runs on a recorded pseudo-terminal.
"""

import fcntl
import json
import os
import pty
import select
import shutil
import struct
import subprocess
import tempfile
import termios
import threading
import time
from pathlib import Path


def take_terminal_like_a_login_shell():
    fcntl.ioctl(0, termios.TIOCSCTTY, 0)


class Client:
    def __init__(self, lab, args, rows=50, cols=160):
        self.master, slave = pty.openpty()
        self.tty = os.ttyname(slave)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
        self.process = subprocess.Popen(
            [lab.herdr, *args],
            stdin=slave,
            stdout=slave,
            stderr=slave,
            env=lab.env,
            cwd=lab.dir,
            start_new_session=True,
            preexec_fn=take_terminal_like_a_login_shell,
        )
        os.close(slave)
        self._data = bytearray()
        self._closing = False
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _read(self):
        while not self._closing:
            try:
                if select.select([self.master], [], [], 0.1)[0]:
                    self._data += os.read(self.master, 65536)
            except OSError:
                return

    def output(self):
        return bytes(self._data)

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self._closing = True
        self._reader.join()
        os.close(self.master)


class Lab:
    def __init__(self):
        self.herdr = shutil.which("herdr")
        if not self.herdr:
            raise RuntimeError("herdr is not on PATH")
        self.dir = Path(tempfile.mkdtemp(prefix="herdr-lab-"))
        self.env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith(("HERDR_", "SSH_", "XDG_"))
        }
        for key in ("CONFIG_HOME", "STATE_HOME", "DATA_HOME", "CACHE_HOME", "RUNTIME_DIR"):
            folder = self.dir / key[0:2].lower()
            folder.mkdir(mode=0o700)
            self.env[f"XDG_{key}"] = str(folder)
        self.env.update(HOME=str(self.dir), TERM="xterm-256color", SHELL="/bin/sh")
        config = self.dir / "co" / "herdr"
        config.mkdir()
        (config / "config.toml").write_text("onboarding = false\n")
        self.clients = []

    def __enter__(self):
        return self

    def __exit__(self, *_):
        for client in self.clients:
            if client.process.poll() is None:
                client.close()
        sessions = json.loads(self.cli("session", "list", "--json", check=False) or "{}")
        for session in sessions.get("sessions", []):
            if session.get("running") and not session.get("default"):
                self.cli("session", "stop", session["name"], check=False)
        self.cli("server", "stop", check=False)
        shutil.rmtree(self.dir, ignore_errors=True)

    def cli(self, *args, check=True):
        done = subprocess.run(
            [self.herdr, *args],
            env=self.env,
            cwd=self.dir,
            capture_output=True,
            text=True,
            timeout=20,
        )
        if check and done.returncode:
            raise RuntimeError(f"herdr {' '.join(args)}: {done.stdout}{done.stderr}")
        return done.stdout

    def panes(self, *session):
        return json.loads(self.cli(*session, "pane", "list"))["result"]["panes"]

    def attach(self, *args, timeout=15):
        """Attach a client. Wait until it has drawn and the default session has a pane."""
        client = Client(self, args)
        self.clients.append(client)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if len(client.output()) > 5000:
                return client
            time.sleep(0.05)
        raise RuntimeError("the client did not start")

    def report(self, pane, agent, state, *session):
        args = ("--source", "lab", "--agent", agent, "--state", state)
        self.cli(*session, "pane", "report-agent", pane, *args)
