---
id: HT-1
title: '[HU-001] Kickoff: the agent leads, you answer and accept'
status: Done
assignee: []
created_date: '2026-12-29T20:15:08Z'
updated_date: '2026-12-30T02:06:09Z'
field_updated_at:
  content: '2026-12-30T02:06:09.921Z'
  status: '2026-12-30T02:06:09.920Z'
labels:
  - P0
  - size-M
  - lane-human
milestone: m-2
dependencies: []
priority: high
type: human
ordinal: 1000
workflow_history:
  - at: '2026-12-29T20:15:08Z'
    status: To Do
  - at: '2026-12-30T02:06:09Z'
    checked: {ac: [1, 2, 3]}
  - at: '2026-12-30T02:06:09Z'
    from: To Do
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Say "run the kickoff" to an agent. The agent leads the conversation and follows `.ravdo/docs/process/kickoff.md` (new or existing project); you answer its questions and accept or amend each proposed record.

## Why (user value)
Everything after it needs agreed goals, a stack decision and a first slice on the board.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 docs/product/vision.md and docs/process/charter.md are filled in and reviewed by the human
- [x] #2 The stack and layers ADR exists and the human accepted or amended it
- [x] #3 The first tasks are on the board with milestones and acceptance criteria; `.ravdo/ravdo ready` lists them
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Kickoff interview, 2026-12-29. The human's answers: first version is status in Termius, push later; ADR-0001 accepted; charter priority order kept; public release under MIT; count every agent Herdr detects; all listed non-goals confirmed; local commit approved, no push. The human has not yet seen the status on a device: HT-5.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Vision and charter reviewed, ADR-0001 accepted, research note written, HT-2 to HT-16 created in milestones m-3 and m-4. No code yet; lint and test are not configured until HT-2.
<!-- SECTION:FINAL_SUMMARY:END -->
