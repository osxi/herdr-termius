---
id: HT-10
title: '[ST-007] Show live agent status in Termius through a Herdr plugin'
status: Done
assignee:
  - '@ht10'
created_date: '2026-12-30T02:05:54Z'
updated_date: '2026-12-30T02:53:07Z'
field_updated_at:
  status: '2026-12-30T02:53:07.601Z'
  assignee: '2026-12-30T02:49:25.212Z'
  content: '2026-12-30T02:53:07.602Z'
labels:
  - P0
  - size-M
  - lane-plugin
milestone: m-3
dependencies:
  - HT-6
  - HT-7
  - HT-8
  - HT-9
priority: high
type: feature
ordinal: 10000
workflow_history:
  - at: '2026-12-30T02:05:54Z'
    status: To Do
  - at: '2026-12-30T02:49:25Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T02:53:07Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
When an agent changes status, Termius shows the combined status within two seconds.

## Why (user value)
This is the first moment the product is useful.

## Scope
`herdr-plugin.toml`, the `pane.agent_status_changed` hook and the `main` entry point that joins the layers; `herdr plugin link` for local use.

## Out of scope
Refresh after a reconnect; clearing after panes close.

## Verification
An end-to-end test with a fake `herdr` and a pseudo-terminal, then a live run in a test Herdr session.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After `herdr plugin link`, a real status change writes the expected report to the client tty within two seconds
- [x] #2 Two hooks running at once leave the newest status in place
- [x] #3 The hook exits within one second and errors appear in `herdr plugin log`
- [x] #4 Linking needs no other setup
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-29: workers for HT-10, HT-11, HT-12 and HT-14 (Claude, Sonnet, medium, at most 2 at once).

Contract:
- Manifest: id `herdr-termius`, `min_herdr_version = "0.9.5"`, `platforms = ["linux", "macos"]`, hook command `["python3", "-m", "herdr_termius.main"]`. Herdr runs hooks in the plugin directory, without a shell, and passes HERDR_BIN_PATH, HERDR_SOCKET_PATH and HERDR_PLUGIN_STATE_DIR.
- `herdr_termius/herdr.py`: read `herdr pane list` through HERDR_BIN_PATH with a timeout. JSON: `result.panes[]`, each with `agent_status` and, only when there is one, `agent`. If reading fails, send nothing: missing is better than wrong.
- `main.py`: read panes, `summarize`, `encode`, `find_clients(HERDR_SOCKET_PATH)`, `send` to each. HT-11 and HT-12 reuse this step, so keep it callable as one function.
- Order (criterion 2): take a file lock, one per session, in HERDR_PLUGIN_STATE_DIR, and only then read the panes. The last hook to hold it then sees the newest state. Bound the wait so the hook still ends within one second. The lock file holds no data.
- Blocked is always sent with `kind=question`: Herdr does not say why an agent is blocked. HT-5 confirms how it looks.
- An agent name that OSC 7501 does not allow is left out; the status is still sent.
- Log with `logging` to standard error, which `herdr plugin log` shows. Never log prompts, titles, working directories or the raw pane list. Exit non-zero only when the status could not be read or encoded; a terminal that refuses a report is logged but is not a failure.
- End-to-end test with a fake `herdr` and a pseudo-terminal in the normal suite; add an opt-in live test with `tools/herdr_lab.py`, like `LiveTest` in tests/test_clients.py. The sandbox refuses Unix sockets, so the coordinator runs the live test.

Launched ht10: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
herdr-plugin.toml, herdr_termius/herdr.py and main.py: on pane.agent_status_changed the hook takes a per-session lock, reads the panes and sends one combined status to each client terminal. Checked by unit and end-to-end tests, check --full on the merge, and live by the coordinator in lab Herdr 0.9.5: linking needed no other setup; 12 changes arrived in 30 to 51 ms; after 30 changes in 0.15 s both clients held the newest status; a named session stayed separate; 43 hooks took at most 396 ms; a blocked lock ended the hook in 831 ms with the error in the plugin log. Not verified: a phone (HT-5), macOS (HT-15). Reachable with herdr plugin link; not yet linked in the human's Herdr.
<!-- SECTION:FINAL_SUMMARY:END -->
