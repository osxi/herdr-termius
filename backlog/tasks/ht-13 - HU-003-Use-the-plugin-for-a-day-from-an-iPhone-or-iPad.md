---
id: HT-13
title: '[HU-003] Use the plugin for a day from an iPhone or iPad'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:55Z'
updated_date: '2026-12-31T19:11:56Z'
field_updated_at:
  content: '2026-12-31T19:11:56.727Z'
labels:
  - P1
  - size-S
  - lane-human
milestone: m-3
dependencies:
  - HT-11
  - HT-12
  - HT-18
priority: high
type: human
ordinal: 13000
workflow_history:
  - at: '2026-12-30T02:05:55Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Judge whether the first version is useful and stays out of the way.

## Why (user value)
Tests can prove the bytes, not the experience.

## Scope
Normal work with Claude and Codex in Herdr over Termius, including reconnects.

## Out of scope
New features; file follow-ups instead.

## Verification
Record findings here in plain words. Do not commit screenshots.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Claude and Codex were each seen working, waiting and done in Termius
- [ ] #2 At least three reconnects showed the right status
- [ ] #3 Any screen glitch or wrong status is recorded or filed as a task
- [ ] #4 It is recorded whether push alerts should be planned next
- [ ] #5 It is recorded how blocked and idle look on the Connections screen
- [ ] #6 It is recorded whether a reconnect repeats a notification
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Ready to try once the plugin is linked: README.md, Install and Check. Look at the reconnects in particular, and at what stays visible after you detach from Herdr.

Decided by the human on 2026-12-29: no push alerts for now; they stay a non-goal. Also decided: keep Herdr's idle for an agent that finishes in the open tab instead of turning it into done. Reconsider either one here after a day of use.

Later on 2026-12-29 the human changed the second decision above: working to idle now counts as done (CDR-0002, HT-17).

Since HT-18 the status after a reconnect comes from the shell function, not from a watcher. Start Herdr by typing herdr in a new login. Look at each reconnect, at detaching (the status should go away), and at whether a reconnect repeats a notification.

Taken over from HT-5 on 2026-12-31: the last two criteria. python3 tools/phone_check.py screens, in a plain SSH shell in Termius, asks for both and saves the answers in reports/phone-check. Notifications very likely appear only while another app is in front, so switch to Safari to see them. Since HT-19 an agent that finishes while another works is announced too; watch for missing or double ones.
<!-- SECTION:NOTES:END -->
