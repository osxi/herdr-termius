"""Encodes OSC 7501 (Program Status Protocol, revision 0.4) reports. Pure encoding.

Specification: https://www.superlogical.com/rex/docs/build/program-status. Only the root record is
used. Free text (`msg`, `title`) is left out on purpose: prompts and paths must not leave the host.
"""

import re
from typing import Optional

STATES = ("blocked", "working", "done", "idle", "clear")
KINDS = ("permission", "question", "auth")
APP = re.compile(r"[A-Za-z0-9_.+-]{1,32}")


def encode(state: str, app: Optional[str] = None, kind: Optional[str] = None) -> bytes:
    """Return the bytes of one report. Raise ValueError for anything the specification forbids."""
    if state not in STATES:
        raise ValueError(f"unknown state: {state!r}")
    pairs = [f"state={state}"]
    if kind is not None:
        if state != "blocked" or kind not in KINDS:
            raise ValueError(f"kind {kind!r} does not go with state {state!r}")
        pairs.append(f"kind={kind}")
    if app is not None:
        if state == "clear" or not isinstance(app, str) or not APP.fullmatch(app):
            raise ValueError(f"app not allowed with state {state!r}: {app!r}")
        pairs.append(f"app={app}")
    return b"\x1b]7501;" + ":".join(pairs).encode("ascii") + b"\x1b\\"
