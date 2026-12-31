"""Starts Herdr after sending the current status to this terminal. Used by `shell/herdr.sh`."""

import os
import shutil
import signal
import sys


def start_herdr(args):
    herdr = shutil.which("herdr")
    if not herdr:
        print("herdr: command not found", file=sys.stderr)
        sys.exit(127)
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
    os.execv(herdr, ["herdr", *args])


def run(step, args):
    os.environ.pop("PYTHONCOERCECLOCALE", None)
    held = None
    try:
        from herdr_termius import attach

        held = attach.before(args) if step == "before" else attach.after(args)
    except Exception as error:
        print(f"herdr-termius: {type(error).__name__}, no status sent", file=sys.stderr)
    if step == "before":
        start_herdr(args)
    return held


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
