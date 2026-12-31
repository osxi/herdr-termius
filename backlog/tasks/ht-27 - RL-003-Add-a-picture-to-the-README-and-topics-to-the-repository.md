---
id: HT-27
title: '[RL-003] Add a picture to the README and topics to the repository'
status: To Do
assignee: []
created_date: '2026-12-31T20:01:43Z'
updated_date: '2026-12-31T20:32:54Z'
field_updated_at:
  labels: '2026-12-31T20:04:18.588Z'
  content: '2026-12-31T20:32:54.460Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-4
dependencies: []
priority: medium
type: docs
ordinal: 27000
workflow_history:
  - at: '2026-12-31T20:01:43Z'
    status: To Do
  - at: '2026-12-31T20:04:18Z'
    checked: {ac: [1, 4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A visitor sees at once what the plugin does, and people can find it by topic.

## Why (user value)
The README describes a notification that nobody can picture, and the repository has no topics.

## Question
- [x] The project rules forbid committing screenshots. Allow this one, made with synthetic data?
- [x] Which topics? Proposed: herdr, termius, ios, terminal, coding-agents, claude-code, codex.

## Scope
One picture of a Termius notification or of the Connections screen, near the top of the README with a text alternative. Only the human can take it, on their phone, with a made-up host name and nothing else private in view, such as other connections, notifications or the carrier. Remove its metadata. If allowed, write the exception under Project rules in `AGENTS.md`. Set the topics on GitHub.

## Out of scope
A website, a video, announcing the plugin.

## Verification
Look at the picture at full size and read its metadata before committing. See the README on GitHub in light and dark mode.

## Decisions
HT-23.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The human's answers on the screenshot rule and the topics are recorded here
- [ ] #2 The README shows the picture with a text alternative, and the picture holds no private data or metadata
- [ ] #3 The exception to the screenshot rule is written in AGENTS.md
- [x] #4 The topics are set on GitHub
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided by the human on 2026-12-31: one screenshot is allowed as an exception to the rule, made with synthetic data, and all seven proposed topics. The topics are set on GitHub since then.

Still to do: the exception in AGENTS.md, and the picture. The human takes it on their phone with a made-up host name and hands it over outside the repository; the coordinator checks it and its metadata before committing.

Decided by the human on 2026-12-31: the picture shows the notification, not the Connections screen.
<!-- SECTION:NOTES:END -->
