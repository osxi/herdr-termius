---
id: HT-21
title: '[EN-002] Test the shell function in zsh and the code on Python 3.9'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-31T11:08:47Z'
updated_date: '2026-12-31T11:11:34Z'
field_updated_at:
  status: '2026-12-31T11:11:34.223Z'
  content: '2026-12-31T11:11:34.223Z'
labels:
  - P2
  - size-S
  - lane-plugin
milestone: m-1
dependencies: []
priority: medium
type: chore
ordinal: 21000
workflow_history:
  - at: '2026-12-31T11:08:47Z'
    status: In Progress
  - at: '2026-12-31T11:11:34Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Know that the shell function works in zsh and that the plugin runs on Python 3.9, the oldest version it promises.

## Why (user value)
zsh is the default shell on macOS, and neither was ever tested.

## Scope
Run the test suite in containers with zsh and with Python 3.9, fix what breaks, and make the run repeatable. Correct the README.

## Out of scope
macOS itself (HT-15).

## Verification
The suite passes in both containers.

## Decisions
ADR-0001, ADR-0003.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The attach tests pass in a real zsh, an interactive one included
- [x] #2 The suite passes on Python 3.9
- [x] #3 One command repeats both runs
- [x] #4 README and ADR-0003 follow-ups say what was tested
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The attach tests now run completely in bash and in zsh, with an interactive shell included. No fix to the shell function or the plugin was needed. tools/other_versions.py repeats the suite in Docker with Python 3.9.25 and zsh 5.9. Also run by hand: the attach tests in zsh 5.8, before the interactive test existed, and the live tests with Herdr 0.9.5, zsh 5.9 and Python 3.9 (40 of 40 attaches right). This settles the untested zsh in ADR-0003 on Linux; macOS stays with HT-15.
<!-- SECTION:FINAL_SUMMARY:END -->
