---
id: HT-8
title: '[ST-005] Find the right Herdr client terminals'
status: In Progress
assignee:
  - '@ht8'
created_date: '2026-12-30T02:05:53Z'
updated_date: '2026-12-30T02:32:19Z'
field_updated_at:
  content: '2026-12-30T02:32:19.664Z'
  status: '2026-12-30T02:32:19.664Z'
  assignee: '2026-12-30T02:32:19.664Z'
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
  - at: '2026-12-30T02:32:19Z'
    from: To Do
    status: In Progress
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

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Interface (fixed, HT-10 builds on it): `find_clients(socket_path: str) -> list[str]` in `herdr_termius/clients.py` returns the tty paths, without duplicates, of the clients attached to the session whose API socket is `socket_path` (the hook gets it as HERDR_SOCKET_PATH). Log skipped clients with the standard `logging` module, never with their arguments or paths.

Findings from HT-3 (observed, Herdr 0.9.5, Linux):
- Every client keeps `<session directory>/herdr-client.log` open, and the API socket is `<session directory>/herdr.sock`. This named the right session for `herdr`, `herdr --session X`, `herdr session attach X` and `HERDR_SESSION=X`. Linux: `/proc/<pid>/fd`; macOS: `lsof -nP -a -p <pids> -F pfn` (output format seen on Linux only).
- The log folder ignores a HERDR_SOCKET_PATH override (read in the source), so a client or hook with a custom socket path cannot be matched this way: skip and log it, or list it under Known limitations.
- `herdr --remote <host>` shows a session on another host; never return it.
- `herdr server`, and short commands such as `herdr pane list`, are not clients.
- `sessions/one` lies inside the default session directory: compare whole paths, not prefixes.

Live run: use `tools/herdr_lab.py`, never the running Herdr. If the sandbox prevents it, say so in the handoff and the coordinator runs it.
Files: herdr_termius/clients.py, tests/test_clients.py. Leave writer.py to HT-9.

Launched ht8: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
