---
id: decision-cdr-3
title: 'CDR-0003: Announce a finish with done and working together'
date: '2026-12-31'
status: accepted
---

# CDR-0003: Announce a finish with done and working together

Status: accepted

**Context.** Working outranks done in the combined status. When one agent finishes while another
works, the status therefore stayed the same and Termius did not notify. On 2026-12-31 the human chose
to send done and then working again. On their phone, with Safari in front, Termius notified for a done
that stayed, for one of 0.5 seconds (2 of 2), and when working followed at once (2 of 2). Evidence:
the notes of HT-19 and HT-5.

**Decision.** When the combined status is working and an agent has just finished, a hook sends the
done report and the working report as one string in one write, without a pause.

- The done report names the finished agent, or none when different kinds finished together.
- Just finished means that the last hook saw the agent working, or that this hook reports its start.
  For that, the state file of CDR-0002 also holds the ids of the panes that work.
- While an agent is blocked, only blocked is sent.
- A report on attach never announces a finish, and leaves it for the next hook.

**Alternatives.**
- A pause between the two reports: not needed, and it uses up the hook's one second.
- Done ranked above working: simple, but hides that agents still work.
- A second record with its own id for the finished agent: allowed by the protocol, not tried, because
  the short done worked.

**Consequences.** The last status sent is always the true one. It relies on Termius notifying for a
done that lasts no time; its documentation does not promise that, and another version may differ. A
finish goes without a notification while another agent is blocked. A hook that runs very late can
announce one finish twice.

**Links.** HT-19 (implementation), HT-5 (phone tests), CDR-0001 (the write), CDR-0002 (done), ADR-0003.

**Acceptance.** Accepted by the human on 2026-12-31 when asked in the working session, with the limits
above stated, on the condition that the notification appears on the phone. They reported in the same
answer that it did: a Done banner when one of two agents finished. Recorded in HT-19.
