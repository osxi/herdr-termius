---
id: HT-12
title: '[ST-009] Clear the status when agents or panes go away'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:55Z'
updated_date: '2026-12-30T02:49:14Z'
field_updated_at:
  content: '2026-12-30T02:49:14.886Z'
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
- [ ] #1 Closing the only blocked pane updates the status within two seconds
- [ ] #2 When no agents remain, a `clear` report is sent
- [ ] #3 What remains visible after detaching from Herdr is tested or listed under Known limitations
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Linking into the human's own Herdr is approved for after HT-10, HT-11 and HT-12 are merged and tested in the lab (2026-12-29).
<!-- SECTION:NOTES:END -->
