---
id: HT-20
title: '[ST-013] Guide the phone checks with a script'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-31T11:08:46Z'
updated_date: '2026-12-31T11:11:33Z'
field_updated_at:
  status: '2026-12-31T11:11:33.741Z'
  content: '2026-12-31T11:11:33.741Z'
labels:
  - P1
  - size-S
  - lane-plugin
milestone: m-3
dependencies: []
priority: high
type: feature
ordinal: 20000
workflow_history:
  - at: '2026-12-31T11:08:46Z'
    status: In Progress
  - at: '2026-12-31T11:11:33Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
One command in Termius sends each test status, asks what the person saw and saves the answers.

## Why (user value)
HT-5 and HT-19 wait for facts that only the phone can show, and typing the commands by hand is slow.

## Scope
`tools/phone_check.py`: a part for the short done (HT-19) and one for the screens and the reconnect (HT-5).

## Out of scope
The plugin itself.

## Verification
Unit tests with a simulated person, and a run on a pseudo-terminal.

## Decisions
ADR-0001.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The short part finds the shortest done that notifies twice in a row, or tries a second record
- [x] #2 The screens part covers the four statuses, two records and a done without working before it
- [x] #3 The status is cleared at the end, also after an interruption
- [x] #4 Answers are saved outside git
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
tools/phone_check.py guides the short-done test (HT-19) and the open points of HT-5 and saves the answers in reports/phone-check. Checked by unit tests with a simulated person and one run on a pseudo-terminal. Not verified here: a run in Termius; that happens in HT-19 and HT-5.
<!-- SECTION:FINAL_SUMMARY:END -->
