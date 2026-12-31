# Vision

> Status: **reviewed by the human on 2026-12-29** (HT-1). This is the design intent;
> the authoritative plan is the board (`.ravdo/ravdo backlog board`). Written during the kickoff (`.ravdo/docs/process/kickoff.md`).

## Purpose

Let people who run coding agents inside Herdr see in Termius when an agent needs them. Today
Herdr sends nothing to Termius.

## Users and their jobs

Herdr users who connect from Termius on iPhone or iPad.

- Know that an agent is waiting for input, without opening each pane.
- Know that an agent has finished.

## Pillars

1. **Tell the truth.** A stale or wrong status is worse than none.
2. **Never disturb the terminal.** No garbled screen and no slowdown in Herdr.
3. **Install and forget.** One install command, one line in the shell startup, no
   account and no background process.

## Core loop or main journeys

1. Install the plugin on the host that runs Herdr.
2. Connect from Termius, attach to Herdr and start agents as usual.
3. An agent blocks or finishes; Termius shows it on the Connections screen.
4. Open the connection and answer.

## First usable slice

One status per connection that sums up the panes of every agent Herdr detects, in this order:
blocked, working, done, idle. It is correct within two seconds of a change, and again after a
reconnect. Only Claude and Codex are tested on a real device.

Released as a public, MIT-licensed plugin for `herdr plugin install`. Publishing waits for the
human's approval.

## Non-goals

- Push alerts while iOS has suspended Termius; they need a separate push service.
- Changing Herdr or Termius themselves, or replacing Herdr's agent detection.
- Answering agents from outside the terminal.
- Accounts, telemetry or paid services.
