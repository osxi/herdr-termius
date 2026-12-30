---
id: HT-14
title: '[RL-001] README, license and install guide'
status: Done
assignee:
  - '@ht14'
created_date: '2026-12-30T02:05:56Z'
updated_date: '2026-12-30T03:06:08Z'
field_updated_at:
  status: '2026-12-30T03:06:08.173Z'
  assignee: '2026-12-30T03:01:47.158Z'
  content: '2026-12-30T03:06:08.173Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-4
dependencies:
  - HT-10
priority: medium
type: docs
ordinal: 14000
workflow_history:
  - at: '2026-12-30T02:05:56Z'
    status: To Do
  - at: '2026-12-30T03:01:47Z'
    from: To Do
    status: In Progress
  - at: '2026-12-30T03:06:08Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A stranger can install, check and remove the plugin.

## Why (user value)
It is meant for all Herdr and Termius users, not only its author.

## Scope
`README.md` with requirements, install, uninstall, privacy and known limits; an MIT `LICENSE`; a `CHANGELOG.md`.

## Out of scope
Publishing; a website.

## Verification
Follow the README from a clean checkout; run `check`.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `LICENSE` is MIT and `CREDITS.md` is up to date
- [x] #2 The README states the minimum Herdr, Termius and Python versions
- [x] #3 It says plainly that there are no alerts while iOS has suspended Termius
- [x] #4 Following the README from a clean checkout gives a working plugin on Linux
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided by the human on 2026-12-29: the LICENSE copyright line is `Copyright (c) 2026 osxi`.

Contract:
- Files: README.md, LICENSE (MIT), CHANGELOG.md, CREDITS.md if needed. HT-12 runs in parallel and owns the manifest and code; do not change them.
- Versions: Herdr 0.9.5; Termius for iOS 8.2.0 (first with OSC 7501); Python 3.9 as `python3` on the PATH of the Herdr server; Linux. The manifest lists macOS, but nobody has run it on a Mac yet: say so.
- Install: `herdr plugin install osxi/herdr-termius` works only once the repository is public, which is not decided. Put a checkout with `herdr plugin link <directory>` first and mark the other as for after publication. No other setup. Nothing shows until an agent changes status once after linking; that also starts the watcher.
- Check: `herdr plugin log list --plugin herdr-termius`. A running watcher appears there as running; that is normal.
- Remove: `herdr plugin unlink herdr-termius` (linked) or `herdr plugin uninstall herdr-termius` (installed). The watcher ends within about 35 s.
- What it shows: one status per connection for the whole session, in the order blocked, working, done, idle; `clear` when no agents remain. The agent name appears only when one kind of agent holds that status.
- Privacy: only the status and the agent name go to the terminal; no network, no account, no telemetry; lock files only, without data.
- Known limits: the docstrings of main.py, watcher.py and clients.py, CDR-0001 and docs/product/vision.md (Non-goals) have them. Pick those a user would notice, first of all: no alerts while iOS has suspended Termius. After detaching from Herdr, an old status can stay until the connection closes.
- What Termius shows has not been confirmed on a device by this project (HT-5): do not claim it, and add no screenshots.
- CHANGELOG.md starts with `## Unreleased`; the rules are in .ravdo/docs/process/checks.md. No release date or version section yet.
- Plain, short sentences for someone who does not know this project. Link to docs/ for reasons instead of repeating them.

Launched ht14: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
README.md, MIT LICENSE (osxi) and CHANGELOG.md. Checked with check --full on the merge; the coordinator followed the README from a clean clone in lab Herdr 0.9.5 on Linux: link, first status, log, reconnect, unlink (watcher gone after 31 s) and linking again all matched the text. The test suite also passed on Python 3.9.25 before HT-12 was merged. Not verified: herdr plugin install (needs a public repository), macOS (HT-15), what Termius shows (HT-5).
<!-- SECTION:FINAL_SUMMARY:END -->
