---
id: HT-6
title: '[ST-003] Combine pane statuses into one'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-30T02:05:52Z'
updated_date: '2026-12-30T02:19:29Z'
field_updated_at:
  status: '2026-12-30T02:19:29.787Z'
  assignee: '2026-12-30T02:19:16.880Z'
  content: '2026-12-30T02:19:29.787Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-2
priority: high
type: feature
ordinal: 6000
workflow_history:
  - at: '2026-12-30T02:05:52Z'
    status: To Do
  - at: '2026-12-30T02:19:16Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T02:19:29Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Turn the statuses of all agent panes into one status.

## Why (user value)
A phone screen needs one answer: does anything need me?

## Scope
The pure `status` layer: blocked, working, done, idle, in that order; unknown and panes without an agent are left out.

## Out of scope
Reading from Herdr; one record per pane.

## Verification
Table-driven unit tests, written first; run the full suite and `check`.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Tests cover every pair of statuses and show the documented order
- [x] #2 No agent panes gives an explicit result meaning `clear`
- [x] #3 An unrecognized status is left out and does not raise an error
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Done inline by the coordinator (Claude, Opus 5.6).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pure summarize() in herdr_termius/status.py: blocked, working, done, idle; unknown statuses and panes without an agent are left out; nothing left means CLEAR. The agent name is kept only when one agent holds the winning status, because naming one of several could be wrong. Verified by table-driven unit tests (RED captured first).
<!-- SECTION:FINAL_SUMMARY:END -->
