---
id: decision-adr-3
title: 'ADR-0003: Report the status when a client attaches'
date: '2026-12-31'
status: accepted
---

# ADR-0003: Report the status when a client attaches

Status: accepted

**Context.** ADR-0002 restores the status after a reconnect with a watcher that looks for new clients
every second. On 2026-12-31 the human ruled out a background process, and also a change to Herdr
itself. Herdr 0.9.5 still runs no hook on attach. Evidence:
`docs/research/2026-12-31-status-before-attach.md`.

**Decision.** The terminal that attaches reports for itself. No process stays behind.

- `shell/herdr.sh` defines a shell function `herdr`. The user sources it once in the shell startup.
- For a command that attaches, it runs `attach.py before`. That takes the session's report lock, sends
  the current status to its own terminal, and becomes Herdr through `exec`.
- The lock closes on `exec`. A status hook therefore runs either before the report or when this
  process is already Herdr. A client that has no log yet is waited for, up to 0.2 s.
- After Herdr has ended, `attach.py after` clears the status.
- Whatever goes wrong, Herdr still starts, with its arguments, directory, environment and signals
  unchanged. Any other `herdr` command goes straight to Herdr.
- The watcher and its startup hook are removed. Status changes stay with the existing hook.

**Alternatives.**
- Keep the watcher: no setup, but a process that never ends.
- Report on focus changes too: no setup, but it repeats an unchanged status, which could repeat a
  notification, and it misses a reconnect until the user switches panes.
- A systemd path unit or Herdr's status bar timer: still watching, in another program.
- A report at login: wrong terminal state before Herdr starts, and misses a later attach.

**Consequences.** The status is there before Herdr draws, not up to a second later, and detaching
clears it. In exchange, one line of setup is needed. Without it, or when Herdr is started another way
(`command herdr`, a script, an SSH command that skips the shell startup), the status after a reconnect
is missing until an agent changes status. Attaching takes about 0.1 s longer. bash is tested; zsh is
not, because it was not available.

**Links.** HT-18. Supersedes ADR-0002. ADR-0001 (layers: `attach` takes the place of the
watcher), CDR-0001, CDR-0002.

**Acceptance.** Accepted by the human on 2026-12-31 when asked in the working session, with the setup
line and the untested parts stated. Implementation: HT-18; phone check: HT-13; macOS and zsh: HT-15.
