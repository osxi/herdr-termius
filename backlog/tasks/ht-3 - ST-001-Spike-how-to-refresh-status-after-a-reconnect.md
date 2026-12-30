---
id: HT-3
title: '[ST-001] Spike: how to refresh status after a reconnect'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:51Z'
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
- [ ] #1 A research note compares at least three options with observed results
- [ ] #2 A proposed ADR recommends one option and links this task, even if the result is inconclusive
<!-- AC:END -->
