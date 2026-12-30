---
id: decision-cdr-1
title: 'CDR-0001: Keep the direct write to the client tty'
date: '2026-12-29'
status: accepted
---

# CDR-0001: Keep the direct write to the client tty

Status: accepted

**Context.** ADR-0001 writes reports straight to the Herdr client's tty and left open how often that
garbles the screen. The spike sent 65,604 reports during heavy output; 56,760 arrived and none landed
inside another sequence. Evidence: `docs/research/2026-12-29-writing-to-the-client-tty.md`.

Two things did show up. On a slow, busy connection most single attempts are refused, because Herdr
is in the middle of a write. And a write to an almost full terminal can be cut short, which would
leave an escape sequence open.

**Decision.** Keep the direct write from ADR-0001; do not build the wrapper.

- One non-blocking `write` holds the whole report.
- If it is refused, try again for up to 100 ms, then give up and log it.
- If it is cut short, send only the missing rest, within the same limit. This is the one exception
  to a single write.

**Alternatives.**
- One attempt without retry: simplest, but loses most reports on a slow, busy connection.
- A blocking write: never cut short, but could hang on a dead connection.
- The wrapper from ADR-0001: full control, but changes how people start Herdr, for a problem that did
  not appear.

**Consequences.** A report can still be lost while a slow connection is flooded with output; the next
status change corrects it. A phone that stops reading exactly during a short write could still see
garbled text. macOS is untested and may let two writes interleave: HT-15 has to check it, and a
problem there reopens this decision for macOS.

**Links.** HT-4 (spike), HT-9 (writer), HT-15 (macOS), ADR-0001.

**Acceptance.** Accepted by the human on 2026-12-29 when asked in the working session, with the
risks above stated. Implementation: HT-9; macOS check: HT-15. No new follow-up tasks.
