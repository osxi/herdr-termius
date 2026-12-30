---
id: HT-9
title: '[ST-006] Write reports to a terminal safely'
status: Done
assignee:
  - '@ht9'
created_date: '2026-12-30T02:05:54Z'
updated_date: '2026-12-30T02:34:57Z'
field_updated_at:
  status: '2026-12-30T02:34:57.630Z'
  assignee: '2026-12-30T02:32:29.498Z'
  content: '2026-12-30T02:34:57.630Z'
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
  - at: '2026-12-30T02:34:57Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3]}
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
- [x] #1 A full or vanished tty returns within 100 ms and is logged
- [x] #2 Paths that are not a tty owned by the user are refused
- [x] #3 Each report is sent with exactly one write call
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Interface (fixed, HT-10 builds on it): `send(tty: str, report: bytes, timeout: float = 0.1) -> bool` in `herdr_termius/writer.py`. True when the whole report was written. Expected failures (refused path, full or vanished tty) return False and are logged with the standard `logging` module; they do not raise.

CDR-0001 applies: retry a refused write until the timeout. Criterion 3 has one exception: when a write is cut short, send only the missing rest within the same limit.
Check the opened descriptor (fstat, isatty), not just the path, so that nothing can be swapped in between. Open with O_WRONLY | O_NOCTTY | O_NONBLOCK, plus O_NOFOLLOW.
Files: herdr_termius/writer.py, tests/test_writer.py. Leave clients.py to HT-8.

Launched ht9: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
send() in herdr_termius/writer.py: checks the opened descriptor is a terminal owned by this user, then one non-blocking write; per CDR-0001 it retries a refused write for up to 100 ms and sends only the missing rest of a cut one. Checked by unit tests and check --full on the merge, and by the coordinator live: 391,278 reports into nearly full terminals, 191 cut by the kernel, all completed; one report received through a lab Herdr. Not verified: macOS (HT-15), a real phone. Not reachable by a user until HT-10 calls it. Known limits: a device is opened before it can be refused, and O_NOFOLLOW covers only the last path component.
<!-- SECTION:FINAL_SUMMARY:END -->
