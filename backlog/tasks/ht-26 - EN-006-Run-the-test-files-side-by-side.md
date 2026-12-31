---
id: HT-26
title: '[EN-006] Run the test files side by side'
status: Done
assignee:
  - '@ht26'
created_date: '2026-12-31T20:01:42Z'
updated_date: '2026-12-31T20:28:10Z'
field_updated_at:
  status: '2026-12-31T20:28:10.057Z'
  assignee: '2026-12-31T20:20:38.369Z'
  content: '2026-12-31T20:28:10.057Z'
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
  - at: '2026-12-31T20:28:10Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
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
- [x] #1 The time of the suite before and after is recorded, and it takes at most half as long
- [x] #2 The same number of tests runs as before, and a failing test or a module that cannot load makes the command fail
- [x] #3 Ten runs in a row pass
- [x] #4 The number of processes follows RAVDO_JOBS
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-31: one worker (Claude, Sonnet, medium), after HT-24 is merged. Measured before the start on the same host: 162 tests one after another in 29.5 s; one process for each module takes 21 s, because tests.test_main alone needs 21 s and tests.test_attach 7 s.

Launched ht26: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
tools/run_tests.py runs one process for each test class, several at once, and ravdo test and check use it. tools/other_versions.py uses it too, in one container.

Merge commit b0439d6. Time on the same host: 29.5 s before, 7.8 s with 8 processes and 9.4 s with 4. RAVDO_JOBS sets the number; without it, the CPU count up to 8. The 165 earlier tests all run, plus 12 for the runner. A failing test, a module that does not load, no tests, or a process that ends without a result makes the command fail.

Checked: check --full on the merge; ten runs in a row by the worker, and ten more on the merged master in two streams of five side by side, all passed; Python 3.9 with zsh passed in Docker in 18 s.

One process for each class instead of each module, because tests.test_main alone takes 21 s; no test file had to be split. GitHub still calls unittest directly. Not verified: macOS.
<!-- SECTION:FINAL_SUMMARY:END -->
