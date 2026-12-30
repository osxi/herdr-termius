---
id: HT-2
title: '[EN-001] Runnable baseline: package skeleton, tests and lint'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-30T02:05:50Z'
updated_date: '2026-12-30T02:17:45Z'
field_updated_at:
  status: '2026-12-30T02:17:45.535Z'
  assignee: '2026-12-30T02:16:56.760Z'
  content: '2026-12-30T02:17:45.535Z'
labels:
  - P0
  - size-S
  - lane-plugin
milestone: m-3
dependencies: []
priority: high
type: chore
ordinal: 2000
workflow_history:
  - at: '2026-12-30T02:05:50Z'
    status: To Do
  - at: '2026-12-30T02:16:56Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T02:17:45Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A worker can run one command and get real lint and test results.

## Why (user value)
Every later task needs a check that means something.

## Scope
Package layout for the layers in ADR-0001, one real `unittest` test, and `lint`, `test` and `format` commands in `ravdo.toml`. Development tools must have an allowlisted license; the plugin itself stays standard library only.

## Out of scope
Plugin behavior; CI.

## Verification
Break a test and see `check` fail, then fix it. Run `.ravdo/ravdo check --jobs 4`.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `.ravdo/ravdo check --jobs 4` runs lint and test and prints `All checks passed.`
- [x] #2 A deliberately failing test makes `check` exit non-zero
- [x] #3 The plugin code imports only the Python 3.9 standard library
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Done inline by the coordinator (Claude, Opus 5.6).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Package skeleton with one module per ADR-0001 layer, an architecture test that enforces the layer order and the standard-library rule, and ruff (pinned and hash-checked, in the ignored .tools/ folder) behind lint and format. Verified: check passes; a deliberately failing test made it exit 1. Not verified here: running on Python 3.9 itself (the host has 3.11).
<!-- SECTION:FINAL_SUMMARY:END -->
