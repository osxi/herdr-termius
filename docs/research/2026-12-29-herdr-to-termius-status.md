# How can agent status get from Herdr to Termius?

Date: 2026-12-29. Versions: Herdr 0.9.5, Termius for iOS 8.2.0 and later.

Evidence levels: **read** (source or vendor docs), **observed** (seen on the development host),
**reported** (told to us, not reproduced by us).

## Why nothing arrives today

- Herdr's `ui.toast.delivery = "terminal"` writes OSC 9 or OSC 99 only when it detects Ghostty,
  iTerm2, WezTerm or Kitty. For any other terminal it returns without writing or logging
  (`src/terminal_notify.rs`). Herdr's development branch has the same list. (read)
- Herdr 0.9.5 has no OSC 7501 code. Reports emitted in a pane are neither forwarded nor reflected
  in `agent_status`. (read, reported)
- Upstream commit 3e31b84 (2026-12-05, unreleased) reads OSC 7501 from panes to set agent status.
  It changes no client code, so it does not send status to the outer terminal. (read)

## What Termius accepts

- Termius for iOS 8.2.0 (2026-11-12) supports OSC 7501, the Program Status Protocol: the
  Connections screen shows working, waiting for input, done or failed, and progress. (read)
- Root records with `state=working:progress=40` and `state=blocked:kind=question`, written to the
  Herdr client's tty, show up in Termius. (reported)
- The changelog mentions no OSC 9 or OSC 777 notifications. A manual test of these alerts and of
  OSC 7501 was reported as not working, without saying which part failed. (reported, ambiguous)
- iOS usually stops Termius background activity within 20 to 30 seconds, so in-band signals cannot
  reach a phone that has been away longer. No push API for Termius was found. (read)
  Correction, 2026-12-29: on the human's device a notification still arrived after 2 minutes in
  another app, and the connection kept receiving data all that time. (observed, one test)
  With the phone locked, the connection closed within a minute, and a report sent 9 minutes later
  could not arrive. (observed, one test)
- Termius says that Live Activities keep sessions alive in the background, and that location tracking
  makes interruptions less likely. (read)
- With location tracking on, the human's Termius stayed connected overnight: the same SSH connection
  was still open after 7 hours and 33 minutes. (observed on 2026-12-30, one night) A
  notification after such a long time was not tested.
- Live Activities, with "More Frequent Updates", were on in these tests, in Termius 8.3.0. (reported)
  The connection on the locked phone closed all the same.
- Each case was tried once. The quick drop may have been a one-off with another cause, such as a
  network change, so this does not prove that location tracking made the difference.

## What a plugin can use

- `[[events]] on = "pane.agent_status_changed"` is an allowed hook. Statuses: idle, working,
  blocked, done, unknown. There is no error status. (read)
- Hook output is captured by the server, so printing a sequence does not reach the client. (read)
- `herdr pane list` returns `agent` and `agent_status` for each pane as JSON. (observed)
- The client is a separate process from `herdr server`, with its own tty owned by the same user;
  `ps -C herdr -o tty,args` finds it on Linux. (observed)
- No hook runs when a client attaches. Startup hooks explicitly do not. (read)
- The client seen here had `SSH_TTY` set and `TERM=xterm-256color`, with nothing naming the SSH
  app. Terminals must ignore OSC sequences they do not know. (observed, read)

## Unknown

- Whether Termius raises any alert when a record changes.
- Whether Termius shows several records (`id=...`) from one connection, or only one.
- How often a write lands inside one of Herdr's own escape sequences and garbles the screen.
- How to refresh status after a reconnect, since no hook runs on attach.
- How to match clients to named Herdr sessions, and process discovery on macOS (`ps -C` is Linux).

## Sources

- https://docs.termius.com/changelog/ios
- https://docs.termius.com/help-center/faq/how-can-i-keep-termius-sessions-alive-in-the-background-on-ios-ipados
- https://www.superlogical.com/rex/docs/build/program-status (OSC 7501, revision 0.4)
- https://herdr.dev/tui/docs/plugins/
- https://github.com/herdrdev/herdr (tag v0.9.5 and the development branch)
- https://github.com/herdrdev/herdr/commit/3e31b84e2a057b574f0a5fa95f36c33d65941123
- https://areweosc7501yet.com/
