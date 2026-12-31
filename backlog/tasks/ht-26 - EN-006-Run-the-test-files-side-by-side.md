---
id: HT-26
title: '[EN-006] Run the test files side by side'
status: In Progress
assignee:
  - '@ht26'
created_date: '2026-12-31T20:01:42Z'
updated_date: '2026-12-31T20:20:38Z'
field_updated_at:
  content: '2026-12-31T20:20:38.369Z'
  status: '2026-12-31T20:20:38.369Z'
  assignee: '2026-12-31T20:20:38.369Z'
labels:
  - P3
  - size-S
  - lane-plugin
milestone: m-1
dependencies:
  - HT-24
priority: low
type: chore
ordinal: 26000
workflow_history:
  - at: '2026-12-31T20:01:42Z'
    status: To Do
  - at: '2026-12-31T20:20:38Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`check` gives its answer in clearly less than the present 30 seconds.

## Why (user value)
The suite runs before every commit and after every merge, one test after another, and mostly waits.

## Scope
The test command in `ravdo.toml`, with a small runner in `tools/` if needed: one process for each test module, a limit that follows `RAVDO_JOBS`, full output for failures. `tools/other_versions.py` already runs modules this way in Docker; share the code where that is simple. `tests/test_attach.py` and `tests/test_main.py` may need to be split, since the slowest module sets the time.

## Out of scope
Removing tests or shortening the time limits they check. New dependencies.

## Verification
Time before and after on the same host, and ten runs in a row without a random failure.

## Decisions
ADR-0001 (standard library only).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The time of the suite before and after is recorded, and it takes at most half as long
- [ ] #2 The same number of tests runs as before, and a failing test or a module that cannot load makes the command fail
- [ ] #3 Ten runs in a row pass
- [ ] #4 The number of processes follows RAVDO_JOBS
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-31: one worker (Claude, Sonnet, medium), after HT-24 is merged. Measured before the start on the same host: 162 tests one after another in 29.5 s; one process for each module takes 21 s, because tests.test_main alone needs 21 s and tests.test_attach 7 s.

Launched ht26: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
