---
id: HT-17
title: '[ST-010] Report done when an agent finishes in the open tab'
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-30T03:34:16Z'
labels:
  - P0
  - size-S
  - lane-plugin
milestone: m-3
dependencies:
  - HT-10
priority: high
type: feature
ordinal: 17000
workflow_history:
  - at: '2026-12-30T03:34:16Z'
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Termius is told that an agent has finished, also when it finishes in the Herdr tab that is open.

## Why (user value)
Termius has a setting "Program Status Notifications", and the human wants those notifications. Herdr calls such an agent idle, so nothing that says finished was sent.

## Scope
An agent that goes from working to idle counts as done until it works again. Follow Claude Code's own reports (recorded in the research note).

## Out of scope
One record per agent; other push services.

## Verification
Tests written first; the live test in a lab Herdr; the human checks the notification (HT-5).

## Decisions
CDR-0002, ADR-0001. Evidence: docs/research/2026-12-29-what-claude-code-reports.md.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 An agent that goes from working to idle in the open tab is reported as done until it works again
- [ ] #2 An agent that never worked, or whose permission request was refused, is reported as idle
- [ ] #3 A finished agent that Herdr calls done becomes idle once Herdr says it was seen
- [ ] #4 The state file holds pane ids only and is ignored after a server restart
<!-- AC:END -->
