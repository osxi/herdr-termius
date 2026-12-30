---
id: HT-7
title: '[ST-004] Encode OSC 7501 reports'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:53Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-2
priority: high
type: feature
ordinal: 7000
workflow_history:
  - at: '2026-12-30T02:05:53Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Produce valid report bytes for each status.

## Why (user value)
An invalid report is dropped whole, so the user would see nothing.

## Scope
The pure `osc7501` layer: state, kind and app, plus `clear`, following specification revision 0.4.

## Out of scope
Messages, titles and progress; parsing reports.

## Verification
Unit tests against byte strings from the specification, written first.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Expected bytes match for working, blocked, done, idle and clear
- [ ] #2 Values outside the allowed characters or length are refused, never sent
- [ ] #3 No function accepts prompts, paths or pane titles
<!-- AC:END -->
