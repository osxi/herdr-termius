# What does Claude Code report by itself?

Date: 2026-12-29. Task: HT-17. Claude Code 2.1.358, Linux.

## Why

Termius for iOS has a setting "Program Status Notifications", and the human has had notifications
from it before. (reported) Neither its changelog nor its help pages describe the setting. (read)
With this plugin none came when an agent finished; Herdr had reported `idle`. (observed)

## Method

Claude Code ran outside Herdr on a pseudo-terminal that answered its question `OSC 7501;?` the way a
supporting terminal does. Every report was recorded. (observed)

## Results

| Moment | Report |
| --- | --- |
| Start | `state=idle:app=claude-code` |
| Prompt sent | `state=working:app=claude-code` |
| Reply finished | `state=done:app=claude-code` |
| Permission needed | `state=blocked:app=claude-code:kind=permission:msg=...` |
| Permission refused | `state=idle:app=claude-code` |

- It reports `done` after every finished reply, whether or not anyone is looking.
- `msg` holds text such as the command that needs permission. This plugin never sends that.
- Inside Herdr, Claude Code gets no answer to its question. The Codex binary also contains OSC 7501
  code; it was not run.

Herdr reports `done` only when the agent's tab is not open or the terminal has lost focus; otherwise
a finished agent is `idle`. (observed in a lab Herdr)

## Still unknown

- What the notifications say, and whether they still arrive after a long time in the background.
  Both `done` and `blocked` do make Termius notify: the human got both on their device on
  2026-12-29, sent by this plugin.
- Whether a report sent again after a reconnect notifies again.
