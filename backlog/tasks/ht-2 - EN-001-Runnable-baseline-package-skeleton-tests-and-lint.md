---
id: HT-2
title: '[EN-001] Runnable baseline: package skeleton, tests and lint'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:50Z'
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
- [ ] #1 `.ravdo/ravdo check --jobs 4` runs lint and test and prints `All checks passed.`
- [ ] #2 A deliberately failing test makes `check` exit non-zero
- [ ] #3 The plugin code imports only the Python 3.9 standard library
<!-- AC:END -->
