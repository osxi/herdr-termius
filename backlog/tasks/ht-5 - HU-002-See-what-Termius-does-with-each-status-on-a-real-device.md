---
id: HT-5
title: '[HU-002] See what Termius does with each status on a real device'
status: Done
assignee: []
created_date: '2026-12-30T02:05:52Z'
updated_date: '2026-12-31T19:11:57Z'
field_updated_at:
  content: '2026-12-31T19:11:57.192Z'
  status: '2026-12-31T19:11:57.192Z'
labels:
  - P0
  - size-S
  - lane-human
milestone: m-3
dependencies: []
priority: high
type: human
ordinal: 5000
workflow_history:
  - at: '2026-12-30T02:05:52Z'
    status: To Do
  - at: '2026-12-31T19:11:57Z'
    from: To Do
    status: Done
    checked: {ac: [2]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Know how Termius on iPhone or iPad presents each status.

## Why (user value)
Only a real device can show whether the approach is useful.

## Scope
Send OSC 7501 test reports from a plain SSH shell (not inside Herdr) for working, blocked, done and idle, then two records with different ids. The coordinator supplies the commands.

## Out of scope
Plugin code.

## Verification
Write down what the Connections screen showed, whether iOS raised any alert, and the Termius version. Do not commit screenshots.

## Decisions
ADR-0001 (`docs/records/adr/0001-stack-and-layers.md`). Evidence: `docs/research/2026-12-29-herdr-to-termius-status.md`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The result for each of the four statuses is recorded in this task
- [x] #2 It is recorded whether an alert, sound or badge appeared when the status became blocked
- [ ] #3 It is recorded whether two records from one connection both show
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Commands, from a plain SSH shell in Termius (not inside Herdr). After each one, open the Connections screen within 60 seconds:

    printf '\e]7501;state=working:app=claude\e\\'; sleep 60
    printf '\e]7501;state=blocked:kind=question:app=claude\e\\'; sleep 60
    printf '\e]7501;state=done:app=claude\e\\'; sleep 60
    printf '\e]7501;state=idle:app=claude\e\\'; sleep 60

Two records:

    printf '\e]7501;state=working:id=a:app=claude\e\\\e]7501;state=blocked:kind=question:id=b:app=codex\e\\'; sleep 60

Alert check: run this, then go to the Home Screen within 10 seconds:

    sleep 10; printf '\e]7501;state=blocked:kind=question:app=claude\e\\'; sleep 60

Clean up: printf '\e]7501;state=clear\e\\'

Partly observed by the human on 2026-12-29, on their own device with the plugin linked in their Herdr: the Connections screen showed "Working" while an agent worked, and no longer when it finished. The coordinator recorded what Herdr reported at that moment: `idle`, not `done`, because the agent finished in the tab that was open. No alert appeared when it finished; the human had expected a push notification. Still open: how blocked and done look, whether blocked raises an alert, two records, and the Termius version.

Correction, 2026-12-29: Termius has a setting "Program Status Notifications", which the human has enabled and has had notifications from before, outside this plugin. Since HT-17 a finished agent is reported as done. To check: does a notification appear for done and for blocked, with Termius open and in the background, and does a reconnect repeat it?

Observed by the human on 2026-12-29: a push notification appeared on their device when an agent finished (state=done, app=claude, sent by the plugin after HT-17), with "Program Status Notifications" enabled. Still open: a notification for blocked, how blocked and idle look, two records, whether a reconnect repeats a notification, and the Termius version.

Observed by the human on 2026-12-29: a notification also appeared for blocked (state=blocked, kind=question, app=claude), caused by a real question from Claude Code in Herdr; Herdr reported blocked at the same time. Still open: how blocked and idle look on the Connections screen, two records, whether a reconnect repeats a notification, longer times in the background, and the Termius version.

Observed by the human on 2026-12-29: with Termius in the background for 2 minutes, a notification for blocked still appeared right away. The recording shows the only SSH connection kept acknowledging data throughout. An earlier 90-second try was disturbed and does not count. The limit of 20 to 30 seconds is therefore wrong for this device. Still open: longer times, a locked phone.

Observed on 2026-12-29: test with the phone locked for 10 minutes. The only SSH connection closed 57 seconds after the wait began, and the human saw that Termius had disconnected; no notification. Next to try: the same test with Live Activities enabled in Termius, then with location tracking.

Observed on 2026-12-30: with location tracking on in Termius, the connection stayed open overnight; on the host the same SSH connection was 7 h 33 min old. Still open: a notification on the locked phone with location tracking on.

Reported by the human on 2026-12-30: Termius 8.3.0, with Live Activities and "More Frequent Updates" enabled. So the connection that closed on the locked phone closed in spite of Live Activities; location tracking made the difference.

Correction, 2026-12-30, pointed out by the human: the drop within a minute was seen only once and may have been a one-off. The note above that location tracking made the difference is not proven; that needs repeated locked-phone tests with the setting off and on.

Observed on 2026-12-31: statuses reach Termius but no notification appears. From a plain shell: none for done after 8 and after 30 seconds of work, none for blocked. From the plugin in Herdr: the human saw the status go from Working to Done, but no notification. So the plugin and the reports are not the cause. The notifications of 2026-12-29 came before location tracking was turned on for the overnight test, and none is on record since; whether that is the cause is not tested. The iOS changelog of Termius lists nothing newer than 8.3.0 and does not mention notifications.

Observed on 2026-12-31, later: after a restart of Termius, with location tracking on, a real done from the plugin in Herdr did notify, and the Connections screen said Done. So location tracking does not prevent notifications. Two things differed from the failed tries: the restart, and that the human switched to Safari instead of the Home Screen. Which one mattered is not known.

Likely explanation, suggested by the human on 2026-12-31: Termius notifies only while another app is in front. In the failed tries through Herdr the human watched the status change from Working to Done, so Termius was open. In the try that worked, Safari was in front. Whether Termius was open during the two failed script runs is not recorded. This replaces the suspicion about location tracking and the restart.

Confirmed on 2026-12-31 from a plain shell with Safari in front: a done that stays notifies after 8 seconds of work.

Closed by the human's decision on 2026-12-31; what was open moved to HT-13.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Working and Done show as text next to the connection. Done and blocked notify, very likely only while another app is in front. A done notifies even when working follows at once (HT-19). Criterion 2 is met. Criterion 1 is met only for working and done: blocked and idle on the Connections screen moved to HT-13, as did the question whether a reconnect repeats a notification. Criterion 3, two records from one connection, was not tested; the plugin sends only one.
<!-- SECTION:FINAL_SUMMARY:END -->
