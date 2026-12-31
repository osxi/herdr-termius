---
id: HT-16
title: '[HU-005] Decide whether to publish version 0.1.0'
status: Done
assignee: []
created_date: '2026-12-30T02:05:57Z'
updated_date: '2026-12-31T19:11:58Z'
field_updated_at:
  status: '2026-12-31T19:11:58.181Z'
  content: '2026-12-31T19:11:58.181Z'
labels:
  - P2
  - size-S
  - lane-human
  - needs-decision
milestone: m-4
dependencies:
  - HT-13
  - HT-15
  - HT-14
priority: medium
type: human
ordinal: 16000
workflow_history:
  - at: '2026-12-30T02:05:57Z'
    status: To Do
  - at: '2026-12-31T19:11:58Z'
    from: To Do
    status: Done
    checked: {ac: [1, 2]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The human approves or postpones the public release.

## Why (user value)
Publishing is external and hard to undo.

## Question
Publish now, publish as a preview, or wait?

## Scope
Choose the GitHub owner and repository name and approve making it public.

## Out of scope
Pushing or publishing without this approval.

## Verification
Run `.ravdo/ravdo check --full` on the release commit and read the result.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The choice, date, GitHub owner and repository name are recorded here
- [x] #2 If approved, a task for the publishing steps exists
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided by the human on 2026-12-31: prepare a preview of 0.1.0, for the existing repository osxi/herdr-termius. The repository stays private until they say yes in the publishing task HT-23.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Choice: a preview, before the day of use in HT-13 is finished. Publishing steps and the last approval are in HT-23.
<!-- SECTION:FINAL_SUMMARY:END -->
