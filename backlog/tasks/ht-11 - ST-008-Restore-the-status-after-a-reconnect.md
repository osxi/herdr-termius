---
id: HT-11
title: '[ST-008] Restore the status after a reconnect'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:55Z'
updated_date: '2026-12-30T02:35:35Z'
field_updated_at:
  content: '2026-12-30T02:35:35.435Z'
labels:
  - P0
  - size-M
  - lane-plugin
milestone: m-3
dependencies:
  - HT-3
  - HT-10
priority: high
type: feature
ordinal: 11000
workflow_history:
  - at: '2026-12-30T02:05:55Z'
    status: To Do
  - at: '2026-12-30T02:32:02Z'
    checked: {ac: [3]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Termius shows the correct status soon after the user reconnects.

## Why (user value)
Phones drop connections all the time.

## Scope
The option accepted from the ST-001 spike.

## Out of scope
Alerts while Termius is suspended.

## Verification
An end-to-end test that detaches, changes a status and attaches again.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Within two seconds of attaching, the client tty receives the current combined status
- [ ] #2 No extra process is left after the Herdr server stops
- [x] #3 The accepted record from ST-001 is linked here before work starts
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Accepted record from ST-001: ADR-0002 (docs/records/adr/0002-watch-for-new-clients-to-restore-status.md).

From HT-8: finding clients took 11 ms through /proc and 131 ms through ps and lsof (macOS path, timed on Linux). At one scan per second the macOS cost needs a check; a cheaper first look (ps alone, lsof only for new pids) may be needed.
<!-- SECTION:NOTES:END -->
