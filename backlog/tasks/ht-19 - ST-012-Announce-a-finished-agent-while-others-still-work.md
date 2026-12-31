---
id: HT-19
title: '[ST-012] Announce a finished agent while others still work'
status: To Do
assignee: []
created_date: '2026-12-31T10:57:49Z'
updated_date: '2026-12-31T18:52:41Z'
field_updated_at:
  content: '2026-12-31T18:52:41.075Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-18
priority: high
type: feature
ordinal: 19000
workflow_history:
  - at: '2026-12-31T10:57:49Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Termius notifies when an agent finishes, also while another agent works.

## Why (user value)
Today working outranks done, so the status does not change and no notification is likely.

## Scope
When an agent finishes and the combined status is working, send done, then working again. Chosen by the human on 2026-12-31. First find out on the human's phone, with synthetic reports, whether Termius notifies for a short done and how long it has to last. Write a CDR with the result.

## Out of scope
The order of statuses at rest. Any process that outlives the hook.

## Verification
The phone test comes first; then unit tests and an isolated Herdr.

## Decisions
CDR-0002, ADR-0001, ADR-0003. If a short done does not notify, ask the human again; the other option was to rank done above working.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 It is recorded whether Termius 8.3 notifies for a short done, and the shortest time that works
- [ ] #2 One agent finishing while another works sends done and then working
- [ ] #3 The last status sent is always the true one, also when two agents finish together
- [ ] #4 A blocked agent is never hidden by a short done
- [ ] #5 The human saw the notification on the phone
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Phone test, first run, 2026-12-31: a done that stays did not notify, after 6 seconds of working in a plain SSH shell. That contradicts the notification seen on 2026-12-29 (HT-5), so the run is inconclusive and says nothing about a short done. The script had not said how long to stay out of Termius. It now does, and on a failure it tries 30 seconds of work and then blocked. No worker launched yet.

Second phone run and a real done through Herdr, 2026-12-31: Termius showed Done but did not notify, not even for a done that stays (details in HT-5). The short done cannot be judged until a normal done notifies again. No worker launched.

A normal done notifies again since 2026-12-31 12:52 (HT-5), so the short done can be tested now.
<!-- SECTION:NOTES:END -->
