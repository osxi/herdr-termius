# herdr-termius

A [Herdr](https://herdr.dev) plugin that sends the status of your coding agents to
[Termius](https://termius.com) on iPhone or iPad. It is meant to let you see when an agent waits for
you or has finished, without opening each pane.

The plugin sends the status with OSC 7501, a terminal sequence for program status. On a real device,
the Connections screen in Termius showed "Working" while an agent worked, and notifications
appeared when it finished and when it was waiting for an answer.

For notifications, turn on "Program Status Notifications" in Termius.

**There are no alerts while iOS has suspended Termius.** The plugin writes to your open connection, so
it cannot reach your phone when Termius no longer runs; it is not a push notification service. How
long iOS lets Termius run varies. In one test a notification still arrived after 2 minutes in another
app. In another, with the phone locked, the connection closed within a minute and none arrived.

If your connection drops, try [location tracking][location] in Termius. With it, one connection stayed
open overnight, for more than 7 hours. It gives Termius access to your location and may use more
battery. Termius also suggests [Live Activities][live], which was on in all these tests.

Each of these was tried only once, on one phone with Termius 8.3.0. The quick drop may have been a
one-off, so these results do not prove that location tracking made the difference.

[live]: https://termius.com/blog/8-tips-for-using-ai-agents-on-mobile-in-termius
[location]: https://docs.termius.com/help-center/faq/how-can-i-keep-termius-sessions-alive-in-the-background-on-ios-ipados

## Requirements

On the host that runs Herdr:

- Linux. macOS is not supported yet: nobody has run the plugin on a Mac.
- Herdr 0.9.5 or later.
- Python 3.9 or later, available as `python3` on the `PATH` of the Herdr server. There are no other
  packages to install.

On your phone or tablet:

- Termius for iOS 8.2.0 or later. It is the first version with OSC 7501.

## Install

Get a checkout of this repository on the Herdr host and keep it: Herdr runs the plugin from that
directory. Then link it:

```sh
herdr plugin link /path/to/herdr-termius
```

After the repository is published, this will work too. It does not work yet:

```sh
herdr plugin install osxi/herdr-termius
```

Then add this line to `~/.bashrc` on the host, or to `~/.zshrc` if you use zsh, and log in again:

```sh
. /path/to/herdr-termius/shell/herdr.sh
```

It makes `herdr` send the current status before it attaches, so Termius has it after every reconnect,
and clear it when you detach. Herdr itself starts as usual. Without this line, Termius shows nothing
after a reconnect until an agent changes status. Tested with bash, and with zsh 5.9 on Linux.

## Check that it works

1. Connect from Termius and attach to Herdr.
2. Start an agent and give it something to do.
3. Look at the plugin log on the host:

```sh
herdr plugin log list --plugin herdr-termius
```

Commands should have succeeded. If something went wrong, the entry says why. Problems while attaching
are printed in your shell instead.

The log shows that the plugin ran. It does not show what Termius displays.

## What is sent

Each connection gets one status for the whole Herdr session. If agents differ, the first one in
this list wins:

| Status | Meaning |
| --- | --- |
| `blocked` | An agent waits for you. |
| `working` | An agent is working. |
| `done` | An agent has finished. |
| `idle` | An agent is doing nothing. |

When no agents remain, the plugin sends `clear`, which removes the status. The agent's name is sent
only when one kind of agent holds that status.

One exception lets you hear about a finished agent while others still work: the plugin sends `done`
and, at once after it, `working`. The `done` names the finished agent, or none when different kinds
finished together. While an agent is blocked, only `blocked` is sent. Attaching never sends this
extra `done`. Termius 8.3 notified for it in a test on one phone, with Safari in front.

## Privacy

- Only the status and the agent's name go to your terminal. Prompts, paths and titles are never
  sent. A `blocked` status is always marked as a question.
- The plugin reads Herdr's pane list, and looks at the processes on the host to find your Herdr
  clients. It writes only to terminals of your own Herdr clients in the same session.
- It opens no network connection, needs no account and has no telemetry.
- In its Herdr state directory it keeps empty lock files and one small file per session with the ids
  of panes whose agent has worked or is working. Nothing else is stored.

## Known limitations

- No alerts while iOS has suspended Termius (see above).
- The status on attach and detach needs the line in your shell startup, and `herdr` typed in that
  shell. A script or `command herdr` skips it. An old status can then stay until the connection
  closes.
- `done` can stay until the agent works again, even if you have already seen the result. An agent
  that you interrupt also counts as done.
- While another agent works, a finish can go without a notification: when an agent is blocked at
  that moment, or when the plugin did not see the finished agent working. A status hook that runs
  very late can announce one finish twice.
- The short `done` before `working` relies on how Termius behaves today; another version may not
  notify for it.
- Herdr does not say why an agent is blocked, so a permission request is reported as a question.
- A status can get lost on a slow connection with much output. The next status change corrects it.
- If your phone stops reading in the middle of a report, the screen could show garbled text.
- Clients started with `herdr --remote`, `herdr terminal attach` or `herdr agent attach` get no
  status. Neither do clients started with options other than `--session` and `--handoff`, or
  setups with a custom socket path.
- No macOS yet. The code has a part for it, using `ps` and `lsof`, but that was never run on a Mac.

The reasons are in [docs/records](docs/records/README.md) and [docs/research](docs/research).

## Remove

If you linked a checkout:

```sh
herdr plugin unlink herdr-termius
```

If you installed it with `herdr plugin install`:

```sh
herdr plugin uninstall herdr-termius
```

Remove the line from `~/.bashrc` or `~/.zshrc` too. A status that Termius already has can stay until the connection
closes.

## Update a linked checkout

Unlink the plugin, update the checkout, and link it again.

## License

[MIT](LICENSE)
