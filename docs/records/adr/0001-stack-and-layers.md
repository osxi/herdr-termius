---
id: decision-adr-1
title: 'ADR-0001: Stack and layers'
date: '2026-12-29'
status: accepted
---

# ADR-0001: Stack and layers

Status: accepted

**Context.** Herdr sends nothing to Termius, but Termius for iOS shows OSC 7501 status written to
the Herdr client's tty. Evidence and unknowns:
`docs/research/2026-12-29-herdr-to-termius-status.md`. Plugin hooks run without that tty, and no
hook runs when a client attaches.

**Decision.** A Herdr plugin in Python 3 (3.9 or later), standard library only, for Linux and macOS
hosts. The hook `pane.agent_status_changed` runs a short command that sends a full summary, not
only the change, so a missed event corrects itself at the next one.

Layers, where each may import only from the ones above it:

1. `status`: pure logic. Sums up pane statuses into one (blocked, working, done, idle) and leaves
   out unknown.
2. `osc7501`: pure encoding, with the limits from the specification.
3. `herdr` and `clients`: adapters. Read panes through `HERDR_BIN_PATH`; find this user's Herdr
   client ttys and their session.
4. `writer`: opens a tty without blocking and without taking control of it, and sends each report
   in a single write.
5. `main`: the hook entry point. Always exits quickly; failures go to the plugin log.

Rules: write only to ttys of Herdr clients owned by the same user and attached to the same session.
Send status and agent name only, never prompts, paths or titles. Store no state unless the
reconnect spike needs it; then only in `HERDR_PLUGIN_STATE_DIR`.

Checks: `unittest` with a pseudo-terminal and a fake `herdr`; a human check on a real device.

**Alternatives.**
- Shell script: no Python needed, but parsing JSON safely would need `jq`.
- Go or Rust binary: no runtime needed, but install then needs a toolchain or published binaries.
- Wrapper that runs Herdr inside its own pseudo-terminal: could place reports safely between
  Herdr's writes, but changes how people start Herdr. Fallback if garbling proves real.
- Adding forwarding to Herdr itself: the best long-term home, but depends on its maintainer.
- OSC 9 or OSC 777 alerts: no evidence that Termius supports them.
- Separate push service: works with a locked phone, but adds an account or a third party.

**Consequences.** Small and quick to install. macOS users may have to install Python 3. Writing to
another program's tty can garble the screen if it lands inside one of Herdr's sequences; a single
write lowers the risk but does not remove it. Status after a reconnect needs its own solution. If
Herdr starts forwarding status itself, this plugin should be retired.

**Links.** HT-1; risks: HT-3 (reconnect), HT-4 (garbling); implementation: HT-2, HT-6 to HT-12.

**Acceptance.** Accepted by the human on 2026-12-29 during the kickoff interview (HT-1), knowing the
reconnect and garbling risks are still open. Follow-ups are on the board under "First usable slice".
