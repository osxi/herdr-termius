---
id: HT-25
title: '[EN-005] Run lint and tests on GitHub for every push and pull request'
status: Done
assignee:
  - '@ht25'
created_date: '2026-12-31T20:01:42Z'
updated_date: '2026-12-31T20:25:18Z'
field_updated_at:
  status: '2026-12-31T20:25:18.186Z'
  assignee: '2026-12-31T20:13:17.659Z'
  content: '2026-12-31T20:25:18.186Z'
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
  - at: '2026-12-31T20:25:18Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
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
- [x] #1 Lint, format check and tests run for pushes to master and for pull requests
- [x] #2 The tests run on Python 3.9 and on a current version, and the zsh tests are not skipped
- [x] #3 The workflow has read-only permissions, uses no secrets and pins its actions to a commit
- [x] #4 A run on GitHub passed, and one with a deliberately failing test failed
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the human on 2026-12-31: one worker each for HT-24 and HT-25 (Claude, Sonnet, medium), at the same time. The coordinator launches, reviews and merges them. Every push needs a new approval.

Approved by the human later on 2026-12-31: a push of master after HT-24 and HT-25 are merged, one at the end of the work, and at most three more if the run on GitHub fails and needs a fix. Also a temporary branch with a deliberately failing test and a draft pull request to show a red run; close it unmerged and delete the branch afterwards.

Launched ht25: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
GitHub Actions runs lint, the format check and the tests for every push to master and every pull request, on Ubuntu 24.04 with Python 3.9 and 3.15 and with zsh. Read-only permissions, no secrets, actions pinned to commits.

Merge commit 43d9c2d. Seen on GitHub: run 53032818559 for master (667a570) passed; pull request 1 with a deliberately failing test turned red on both Python versions, and was closed unmerged with its branch deleted. The skipped tests are the live ones, plus on 3.9 those that need a newer Python; no zsh test was skipped.

The first run on master failed for a real reason: the zshrc of Ubuntu asked about insecure completion directories, which swallowed the first key typed in the startup test. Reproduced in a container and fixed in the test (667a570); the plugin was not at fault.

Ubuntu stays at 24.04 because Python 3.9 is not offered for 26.04.
<!-- SECTION:FINAL_SUMMARY:END -->
