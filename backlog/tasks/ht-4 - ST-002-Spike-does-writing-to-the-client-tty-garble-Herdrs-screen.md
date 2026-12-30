---
id: HT-4
title: '[ST-002] Spike: does writing to the client tty garble Herdr''s screen?'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-30T02:05:51Z'
updated_date: '2026-12-30T02:32:01Z'
field_updated_at:
  status: '2026-12-30T02:26:53.050Z'
  assignee: '2026-12-30T02:20:08.126Z'
  content: '2026-12-30T02:32:01.937Z'
labels:
  - P0
  - size-S
  - lane-plugin
milestone: m-3
dependencies: []
priority: high
type: spike
ordinal: 4000
workflow_history:
  - at: '2026-12-30T02:05:51Z'
    status: To Do
  - at: '2026-12-30T02:20:08Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T02:26:53Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Measure how often a report lands inside one of Herdr's own escape sequences.

## Why (user value)
Never disturbing the terminal is the first charter priority.

## Question
Is one non-blocking write per report safe enough, or is the wrapper alternative in ADR-0001 needed?

## Time box
Half a day; then stop and record what is still unknown.

## Scope
A test Herdr session on a pseudo-terminal, with heavy screen output and frequent reports.

## Out of scope
Production code; building the wrapper alternative; the user's live Herdr session.

## Verification
Capture the byte stream and count reports that split another sequence; describe the setup in a research note.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A research note gives the number of reports sent, the number that split another sequence and the setup used
- [x] #2 A proposed CDR or ADR says to keep the direct write or to change approach
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Done inline by the coordinator (Claude, Opus 5.6).

CDR-0001 accepted by the human on 2026-12-29. Implementation: HT-9; macOS check: HT-15.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Measured on Linux: 65,604 reports sent during heavy Herdr output, 56,760 arrived, none split another sequence. Found two needs for the writer: retry when refused, and finish a write that is cut short. Note: docs/research/2026-12-29-writing-to-the-client-tty.md. Proposed CDR-0001 keeps the direct write and waits for the human. Not verified: macOS (HT-15), inline images, a real phone connection.
<!-- SECTION:FINAL_SUMMARY:END -->
