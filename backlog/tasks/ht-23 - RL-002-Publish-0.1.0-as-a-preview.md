---
id: HT-23
title: '[RL-002] Publish 0.1.0 as a preview'
status: To Do
assignee: []
created_date: '2026-12-31T19:11:57Z'
labels:
  - P2
  - size-S
  - lane-docs
  - needs-decision
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 23000
workflow_history:
  - at: '2026-12-31T19:11:57Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Anybody can install version 0.1.0 with `herdr plugin install osxi/herdr-termius`, marked as a preview.

## Why (user value)
Today the plugin runs only from a private checkout.

## Question
- [ ] Making the repository public: ask the human right before that step. On 2026-12-31 they chose to prepare a preview, not to publish yet.

## Scope
Prepare first, publish only after the yes:
1. Read the whole repository and its history for anything private; the board and research notes become public too.
2. Date the changelog section as 0.1.0 and call it a preview in the README, with what was tested: Linux, Herdr 0.9.5, Termius 8.3 on one phone.
3. Make the README install steps right for `herdr plugin install`, also the path in the shell startup line, since Herdr then chooses the directory.
4. After the yes: push, make the repository public, tag v0.1.0, create a GitHub pre-release.
5. Install it from GitHub into an isolated Herdr and check one status change and one attach.

## Out of scope
macOS (dropped for 0.1.0 in HT-15). Announcing it anywhere.

## Verification
`check --full` on the release commit, and step 5.

## Decisions
ADR-0001, ADR-0003, CDR-0001 to CDR-0003, HT-16.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The history was read for private data and the result is recorded
- [ ] #2 The README install steps were followed literally in an isolated Herdr and work
- [ ] #3 The human approved making the repository public, with the date
- [ ] #4 The tag and the GitHub pre-release exist, and an install from GitHub works
<!-- AC:END -->
