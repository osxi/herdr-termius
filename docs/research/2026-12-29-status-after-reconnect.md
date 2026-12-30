# How to refresh status after a reconnect

Date: 2026-12-29. Task: HT-3. Herdr 0.9.5, Linux 6.1 x86_64, Python 3.11. All results are
**observed** unless marked. The setup is the separate Herdr described in
`2026-12-29-writing-to-the-client-tty.md`.

## Do any hooks fire on attach?

No. A test plugin logged the startup hook and all 22 event hooks Herdr allows. Attaching, attaching a
second client, detaching, dropping the connection, resizing and moving the terminal's focus out and
in ran **no hook at all**. Changing an agent's status ran `pane.agent_status_changed` within 10 ms.

The startup hook runs when the server starts. It does not run when a plugin is linked into a server
that is already running.

## Options

| | Watcher | Another hook on attach | Line in the shell startup |
| --- | --- | --- | --- |
| Correct after a reconnect | Yes, 78 of 78 attaches | Never; no such hook | Only at login; not when Herdr is attached later from the same shell |
| Delay | See below | No report | 11 to 13 ms added to each login |
| Processes left behind | None, one interval after the server | None | None |
| Setup | None | None | The user edits a shell file |
| Named sessions | Can match each client | - | Cannot know which one will be attached |

The shell line was measured only as the cost of `herdr pane list` plus starting Python; the rest of
that column is reasoning.

## Watcher details

One foreground process per server. It looks for new Herdr clients at a fixed interval, sends each the
current status, and exits when its parent changes.

| Interval | Attaches | Reported | Median delay | Longest delay |
| --- | --- | --- | --- | --- |
| 0.5 s | 16 | 16 | 0.22 s | 0.47 s |
| 1.0 s | 16 | 16 | 0.86 s | 1.01 s |
| 2.0 s | 16 | 16 | 1.19 s | 2.01 s |

Attaches came at random times. Thirty earlier attaches at a regular pace were all reported too, but
their delays are left out: the pace matched the interval and made them look shorter.

- **Stopping:** gone within one interval after `herdr server stop`, and also after the server was
  killed with SIGKILL.
- **Starting:** the startup hook misses a server that was already running at install. Starting the
  same program from `pane.agent_status_changed` works too; a file lock keeps it to one.
- **Safety:** all 48 reports sent while a client was still starting landed outside its sequences, and
  the client never sent a full reset, which would erase the status.
- **Cost:** 0.15 s of processor time in roughly 30 s at a 1 s interval, with 16 attaches.

Herdr's documentation calls startup hooks one-shot commands, not supervised daemons, and says
detached processes must stop before their parent command exits. The watcher is not detached: it is
the command, and `herdr plugin log` shows it as running. It uses one of the 32 plugin commands Herdr
runs at once. (read)

## Still unknown

- Whether the watcher stops when the plugin is disabled or unlinked; nothing tells it.
- Live handoff to a new server version. Startup hooks run again there (read), not tested.
- macOS: the test watcher used `/proc`, which macOS does not have.
