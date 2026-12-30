# Charter

herdr-termius shows Herdr agent status in Termius on iOS and iPadOS. When goals conflict, the
higher priority wins. Reviewed by the human on 2026-12-29 (HT-1).

Priorities (most important first):
1. Safety of the user's terminal and session: no garbled output, no blocked Herdr, no private data
   leaving the host.
2. Correct status: missing is better than wrong.
3. Simple install: no toolchain, account or manual configuration.
4. Speed of updates.
5. Breadth: more agents, terminals and platforms.

Working agreements:
- Vertical slices with user-visible outcomes; each is a board task with acceptance criteria.
- `.ravdo/ravdo check` is green before every commit and after every merge.
- Ask a human before anything external (push, publish, paid services), destructive, or needing
  credentials. Everything local and reversible: just do it and record it.
- Report real results. Say what was not verified.
- What Termius shows is only verified on a real device. Tests prove the bytes sent; a human check
  proves the result.
