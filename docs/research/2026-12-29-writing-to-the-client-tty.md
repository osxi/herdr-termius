# Does writing to the client's tty garble Herdr's screen?

Date: 2026-12-29. Task: HT-4. Herdr 0.9.5, Linux 6.1 x86_64, Python 3.11. All results are
**observed** unless marked.

## Setup

A separate Herdr with its own `XDG_*` directories and `HOME`, so no live session was involved. One
client ran on a pseudo-terminal whose other end recorded every byte. Three panes printed colored
text, box characters and emoji without pause. Another process opened the client's tty with
`O_WRONLY | O_NOCTTY | O_NONBLOCK`, sent one numbered OSC 7501 report in one `write`, and closed it.
A small parser then followed the recording and noted its state where each report began. Only the
ground state is safe; inside an escape sequence or a UTF-8 character counts as a split.

"Slow" limits how fast the recording end reads, to imitate a phone connection.

## Results

| Run | Reports tried | Arrived | Split another sequence | Refused (`EAGAIN`) |
| --- | --- | --- | --- | --- |
| Fast reader, every 5 ms, 15 s | 2,953 | 2,947 | 0 | 6 |
| Fast reader, every 0.5 ms, 30 s | 53,511 | 53,467 | 0 | 44 |
| 200 kB/s, 15 s | 2,952 | 35 | 0 | 2,917 |
| 20 kB/s, 15 s | 2,946 | 3 | 0 | 2,943 |
| 200 kB/s, window resized every 30 ms | 2,951 | 37 | 0 | 2,914 |
| 200 kB/s, each report retried for up to 1 s | 249 | 249 (191 within 100 ms) | 0 | 0 gave up |
| 20 kB/s with resizing, retried for up to 1 s | 42 | 22 (5 within 100 ms) | 0 | 20 gave up |

In total 65,604 reports were sent, 56,760 arrived and **none split another sequence**. With zero in
56,760, the real rate is below about 1 in 19,000 (95% confidence) under these conditions. Almost
all of that evidence comes from the fast reader; only 346 reports arrived on slow connections.

**Short writes.** Without Herdr, on a raw pseudo-terminal filled almost to the limit, 918 of 69,647
non-blocking writes of 24 to 60 bytes were cut short. None were with Herdr. A report cut short leaves
an escape sequence open, which can swallow what Herdr prints next, so the writer must handle it.

**Time.** No open, write and close took more than 0.5 ms.

## Why it works

- Herdr's client writes each frame with ordinary blocking writes. (read: `src/client/frame_output.rs`)
- Linux lets one `write` to a tty finish before another starts, so a report waits outside the
  frame, or is refused with `EAGAIN`. (from general knowledge of the kernel; it fits the results)

## Still unknown

- **macOS.** Nothing here ran on macOS, and its kernel may let two writes interleave. Check in HT-15.
- Frames with inline images, which Herdr sends in several writes.
- What a real phone connection does; the slow reader is only an imitation.
