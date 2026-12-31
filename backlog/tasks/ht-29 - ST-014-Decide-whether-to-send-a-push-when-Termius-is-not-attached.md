---
id: HT-29
title: '[ST-014] Decide whether to send a push when Termius is not attached'
status: To Do
assignee: []
created_date: '2026-12-31T21:19:54Z'
labels:
  - P3
  - size-S
  - lane-plugin
  - needs-decision
milestone: m-4
dependencies:
  - HT-28
priority: low
type: spike
ordinal: 29000
workflow_history:
  - at: '2026-12-31T21:19:54Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Decide whether the plugin gets an opt-in push notification (ntfy or similar) for when no Termius client is attached, and record the decision.

## Why (user value)
There are no alerts while iOS has suspended Termius. OSC 7501 needs an open connection, and Termius has no plugin system or push API that we could find.

## Scope
Judge from daily use whether missed alerts are a real problem. If so, choose the service and the rules below, and file the implementation as its own task.

Starting point: OSC 7501 stays the main route. The hook that already runs sends a push only for `blocked` and `done`, and only when no Termius client is attached. Off by default. Only the status and the agent name are sent.

Open questions:
- An attached desktop client would block the push, because the plugin cannot tell Termius from other terminals. Idea, untested: a Termius startup snippet sets a marker variable before it starts `herdr`.
- Just after iOS suspends Termius, the connection can still look open and the alert is lost. Accept that, or always send both and get some alerts twice?
- Where the topic or token is stored. Anyone who knows the name of a public ntfy topic can read it.

## Out of scope
Implementation. A watcher or other background process. Changes to Herdr.

## Verification
The decision is recorded here, with what daily use showed. A yes also needs a decision record, because the README promises that the plugin opens no network connection and needs no account.

## Decisions
Raised by the human on 2026-12-31 as an idea, not a commitment. ADR-0003 (no background process). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The human decided yes or no, with the date and the reason
- [ ] #2 If yes: a decision record covers the service, when a push is sent, what is sent and where the secret is stored, and a task for the implementation exists
<!-- AC:END -->
