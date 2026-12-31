---
id: HT-24
title: '[EN-004] Do not warn about a Herdr client that is closing'
status: In Progress
assignee:
  - '@ht24'
created_date: '2026-12-31T20:01:41Z'
updated_date: '2026-12-31T20:13:07Z'
field_updated_at:
  content: '2026-12-31T20:13:07.835Z'
  status: '2026-12-31T20:13:07.835Z'
  assignee: '2026-12-31T20:13:07.835Z'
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
- [ ] #1 The cause is reproduced by a test that fails before the fix
- [ ] #2 A client that ends during the look is left out without a warning
- [ ] #3 A running client that cannot be inspected is still skipped and logged
- [ ] #4 The unit tests pass while the live tests run beside them, several times in a row
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-31: one worker each for HT-24 and HT-25 (Claude, Sonnet, medium), at the same time. The coordinator launches, reviews and merges them. Every push needs a new approval.

Launched ht24: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
