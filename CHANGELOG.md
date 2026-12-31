# Changelog

## Unreleased

- No warning in the plugin log for a Herdr client that ends while the plugin looks at it.

## 0.1.0 - 2026-12-31

A preview, tested on Linux with Herdr 0.9.5 and with Termius 8.3 on one phone.

- Sends the combined status of a Herdr session's agents to Termius (OSC 7501).
- Sends it when you attach through the shell function, for example after a reconnect, and clears it
  when you detach. No background process. Works in bash and zsh.
- Reports `done` when an agent stops working, also in the Herdr tab that is open.
- Announces a finished agent while others still work, with a `done` followed at once by `working`.
- Clears the status when agents, panes, tabs or workspaces go away.
- Runs on Linux only for now; macOS was never tested.
- Adds the README and the MIT license.
