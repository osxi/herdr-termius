---
id: HT-19
title: '[ST-012] Announce a finished agent while others still work'
status: Done
assignee:
  - '@ht19'
created_date: '2026-12-31T10:57:49Z'
updated_date: '2026-12-31T19:04:09Z'
field_updated_at:
  status: '2026-12-31T19:04:09.742Z'
  assignee: '2026-12-31T18:55:57.737Z'
  content: '2026-12-31T19:04:09.742Z'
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
  - at: '2026-12-31T18:55:47Z'
    checked: {ac: [1]}
  - at: '2026-12-31T18:55:57Z'
    from: To Do
    status: In Progress
  - at: '2026-12-31T19:01:44Z'
    checked: {ac: [2, 3, 4]}
  - at: '2026-12-31T19:04:09Z'
    from: In Progress
    status: Done
    checked: {ac: [5]}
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
- [x] #1 It is recorded whether Termius 8.3 notifies for a short done, and the shortest time that works
- [x] #2 One agent finishing while another works sends done and then working
- [x] #3 The last status sent is always the true one, also when two agents finish together
- [x] #4 A blocked agent is never hidden by a short done
- [x] #5 The human saw the notification on the phone
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Phone test, first run, 2026-12-31: a done that stays did not notify, after 6 seconds of working in a plain SSH shell. That contradicts the notification seen on 2026-12-29 (HT-5), so the run is inconclusive and says nothing about a short done. The script had not said how long to stay out of Termius. It now does, and on a failure it tries 30 seconds of work and then blocked. No worker launched yet.

Second phone run and a real done through Herdr, 2026-12-31: Termius showed Done but did not notify, not even for a done that stays (details in HT-5). The short done cannot be judged until a normal done notifies again. No worker launched.

A normal done notifies again since 2026-12-31 12:52 (HT-5), so the short done can be tested now.

Phone test, third run, 2026-12-31, Termius 8.3 (last version reported by the human), Safari in front: done notifies when it stays, for 0.5 seconds (2 of 2) and when working follows at once (2 of 2). So the shortest time is zero.

Design for the implementation, from the coordinator:
- When the combined status is working and an agent has just finished, send the done report and the working report together, as one byte string in one send. No sleep.
- The done report names the finished agent, or no agent when different kinds finished at once.
- Just finished means: seen working at the last hook, or named by this hook's started event, and counted as done now. An agent whose finish was already announced is not announced again. Blocked and then idle is not a finish. A closed pane is not a finish.
- When the combined status is blocked, send blocked alone. When it is done, send done alone, as today.
- A report on attach never announces a finish, and does not use up one that a hook still has to announce to the other clients.
- The state file stays private and holds only pane ids. An old file from the current version must still load.
- Keep the layers of ADR-0001 and the hook's time limit.

Launched ht19: provider claude, model sonnet, effort medium.

Merged on 2026-12-31 (commit 296c030) and so live in the human's Herdr. Checked: check --full on the merged result; all live tests in an isolated Herdr 0.9.5, with a new one for one agent finishing while another works; Python 3.9 and zsh in Docker. Reachable without new setup. Open: AC 5, the notification on the phone, and the human's answer on CDR-0003.

The human reported on 2026-12-31 that the Done banner appeared on the phone when one agent finished while another kept working, and accepted CDR-0003.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
When one agent finishes while another works, a hook sends done and working in one write (CDR-0003). Built by a Sonnet worker, reviewed and merged by the coordinator. Checked by unit tests, check --full, live tests in an isolated Herdr 0.9.5, Python 3.9 and zsh, and by the human on their phone. Limits: no notification while another agent is blocked, and a very late hook can announce a finish twice.
<!-- SECTION:FINAL_SUMMARY:END -->
