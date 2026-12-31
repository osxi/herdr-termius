---
id: HT-15
title: '[HU-004] Check the plugin on a Mac running Herdr'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:56Z'
updated_date: '2026-12-31T11:11:34Z'
field_updated_at:
  content: '2026-12-31T11:11:34.736Z'
labels:
  - P2
  - size-S
  - lane-human
milestone: m-4
dependencies:
  - HT-11
  - HT-14
priority: medium
type: human
ordinal: 15000
workflow_history:
  - at: '2026-12-30T02:05:56Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Confirm the plugin works on a macOS host, or drop macOS from the first release.

## Why (user value)
macOS support is planned, but development happens on Linux.

## Scope
Install, one status change and one reconnect on a Mac with Python 3.

## Out of scope
Fixing problems; file follow-ups.

## Verification
Record the macOS, Herdr and Python versions and the result.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The result on macOS is recorded here
- [ ] #2 If it was not tested or failed, macOS is removed from `platforms` in the manifest before release
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Also check on the Mac: whether reports garble the screen during heavy output (CDR-0001), and the processor time of the watcher (it runs ps every second).

Since HT-18 there is no watcher, so its processor time no longer matters. Check the shell function in zsh instead: attach, detach and one status change.

Since HT-21 the shell function is tested in zsh 5.9 on Linux, also with a real Herdr. On the Mac, check the macOS parts: finding the clients with ps and lsof, and garbling.
<!-- SECTION:NOTES:END -->
