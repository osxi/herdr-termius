"""Sums up the statuses of all agent panes into one. Pure logic."""

from collections.abc import Iterable
from typing import NamedTuple, Optional

MOST_URGENT_FIRST = ("blocked", "working", "done", "idle")


class Pane(NamedTuple):
    agent: Optional[str]
    status: Optional[str]
    pane_id: Optional[str] = None


class Summary(NamedTuple):
    """One status for a whole session. `agent` is None when no single agent stands for it."""

    state: str
    agent: Optional[str]


CLEAR = Summary("clear", None)


def mark_finished(
    panes: Iterable[Pane], worked: Iterable[str], started: Optional[str] = None
) -> tuple[list[Pane], set[str]]:
    """Report an agent that stopped working as done; in an open tab Herdr says idle (CDR-0002).

    `worked` names the panes whose agent has worked and not been blocked since. `started` names one
    that began to work, which the panes may no longer show. Return the panes and the new `worked`.

    Idle after blocked stays idle: the user refused a request. So does idle after Herdr's own done:
    the user has seen it.
    """
    worked = {*worked, started}
    marked, still = [], set()
    for pane in panes:
        if pane.agent and pane.pane_id:
            if pane.status == "working":
                still.add(pane.pane_id)
            elif pane.pane_id in worked and pane.status not in ("blocked", "done"):
                still.add(pane.pane_id)
                if pane.status == "idle":
                    pane = pane._replace(status="done")
        marked.append(pane)
    return marked, still


def working_panes(panes: Iterable[Pane]) -> set[str]:
    """Return the ids of the panes whose agent works now."""
    return {p.pane_id for p in panes if p.agent and p.pane_id and p.status == "working"}


def just_finished(
    panes: Iterable[Pane], working_before: Iterable[str], started: Optional[str] = None
) -> list[Pane]:
    """Return the done panes whose agent was working before, or has `started` since.

    `panes` come from `mark_finished`.
    """
    candidates = {*working_before, started}
    return [
        p for p in panes if p.agent and p.pane_id and p.status == "done" and p.pane_id in candidates
    ]


def to_report(panes: Iterable[Pane], finished: Iterable[Pane]) -> list[Summary]:
    """Return the statuses to send, in order. The last one is the session's true status.

    Working outranks done, so a finish while others work goes first, on its own.
    """
    overall = summarize(panes)
    finished = list(finished)
    if overall.state == "working" and finished:
        return [summarize(finished), overall]
    return [overall]


def summarize(panes: Iterable[Pane]) -> Summary:
    """Return the most urgent status. Unknown statuses and panes without an agent do not count.

    `CLEAR` means that nothing is left to show.
    """
    known = [pane for pane in panes if pane.agent and pane.status in MOST_URGENT_FIRST]
    for state in MOST_URGENT_FIRST:
        agents = {pane.agent for pane in known if pane.status == state}
        if agents:
            return Summary(state, agents.pop() if len(agents) == 1 else None)
    return CLEAR
