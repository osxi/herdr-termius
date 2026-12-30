---
id: HT-9
title: '[ST-006] Write reports to a terminal safely'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:54Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-2
  - HT-4
priority: high
type: feature
ordinal: 9000
workflow_history:
  - at: '2026-12-30T02:05:54Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Send a report to a client tty without blocking Herdr or taking over the terminal.

## Why (user value)
A dropped phone connection must not hang anything on the host.

## Scope
The `writer` layer: check owner and device type, open without blocking or taking control, one write per report.

## Out of scope
Finding clients; the wrapper alternative.

## Verification
Pseudo-terminal tests, including a full buffer and a tty that disappears.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A full or vanished tty returns within 100 ms and is logged
- [ ] #2 Paths that are not a tty owned by the user are refused
- [ ] #3 Each report is sent with exactly one write call
<!-- AC:END -->
