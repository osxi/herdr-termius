---
id: HT-16
title: '[HU-005] Decide whether to publish version 0.1.0'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:57Z'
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
- [ ] #1 The choice, date, GitHub owner and repository name are recorded here
- [ ] #2 If approved, a task for the publishing steps exists
<!-- AC:END -->
