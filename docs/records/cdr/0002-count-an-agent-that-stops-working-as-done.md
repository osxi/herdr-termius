---
id: decision-cdr-2
title: 'CDR-0002: Count an agent that stops working as done'
date: '2026-12-29'
status: accepted
---

# CDR-0002: Count an agent that stops working as done

Status: accepted

**Context.** Herdr reports `idle` for an agent that finishes in the open tab, and `done` only when it
believes nobody is looking. On a phone that is wrong: the tab stays open while the user looks at
another screen. Claude Code by itself reports `done` after every finished reply. Evidence:
`docs/research/2026-12-29-what-claude-code-reports.md`.

**Decision.** An agent that goes from working to idle counts as done until it works again.

- An agent that was blocked and then becomes idle stays idle, as in Claude Code's own reports: the
  request was refused.
- When Herdr itself reports done, Herdr stays in charge: idle after that means it was seen.
- To know that an agent has worked, the plugin keeps the ids of such panes in one small file per
  session in `HERDR_PLUGIN_STATE_DIR`. ADR-0001 allowed state only for the reconnect; this is a second
  exception. The file holds no names, prompts or paths, and is ignored after a server restart.

**Alternatives.**
- Pass on what Herdr says: no state, but nothing tells the user that an agent has finished.
- Report every idle agent as done: no state, but wrong for one that has just started.

**Consequences.** Done can stay visible for work the user has already seen. An agent that the user
interrupts also counts as done.

**Links.** HT-17, ADR-0001; the notification itself is checked in HT-5.

**Acceptance.** Accepted by the human on 2026-12-29 when asked in the working session, after first
choosing to keep idle on the wrong information that Termius has no notifications. No new follow-up
tasks.
