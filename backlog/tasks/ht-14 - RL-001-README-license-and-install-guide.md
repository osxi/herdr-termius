---
id: HT-14
title: '[RL-001] README, license and install guide'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:56Z'
updated_date: '2026-12-30T02:49:15Z'
field_updated_at:
  content: '2026-12-30T02:49:15.367Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-4
dependencies:
  - HT-10
priority: medium
type: docs
ordinal: 14000
workflow_history:
  - at: '2026-12-30T02:05:56Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A stranger can install, check and remove the plugin.

## Why (user value)
It is meant for all Herdr and Termius users, not only its author.

## Scope
`README.md` with requirements, install, uninstall, privacy and known limits; an MIT `LICENSE`; a `CHANGELOG.md`.

## Out of scope
Publishing; a website.

## Verification
Follow the README from a clean checkout; run `check`.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `LICENSE` is MIT and `CREDITS.md` is up to date
- [ ] #2 The README states the minimum Herdr, Termius and Python versions
- [ ] #3 It says plainly that there are no alerts while iOS has suspended Termius
- [ ] #4 Following the README from a clean checkout gives a working plugin on Linux
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided by the human on 2026-12-29: the LICENSE copyright line is `Copyright (c) 2026 osxi`.
<!-- SECTION:NOTES:END -->
