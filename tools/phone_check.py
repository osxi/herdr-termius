"""Guides a person through the checks that only a real phone can answer (HT-5, HT-19).

    python3 tools/phone_check.py short      which short done makes Termius notify
    python3 tools/phone_check.py screens    what the Connections screen shows

Run it in Termius, in a plain SSH shell outside Herdr. The answers go to `reports/`, which git
ignores.
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from herdr_termius.osc7501 import encode  # noqa: E402

LEAVE_SECONDS = 6
SETTLE_SECONDS = 3
YES_OR_NO = "(y/n) "

CLEAR = encode("clear")
WORKING = encode("working", "claude")
DONE = encode("done", "claude")
FINISHED_RECORD = b"\x1b]7501;state=done:id=finished:app=claude\x1b\\"
BLOCKED_RECORD = b"\x1b]7501;state=blocked:kind=question:id=b:app=codex\x1b\\"

SCREENS = {
    "working": WORKING,
    "blocked": encode("blocked", "claude", "question"),
    "done": DONE,
    "idle": encode("idle", "claude"),
    "two_records": WORKING + BLOCKED_RECORD,
}


class Check:
    def __init__(self, write, sleep, ask, path):
        self.write, self.sleep, self.ask, self.path = write, sleep, ask, path
        self.answers = {"finished": False}

    def save(self, **answers):
        self.answers.update(answers)
        self.path.write_text(json.dumps(self.answers, indent=2) + "\n", encoding="utf-8")

    def notifies(self, name, *steps, before=WORKING):
        """Play the steps while the person is away. A number is a pause, bytes are a report."""
        self.ask(f"\n{name}\nPress Enter, then go to the Home Screen at once. ")
        for step in (CLEAR + before, LEAVE_SECONDS, *steps, SETTLE_SECONDS):
            if isinstance(step, bytes):
                self.write(step)
            else:
                self.sleep(step)
        while True:
            answer = self.ask(f"Did a notification appear? {YES_OR_NO}").strip().lower()
            if answer in ("y", "n"):
                return answer == "y"

    def short_done_notifies(self, seconds):
        name = f"Done for {seconds} seconds"
        return self.notifies(name, DONE, seconds, WORKING) and self.notifies(
            f"{name}, once more", DONE, seconds, WORKING
        )

    def shortest_done(self):
        if self.short_done_notifies(0.5):
            for seconds in (0, 0.2):
                if self.short_done_notifies(seconds):
                    return seconds
            return 0.5
        return None

    def short(self):
        lasting = self.notifies("Done that stays", DONE)
        self.save(lasting_done=lasting)
        if not lasting:
            return
        shortest = self.shortest_done()
        self.save(shortest_done=shortest)
        if shortest is None:
            self.save(second_record=self.notifies("A second record", FINISHED_RECORD))

    def screens(self):
        seen = {}
        for name, report in SCREENS.items():
            self.write(CLEAR + report)
            question = f"\n{name}: open the Connections screen, come back. What did it show? "
            seen[name] = self.ask(question).strip()
            self.save(screens=seen)
        repeated = self.notifies("Done, as after a reconnect", DONE, before=b"")
        self.save(done_after_reconnect=repeated)
        self.save(termius_version=self.ask("\nTermius version (Settings, About)? ").strip())


def run(part, write, sleep, ask, path):
    check = Check(write, sleep, ask, path)
    try:
        {"short": check.short, "screens": check.screens}[part]()
        check.save(finished=True)
    finally:
        write(CLEAR)


def write_to_terminal(data):
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def main():
    part = sys.argv[1] if len(sys.argv) == 2 else ""
    if part not in ("short", "screens"):
        sys.exit(__doc__)
    if os.environ.get("HERDR_ENV") or os.environ.get("TMUX"):
        sys.exit("Run this outside Herdr and tmux: they do not pass the status on to Termius.")
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit("Run this in a terminal.")
    folder = ROOT / "reports" / "phone-check"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{part}-{datetime.now():%Y%m%d-%H%M%S}.json"
    print("Detach Herdr in other Termius connections first: their notifications look the same.")
    try:
        run(part, write_to_terminal, time.sleep, input, path)
    except (KeyboardInterrupt, EOFError):
        sys.exit(f"\nStopped. The answers so far are in {path}")
    print(f"\nDone, thank you. The answers are in {path}")


if __name__ == "__main__":
    main()
