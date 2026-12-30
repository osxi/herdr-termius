---
id: HT-7
title: '[ST-004] Encode OSC 7501 reports'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-30T02:05:53Z'
updated_date: '2026-12-30T02:19:30Z'
field_updated_at:
  status: '2026-12-30T02:19:30.219Z'
  assignee: '2026-12-30T02:19:17.320Z'
  content: '2026-12-30T02:19:30.219Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-2
priority: high
type: feature
ordinal: 7000
workflow_history:
  - at: '2026-12-30T02:05:53Z'
    status: To Do
  - at: '2026-12-30T02:19:17Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T02:19:30Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Produce valid report bytes for each status.

## Why (user value)
An invalid report is dropped whole, so the user would see nothing.

## Scope
The pure `osc7501` layer: state, kind and app, plus `clear`, following specification revision 0.4.

## Out of scope
Messages, titles and progress; parsing reports.

## Verification
Unit tests against byte strings from the specification, written first.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Expected bytes match for working, blocked, done, idle and clear
- [x] #2 Values outside the allowed characters or length are refused, never sent
- [x] #3 No function accepts prompts, paths or pane titles
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Done inline by the coordinator (Claude, Opus 5.6).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pure encode() in herdr_termius/osc7501.py for the root record: state, kind (blocked only), app and clear, per specification revision 0.4. Anything outside the grammar raises ValueError. The specification has no idle or bare clear example, so those bytes follow its grammar. Verified by unit tests (RED captured first); display in Termius is HT-5.
<!-- SECTION:FINAL_SUMMARY:END -->
