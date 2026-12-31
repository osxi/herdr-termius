# Does a status sent before Herdr starts survive?

Date: 2026-12-31. Task: HT-18. Herdr 0.9.5, Linux 6.1 x86_64, Python 3.11, in a separate Herdr
(`tools/herdr_lab.py`). All results are **observed** unless marked.

## Results

- In 20 of 20 attaches the right status reached the terminal before Herdr drew anything.
- After it, Herdr sent no full reset, no soft reset, no OSC 133 prompt mark and no other OSC 7501.
- By the specification only a full reset removes every record. Switching between the primary and the
  alternate screen does not. Working and blocked also end with the process or at the next prompt
  mark. (read, revision 0.4)
- A hook could find the new client within 4 ms after the report. Until then a client has no log, so
  the hook skipped it.
- 40 of 40 attaches showed the right last status when the status changed 0 to 0.3 s after the attach
  began. A copy without the lock passed this test too, because a hook needs longer than the gap to
  start. The lock is therefore covered by a direct test, which that copy fails.

## Still unknown

- What Termius shows. Nothing here ran on a phone (HT-13).
- macOS (HT-15) and zsh.
