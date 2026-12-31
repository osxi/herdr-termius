---
id: HT-24
title: '[EN-004] Do not warn about a Herdr client that is closing'
status: Done
assignee:
  - '@ht24'
created_date: '2026-12-31T20:01:41Z'
updated_date: '2026-12-31T20:20:26Z'
field_updated_at:
  status: '2026-12-31T20:20:26.476Z'
  assignee: '2026-12-31T20:13:07.835Z'
  content: '2026-12-31T20:20:26.476Z'
labels:
  - P2
  - size-S
  - lane-plugin
milestone: m-1
dependencies: []
priority: medium
type: bug
ordinal: 24000
workflow_history:
  - at: '2026-12-31T20:01:41Z'
    status: To Do
  - at: '2026-12-31T20:13:07Z'
    from: To Do
    status: In Progress
  - at: '2026-12-31T20:20:26Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A client that ends while the plugin looks at it leaves no warning in the plugin log.

## Why (user value)
The README sends people to that log to see what went wrong, and a harmless warning there misleads them. It also makes tests fail at random when another Herdr runs on the same host.

## Scope
`_linux_clients` in `herdr_termius/clients.py`. Seen once, on 2026-12-31: a hook test failed with "skipped Herdr client ...: cannot inspect" while live tests ran beside it, and passed alone. A client that was just closing is the likely cause, not a proven one, so reproduce it first. A client that is still there but cannot be inspected keeps its warning.

## Out of scope
The macOS code. Other warnings.

## Verification
A failing test first, then many hook runs while clients start and stop in an isolated Herdr.

## Decisions
ADR-0001.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The cause is reproduced by a test that fails before the fix
- [x] #2 A client that ends during the look is left out without a warning
- [x] #3 A running client that cannot be inspected is still skipped and logged
- [x] #4 The unit tests pass while the live tests run beside them, several times in a row
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-31: one worker each for HT-24 and HT-25 (Claude, Sonnet, medium), at the same time. The coordinator launches, reviews and merges them. Every push needs a new approval.

Launched ht24: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A client that ends while a hook looks at it is left out without a warning; a running client that cannot be inspected is still skipped and logged. The cause is reproduced with real processes: one that ends after its command line was read then refuses its environment and descriptors. The command line is now read again after the look; gone or empty means ended.

Merge commit 9db7918. Checked: two tests with a real child process and one synthetic test failed before the fix; check --full passed on the merge; Python 3.9 with zsh passed in Docker. Six rounds of the unit tests passed while 45 runs of the live tests ran beside them against isolated Herdr servers. In a stress run of the worker, 4041 warnings before the fix and none after it.

Not verified: macOS (out of scope). Reachable at once: every hook uses this code.
<!-- SECTION:FINAL_SUMMARY:END -->
