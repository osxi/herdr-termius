---
id: HT-3
title: '[ST-001] Spike: how to refresh status after a reconnect'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-30T02:05:51Z'
updated_date: '2026-12-30T02:32:01Z'
field_updated_at:
  status: '2026-12-30T02:26:53.551Z'
  assignee: '2026-12-30T02:23:53.862Z'
  content: '2026-12-30T02:32:01.448Z'
labels:
  - P0
  - size-S
  - lane-plugin
milestone: m-3
dependencies: []
priority: high
type: spike
ordinal: 3000
workflow_history:
  - at: '2026-12-30T02:05:51Z'
    status: To Do
  - at: '2026-12-30T02:23:53Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T02:26:53Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Decide how Termius gets the current status right after a client attaches.

## Why (user value)
Phones reconnect often; without this Termius shows nothing until an agent changes status.

## Question
No Herdr hook runs on attach. Which works best: a small watcher started by the startup hook, another hook that happens to fire on attach, or a line in the user's shell startup? Compare correctness, processes left behind, effort to install and delay.

## Time box
Half a day; then stop and record what is still unknown.

## Scope
Disposable experiments against Herdr 0.9.5.

## Out of scope
Production code.

## Verification
Reproducible steps in a research note under `docs/research/`, with measured delays.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A research note compares at least three options with observed results
- [x] #2 A proposed ADR recommends one option and links this task, even if the result is inconclusive
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Done inline by the coordinator (Claude, Opus 5.6).

ADR-0002 accepted by the human on 2026-12-29. Implementation: HT-11.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
No Herdr hook runs on attach (all 22 event hooks and startup logged). A foreground watcher with a 1 s interval restored the status in 1.01 s at most and left no process behind after a normal stop; at 0.5 s also after SIGKILL. Note: docs/research/2026-12-29-status-after-reconnect.md. Proposed ADR-0002 recommends the watcher and waits for the human. Not verified: macOS, live handoff, stopping when the plugin is disabled.
<!-- SECTION:FINAL_SUMMARY:END -->
