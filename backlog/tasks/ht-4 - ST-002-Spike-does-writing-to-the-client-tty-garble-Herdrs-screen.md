---
id: HT-4
title: '[ST-002] Spike: does writing to the client tty garble Herdr''s screen?'
status: To Do
assignee: []
created_date: '2026-12-30T02:05:51Z'
labels:
  - P0
  - size-S
  - lane-plugin
milestone: m-3
dependencies: []
priority: high
type: spike
ordinal: 4000
workflow_history:
  - at: '2026-12-30T02:05:51Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Measure how often a report lands inside one of Herdr's own escape sequences.

## Why (user value)
Never disturbing the terminal is the first charter priority.

## Question
Is one non-blocking write per report safe enough, or is the wrapper alternative in ADR-0001 needed?

## Time box
Half a day; then stop and record what is still unknown.

## Scope
A test Herdr session on a pseudo-terminal, with heavy screen output and frequent reports.

## Out of scope
Production code; building the wrapper alternative; the user's live Herdr session.

## Verification
Capture the byte stream and count reports that split another sequence; describe the setup in a research note.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A research note gives the number of reports sent, the number that split another sequence and the setup used
- [ ] #2 A proposed CDR or ADR says to keep the direct write or to change approach
<!-- AC:END -->
