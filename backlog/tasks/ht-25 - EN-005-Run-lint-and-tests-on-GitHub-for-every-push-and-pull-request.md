---
id: HT-25
title: '[EN-005] Run lint and tests on GitHub for every push and pull request'
status: In Progress
assignee:
  - '@ht25'
created_date: '2026-12-31T20:01:42Z'
updated_date: '2026-12-31T20:13:17Z'
field_updated_at:
  content: '2026-12-31T20:13:17.659Z'
  status: '2026-12-31T20:13:17.659Z'
  assignee: '2026-12-31T20:13:17.659Z'
labels:
  - P2
  - size-S
  - lane-plugin
milestone: m-1
dependencies: []
priority: medium
type: chore
ordinal: 25000
workflow_history:
  - at: '2026-12-31T20:01:42Z'
    status: To Do
  - at: '2026-12-31T20:13:17Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
GitHub shows for every push and pull request whether lint and tests pass.

## Why (user value)
The repository is public since 0.1.0, and nothing checks a change from somebody else.

## Scope
One GitHub Actions workflow on Linux: lint and format check, and the tests on Python 3.9 and on a current Python, with bash and zsh. ravdo itself needs Python 3.11, so the run on 3.9 calls `unittest` directly, as `tools/other_versions.py` does. Read-only permissions, no secrets, actions pinned to a commit.

## Out of scope
macOS, live tests with a real Herdr, publishing releases from CI.

## Verification
The workflow can only be seen running after a push, which needs the human's approval. Show there that a deliberately failing test turns it red.

## Decisions
ADR-0001.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Lint, format check and tests run for pushes to master and for pull requests
- [ ] #2 The tests run on Python 3.9 and on a current version, and the zsh tests are not skipped
- [ ] #3 The workflow has read-only permissions, uses no secrets and pins its actions to a commit
- [ ] #4 A run on GitHub passed, and one with a deliberately failing test failed
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-31: one worker each for HT-24 and HT-25 (Claude, Sonnet, medium), at the same time. The coordinator launches, reviews and merges them. Every push needs a new approval.

Approved by the human later on 2026-12-31: a push of master after HT-24 and HT-25 are merged, one at the end of the work, and at most three more if the run on GitHub fails and needs a fix. Also a temporary branch with a deliberately failing test and a draft pull request to show a red run; close it unmerged and delete the branch afterwards.

Launched ht25: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
