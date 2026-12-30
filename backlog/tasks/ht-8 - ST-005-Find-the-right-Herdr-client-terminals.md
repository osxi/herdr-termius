---
id: HT-8
title: '[ST-005] Find the right Herdr client terminals'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:53Z'
labels:
  - P1
  - size-M
  - lane-plugin
milestone: m-3
dependencies:
  - HT-2
priority: high
type: feature
ordinal: 8000
workflow_history:
  - at: '2026-12-30T02:05:53Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
List the ttys of this user's Herdr clients that are attached to the hook's session.

## Why (user value)
Writing to the wrong terminal shows a wrong status or disturbs another program.

## Scope
The `clients` layer on Linux and macOS: tell clients from `herdr server`, handle several clients, and match named sessions.

## Out of scope
Writing to the tty; clients on other machines.

## Verification
Unit tests with recorded synthetic process lists for both systems; a live run on Linux.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `herdr server` and other users' processes are never returned
- [ ] #2 Two clients on one session are both returned; a client on another named session is not
- [ ] #3 A client whose session cannot be determined is skipped and logged
- [ ] #4 Tests cover Linux and macOS process list formats
<!-- AC:END -->
