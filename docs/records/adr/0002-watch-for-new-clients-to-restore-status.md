---
id: decision-adr-2
title: 'ADR-0002: Watch for new clients to restore status'
date: '2026-12-29'
status: superseded
---

# ADR-0002: Watch for new clients to restore status

Status: superseded by ADR-0003

**Context.** Phones reconnect often, and Termius shows nothing until an agent changes status. No Herdr
hook runs when a client attaches; the spike checked all of them. Evidence:
`docs/research/2026-12-29-status-after-reconnect.md`.

**Decision.** Run one small watcher per Herdr server. Every second it looks for new Herdr clients of
its own session and sends each the current combined status.

- It starts from the startup hook, and also from `pane.agent_status_changed`, so that a server that
  was already running at install gets one too. A file lock in `HERDR_PLUGIN_STATE_DIR`, one per
  session, keeps it to a single process.
- It runs in the foreground of its hook, never detached, and exits when the server goes away.
- It also exits when the plugin is disabled, unlinked or removed.
- The short status hook stays a separate command, so live updates do not depend on the watcher.

**Alternatives.**
- Another hook that fires on attach: there is none in Herdr 0.9.5.
- A line in the user's shell startup: no extra process, but needs manual setup, and misses a client
  attached later from the same shell or to another named session.
- Doing nothing: the status stays missing until the next change, which can take hours.
- Asking Herdr for an attach hook: the best long-term answer. If it arrives, it replaces the watcher.

**Consequences.** The status returns within about a second of attaching. In exchange, one Python
process stays running next to each Herdr server and uses one of its 32 plugin command slots.
Herdr's documentation describes startup hooks as one-shot commands, so a later version could limit
this. An updated plugin keeps its old watcher until the server restarts. On macOS the watcher needs
another way to list clients (HT-8), and starting `ps` every second may cost more.

**Links.** HT-3 (spike), HT-8 (finding clients), HT-11 (implementation), ADR-0001.

**Acceptance.** Accepted by the human on 2026-12-29 when asked in the working session, with the
risks above stated. Implementation: HT-11. No new follow-up tasks.
