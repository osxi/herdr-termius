---
id: HT-11
title: '[ST-008] Restore the status after a reconnect'
status: In Progress
assignee:
  - '@ht11'
created_date: '2026-12-30T02:05:55Z'
updated_date: '2026-12-30T02:53:17Z'
field_updated_at:
  content: '2026-12-30T02:53:17.858Z'
  status: '2026-12-30T02:53:17.858Z'
  assignee: '2026-12-30T02:53:17.858Z'
labels:
  - P0
  - size-M
  - lane-plugin
milestone: m-3
dependencies:
  - HT-3
  - HT-10
priority: high
type: feature
ordinal: 11000
workflow_history:
  - at: '2026-12-30T02:05:55Z'
    status: To Do
  - at: '2026-12-30T02:32:02Z'
    checked: {ac: [3]}
  - at: '2026-12-30T02:53:17Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Termius shows the correct status soon after the user reconnects.

## Why (user value)
Phones drop connections all the time.

## Scope
The option accepted from the ST-001 spike.

## Out of scope
Alerts while Termius is suspended.

## Verification
An end-to-end test that detaches, changes a status and attaches again.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Within two seconds of attaching, the client tty receives the current combined status
- [ ] #2 No extra process is left after the Herdr server stops
- [x] #3 The accepted record from ST-001 is linked here before work starts
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Accepted record from ST-001: ADR-0002 (docs/records/adr/0002-watch-for-new-clients-to-restore-status.md).

From HT-8: finding clients took 11 ms through /proc and 131 ms through ps and lsof (macOS path, timed on Linux). At one scan per second the macOS cost needs a check; a cheaper first look (ps alone, lsof only for new pids) may be needed.

Contract (ADR-0002):
- New module `herdr_termius/watcher.py`, run as `python3 -m herdr_termius.watcher`. It may import `main`; add it to ALLOWED in tests/test_architecture.py. Never detached, no threads.
- Start it from `[[startup]]` and from a second `[[events]]` entry on `pane.agent_status_changed` (a server already running at install never runs the startup hook). A per-session lock file in HERDR_PLUGIN_STATE_DIR, separate from the report lock, keeps it to one. The event start exits at once when the lock is taken; the startup start waits up to 3 s, because after a live handoff the old watcher needs a moment to go.
- Every second, look for clients that were not there at the last look, then use the same locked report step as the hook, so an old status can never follow a newer one.
- Tell clients apart by process, not only by tty: a phone that reconnects often gets the same tty number again. Extend clients.py for this and keep `find_clients` as it is for its callers.
- Attaching draws a full screen, so a slow connection can refuse the report. The watcher has to learn that and try that client again on the next looks, for up to 10 looks. The hook keeps its present behavior and exit codes.
- Exit within 2 s when the parent process changes. Also exit when `herdr plugin list` no longer shows this plugin as enabled with the same root as HERDR_PLUGIN_ROOT, or the server is gone: check that before reporting to a new client, and every 30 s. One slow or odd answer is not a reason to exit.
- macOS: run lsof only when the set of client processes changes (see the timing above).
- Log what goes wrong, once per cause rather than every second.
- Opt-in live test: attach after a status change, reconnect, `herdr server stop`, unlink. The coordinator runs it.

Launched ht11: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
