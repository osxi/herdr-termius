---
id: HT-28
title: '[RL-004] Publish 0.1.1 after the day of use'
status: To Do
assignee: []
created_date: '2026-12-31T20:32:53Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-4
dependencies:
  - HT-13
priority: medium
type: chore
ordinal: 28000
workflow_history:
  - at: '2026-12-31T20:32:53Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
People who install or update the plugin get the fixes made since 0.1.0.

## Why (user value)
The fix for the misleading warning (HT-24) is in master, but in no release.

## Scope
Everything under Unreleased in the changelog, including fixes that come out of HT-13. Set the version in the manifest, date the changelog section, and after the yes: push, tag, create a GitHub pre-release.

## Out of scope
New features. macOS. Announcing it anywhere.

## Verification
`check --full` on the release commit and a green run on GitHub. Install and update from GitHub in an isolated Herdr, and check one status change and one attach.

## Decisions
HT-23. On 2026-12-31 the human chose to wait for HT-13 before the next release.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The human approved publishing, with the date
- [ ] #2 The version is the same in the manifest, the changelog and the tag
- [ ] #3 The tag and the GitHub pre-release exist, and an install and an update from GitHub work in an isolated Herdr
<!-- AC:END -->
