---
id: HT-9
title: '[ST-006] Write reports to a terminal safely'
status: In Progress
assignee:
  - '@ht9'
created_date: '2026-12-30T02:05:54Z'
updated_date: '2026-12-30T02:32:29Z'
field_updated_at:
  content: '2026-12-30T02:32:29.499Z'
  status: '2026-12-30T02:32:29.498Z'
  assignee: '2026-12-30T02:32:29.498Z'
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
  - at: '2026-12-30T02:32:29Z'
    from: To Do
    status: In Progress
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

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Interface (fixed, HT-10 builds on it): `send(tty: str, report: bytes, timeout: float = 0.1) -> bool` in `herdr_termius/writer.py`. True when the whole report was written. Expected failures (refused path, full or vanished tty) return False and are logged with the standard `logging` module; they do not raise.

CDR-0001 applies: retry a refused write until the timeout. Criterion 3 has one exception: when a write is cut short, send only the missing rest within the same limit.
Check the opened descriptor (fstat, isatty), not just the path, so that nothing can be swapped in between. Open with O_WRONLY | O_NOCTTY | O_NONBLOCK, plus O_NOFOLLOW.
Files: herdr_termius/writer.py, tests/test_writer.py. Leave clients.py to HT-8.

Launched ht9: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
