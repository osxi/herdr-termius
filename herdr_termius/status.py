"""Sums up the statuses of all agent panes into one. Pure logic."""

from collections.abc import Iterable
from typing import NamedTuple, Optional

# Most urgent first.
ORDER = ("blocked", "working", "done", "idle")


class Pane(NamedTuple):
    agent: Optional[str]
    status: Optional[str]


class Summary(NamedTuple):
    """One status for a whole session. `agent` is None when no single agent stands for it."""

    state: str
    agent: Optional[str]


# Nothing to show: no pane has an agent with a known status.
CLEAR = Summary("clear", None)


def summarize(panes: Iterable[Pane]) -> Summary:
    """Return the most urgent status. Unknown statuses and panes without an agent do not count."""
    known = [pane for pane in panes if pane.agent and pane.status in ORDER]
    for state in ORDER:
        agents = {pane.agent for pane in known if pane.status == state}
        if agents:
            return Summary(state, agents.pop() if len(agents) == 1 else None)
    return CLEAR
