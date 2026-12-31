---
id: HT-22
title: '[EN-003] Load fewer Python modules when a hook starts'
status: To Do
assignee: []
created_date: '2026-12-31T18:58:48Z'
labels:
  - P3
  - size-S
  - lane-plugin
milestone: m-1
dependencies:
  - HT-19
priority: low
type: chore
ordinal: 22000
workflow_history:
  - at: '2026-12-31T18:58:48Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A hook and an attach spend less time on loading Python modules.

## Why (user value)
Attaching takes about 0.1 s longer with the plugin. Most of a hook is Python starting, not work.

## Scope
Find the expensive imports with `python3 -X importtime`, then avoid them or load them only where they are needed. Measured on 2026-12-31 on the development host: a hook takes 37 ms (median of 50), starting Python 7 ms, loading the plugin another 18 ms, `herdr pane list` 1 ms.

## Out of scope
A port to another language: on 2026-12-31 the human agreed to try this cheaper step instead of Rust. Changes in behavior. Making the code harder to read for a gain of a millisecond or two.

## Verification
The same measurements before and after, on the same host, and the existing tests, the live ones included.

## Decisions
ADR-0001 (layers, standard library only), ADR-0003 (attach).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The time to load the plugin is recorded before and after, for a hook and for an attach
- [ ] #2 Loading the plugin takes at most half of the 18 ms, or it is recorded why that is not possible
- [ ] #3 The tests pass, also on Python 3.9 and in zsh
<!-- AC:END -->
