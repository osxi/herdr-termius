---
id: HT-23
title: '[RL-002] Publish 0.1.0 as a preview'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-31T19:11:57Z'
updated_date: '2026-12-31T19:30:11Z'
field_updated_at:
  status: '2026-12-31T19:30:11.147Z'
  assignee: '2026-12-31T19:18:50.345Z'
  content: '2026-12-31T19:30:11.147Z'
  labels: '2026-12-31T19:30:11.147Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-4
dependencies: []
priority: medium
type: chore
ordinal: 23000
workflow_history:
  - at: '2026-12-31T19:11:57Z'
    status: To Do
  - at: '2026-12-31T19:18:50Z'
    from: To Do
    status: In Progress
    checked: {ac: [1]}
  - at: '2026-12-31T19:22:01Z'
    checked: {ac: [2]}
  - at: '2026-12-31T19:29:03Z'
    checked: {ac: [3]}
  - at: '2026-12-31T19:30:11Z'
    from: In Progress
    status: Done
    checked: {ac: [4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Anybody can install version 0.1.0 with `herdr plugin install osxi/herdr-termius`, marked as a preview.

## Why (user value)
Today the plugin runs only from a private checkout.

## Question
- [ ] Making the repository public: ask the human right before that step. On 2026-12-31 they chose to prepare a preview, not to publish yet.

## Scope
Prepare first, publish only after the yes:
1. Read the whole repository and its history for anything private; the board and research notes become public too.
2. Date the changelog section as 0.1.0 and call it a preview in the README, with what was tested: Linux, Herdr 0.9.5, Termius 8.3 on one phone.
3. Make the README install steps right for `herdr plugin install`, also the path in the shell startup line, since Herdr then chooses the directory.
4. After the yes: push, make the repository public, tag v0.1.0, create a GitHub pre-release.
5. Install it from GitHub into an isolated Herdr and check one status change and one attach.

## Out of scope
macOS (dropped for 0.1.0 in HT-15). Announcing it anywhere.

## Verification
`check --full` on the release commit, and step 5.

## Decisions
ADR-0001, ADR-0003, CDR-0001 to CDR-0003, HT-16.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The history was read for private data and the result is recorded
- [x] #2 The README install steps were followed literally in an isolated Herdr and work
- [x] #3 The human approved making the repository public, with the date
- [x] #4 The tag and the GitHub pre-release exist, and an install from GitHub works
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Private data review, 2026-12-31: the coordinator read the current files, the commit messages and the lines that exist only in older versions, and searched all 264 file versions of 62 commits for personal data and credentials. Nothing has to be removed: no email addresses except the noreply one of Claude, no home paths, host names, IP addresses, tokens or keys; reports/ and telemetry/ were never committed. GitHub has only master, without forced pushes, tags, issues or pull requests.

The human accepted on 2026-12-31 that these become public: the first name of the commit author, the commit times with their time zone, the notes about the phone tests, and the board with its decisions and worker contracts. The history stays as it is.

The GitHub description was TODO; it now says what the plugin does.

README, 2026-12-31, branch feat/ht-23-preview: herdr plugin install puts the plugin in a directory with a generated name, and herdr plugin update moves it to a new one (observed in Herdr 0.9.5). A fixed path in the shell startup would therefore break after an update, so the line now asks Herdr for the directory at login. It works for a linked checkout too. The README was followed in an isolated Herdr, with git redirecting the GitHub address to a local clone: install, status change, attach, detach, update, attach from the new directory, uninstall, and a quiet login afterwards. The suite also passed on Python 3.9 and zsh in Docker. Still open: the approval to make the repository public, the tag, the pre-release and an install from GitHub itself. If the release is not on 2026-12-31, change the date in the changelog.

Approved by the human on 2026-12-31: make osxi/herdr-termius public, then publish the tag v0.1.0 and a pre-release if an install from GitHub works. The repository is public since 2026-12-31. Commit 16f59a8 was then installed from GitHub without credentials into an isolated Herdr 0.9.5: a status change, an attach, a detach and the removal worked. The tag goes on the commit that adds this note.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
0.1.0 is public as a preview since 2026-12-31: repository osxi/herdr-termius, tag v0.1.0 on commit b2cf02a and a GitHub pre-release. Installed from GitHub without credentials into an isolated Herdr 0.9.5: status change, attach, detach and removal worked. check --full passed on the release commit. The shell startup line now asks Herdr for the plugin's directory, because an update moves it. Not verified: other phones, other Termius versions and a day of use (HT-13).
<!-- SECTION:FINAL_SUMMARY:END -->
