---
id: HT-12
title: '[ST-009] Clear the status when agents or panes go away'
status: Done
assignee:
  - '@ht12'
created_date: '2026-12-30T02:05:55Z'
updated_date: '2026-12-30T03:06:07Z'
field_updated_at:
  status: '2026-12-30T03:06:07.717Z'
  assignee: '2026-12-30T03:01:37.325Z'
  content: '2026-12-30T03:06:07.717Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-10
priority: high
type: feature
ordinal: 12000
workflow_history:
  - at: '2026-12-30T02:05:55Z'
    status: To Do
  - at: '2026-12-30T03:01:37Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T03:06:07Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Termius never keeps showing a status for an agent that is gone.

## Why (user value)
Correct status is the second charter priority: missing is better than wrong.

## Scope
Hooks for `pane.closed`, `pane.exited` and `pane.agent_detected`; leaving Herdr where it can be detected.

## Out of scope
Changing how Herdr detects agents.

## Verification
End-to-end tests that close a blocked pane and exit an agent.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Closing the only blocked pane updates the status within two seconds
- [x] #2 When no agents remain, a `clear` report is sent
- [x] #3 What remains visible after detaching from Herdr is tested or listed under Known limitations
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Linking into the human's own Herdr is approved for after HT-10, HT-11 and HT-12 are merged and tested in the lab (2026-12-29).

Contract. The coordinator logged the hooks in a lab Herdr 0.9.5:
- Closing a pane runs only `pane.closed`. An exiting shell or agent runs `pane.agent_status_changed` and `pane.agent_detected` (and `pane.exited` for the shell).
- **Closing a tab runs only `tab.closed`, and closing a workspace only `workspace.closed`; neither runs `pane.closed`.** Add both hooks to those in the scope, or a closed tab leaves its status behind.
- When any of these hooks runs, `herdr pane list` no longer shows the agent that went away.

So this is mostly manifest entries that run `python3 -m herdr_termius.main`; `report()` already sends `clear` when no agents remain. Add no new logic without a failing test that needs it.
After detaching, nothing may be written: the terminal then belongs to the shell, and ADR-0001 allows only terminals of Herdr clients. List under Known limitations (docstring of main.py) what can stay visible: by the OSC 7501 specification the terminal drops working and blocked when the program exits or a new prompt appears, if it can tell, but keeps done.
Opt-in live test: close a pane, a tab and a workspace with a blocked agent, and release an agent; each ends in `state=clear`. The coordinator runs it.
Files: herdr-plugin.toml, main.py docstring, tests/test_main.py. HT-14 runs in parallel and owns README.md, LICENSE, CHANGELOG.md and CREDITS.md.

Launched ht12: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Five more hooks (pane.closed, pane.exited, pane.agent_detected, tab.closed, workspace.closed) send the status again, so an agent that goes away no longer leaves its status behind. Tab and workspace hooks were added to the scope: Herdr runs no pane.closed for them. Checked by end-to-end tests, check --full on the merge, and live by the coordinator in lab Herdr 0.9.5: closing a blocked pane, tab and workspace and releasing an agent each ended in clear within two seconds. After detaching, a status can stay visible; that is listed under Known limitations and not tested on a device.
<!-- SECTION:FINAL_SUMMARY:END -->
