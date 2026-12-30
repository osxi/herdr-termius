---
id: HT-6
title: '[ST-003] Combine pane statuses into one'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:52Z'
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
- [ ] #1 Tests cover every pair of statuses and show the documented order
- [ ] #2 No agent panes gives an explicit result meaning `clear`
- [ ] #3 An unrecognized status is left out and does not raise an error
<!-- AC:END -->
