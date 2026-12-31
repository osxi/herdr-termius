---
id: HT-18
title: '[ST-011] Restore the status after a reconnect without a background process'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-31T10:42:15Z'
updated_date: '2026-12-31T10:57:48Z'
field_updated_at:
  content: '2026-12-31T10:57:48.591Z'
  status: '2026-12-31T10:57:48.591Z'
labels:
  - P0
  - size-M
  - lane-plugin
milestone: m-3
dependencies:
  - HT-11
decisions:
  - decision-adr-3
priority: high
type: feature
ordinal: 18000
workflow_history:
  - at: '2026-12-31T10:42:15Z'
    status: In Progress
  - at: '2026-12-31T10:43:04Z'
    checked: {ac: [1, 2, 3, 4, 5]}
  - at: '2026-12-31T10:50:19Z'
    checked: {ac: [6]}
  - at: '2026-12-31T10:57:48Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Termius has the current status after every reconnect, and no process stays behind.

## Why (user value)
The human ruled out a watcher and wants reconnects to work reliably.

## Scope
Report on attach through a shell function, clear on detach, remove the watcher.

## Out of scope
Changes to Herdr itself.

## Verification
Unit tests, a live test in an isolated Herdr, then the human on a phone (HT-13).

## Decisions
ADR-0003, which supersedes ADR-0002.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The current status reaches the terminal before Herdr draws, for every way to name a session
- [x] #2 A status change during an attach is not lost
- [x] #3 Detaching clears the status
- [x] #4 Herdr starts unchanged when the plugin, Python or the lock fails
- [x] #5 No plugin process keeps running
- [x] #6 The human accepted ADR-0003
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
On branch ht18-attach-without-watcher, not merged. Checked: ravdo check; live tests in an isolated Herdr 0.9.5; an interactive bash with attach, status change and detach, twice, with no plugin process left. Not checked: a phone, zsh, macOS. Merging needs care: the live Herdr has the old manifest and watcher, so unlink the plugin, merge, then link it again.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A shell function reports the status before Herdr starts, hands the process over with exec and clears the status after a detach (ADR-0003). The watcher is gone. Checked by unit tests, check --full, live tests in an isolated Herdr 0.9.5 (40 of 40 attaches with a change during or just after the attach) and an interactive bash. Live on the human's Herdr since 2026-12-31. Not verified: a phone (HT-13), zsh and macOS (HT-15).
<!-- SECTION:FINAL_SUMMARY:END -->
