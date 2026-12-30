---
id: HT-10
title: '[ST-007] Show live agent status in Termius through a Herdr plugin'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:54Z'
labels:
  - P0
  - size-M
  - lane-plugin
milestone: m-3
dependencies:
  - HT-6
  - HT-7
  - HT-8
  - HT-9
priority: high
type: feature
ordinal: 10000
workflow_history:
  - at: '2026-12-30T02:05:54Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
When an agent changes status, Termius shows the combined status within two seconds.

## Why (user value)
This is the first moment the product is useful.

## Scope
`herdr-plugin.toml`, the `pane.agent_status_changed` hook and the `main` entry point that joins the layers; `herdr plugin link` for local use.

## Out of scope
Refresh after a reconnect; clearing after panes close.

## Verification
An end-to-end test with a fake `herdr` and a pseudo-terminal, then a live run in a test Herdr session.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 After `herdr plugin link`, a real status change writes the expected report to the client tty within two seconds
- [ ] #2 Two hooks running at once leave the newest status in place
- [ ] #3 The hook exits within one second and errors appear in `herdr plugin log`
- [ ] #4 Linking needs no other setup
<!-- AC:END -->
