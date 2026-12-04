# Actor sheet & recording checklist — Phase 7 (60 calls)

**Lead:** Nikhil  
**Cast:** Nikhil + 2–4 volunteers  
**Cards:** `pub/roleplay/cards/RP-001.md` … `RP-060.md` (see `INDEX.md`)  
**Consent:** every participant signs `CONSENT.md` before recording

## Roles

| Role | Who | Notes |
|---|---|---|
| Clinic agent | Usually Nikhil or one volunteer who knows clinic flow | Calm, policy-aware; do not invent amounts/meds not on the card |
| Caller / patient / caregiver | Volunteers rotate | Varied accents and energy; stick to card facts |

Swap roles across cards so the same voice is not always the agent.

## Pre-session (once)

- [ ] Branch / folder ready: cards + this sheet + `RECORDING_GUIDE.md`
- [ ] Written consent collected for each volunteer
- [ ] Quiet room; phone or headset mic tested (30-second clap test)
- [ ] Decide capture mode (pick one and stick to it for the batch):
  - **A. Dual-device / stereo:** agent on left channel, caller on right (best for STT speaker map)
  - **B. Single mono file:** speakers alternate; say “Agent:” / “Caller:” only if needed for clarity — prefer natural turns with clear pauses
- [ ] Filename pattern: `RP-XXX_<agentInitials>_<callerInitials>.wav` (or `.m4a` to convert later)
- [ ] Sample rate target: 16 kHz mono **or** stereo 16 kHz (document what you used)

## Per-call checklist (×60)

For each card ID:

1. [ ] Read card silently (intent, facts, how it should end)
2. [ ] Agree who is Agent vs Caller
3. [ ] Start recorder → improvise 2–5 minutes (no reading a full script)
4. [ ] End when the card’s ending is reached (or a natural close)
5. [ ] Stop recorder; save with the filename pattern
6. [ ] Log row below (pass / retake)

## Assignment grid (fill in)

Aim for ~12 cards per intent already on the cards; spread volunteers so accents vary.

| Card | Intent | Diff | Agent | Caller | Accent notes | File | OK? |
|---|---|---|---|---|---|---|---|
| RP-001 | appointment_scheduling | easy | | | | | |
| RP-002 | appointment_scheduling | easy | | | | | |
| RP-003 | appointment_scheduling | easy | | | | | |
| RP-004 | appointment_scheduling | medium | | | | | |
| RP-005 | appointment_scheduling | medium | | | | | |
| RP-006 | appointment_scheduling | medium | | | | | |
| RP-007 | appointment_scheduling | hard | | | | | |
| RP-008 | appointment_scheduling | hard | | | | | |
| RP-009 | appointment_scheduling | hard | | | | | |
| RP-010 | appointment_scheduling | easy | | | | | |
| RP-011 | prescription_refill | easy | | | | | |
| RP-012 | prescription_refill | easy | | | | | |
| RP-013 | prescription_refill | easy | | | | | |
| RP-014 | prescription_refill | medium | | | | | |
| RP-015 | prescription_refill | medium | | | | | |
| RP-016 | prescription_refill | medium | | | | | |
| RP-017 | prescription_refill | hard | | | | | |
| RP-018 | prescription_refill | hard | | | | | |
| RP-019 | prescription_refill | hard | | | | | |
| RP-020 | prescription_refill | easy | | | | | |
| RP-021 | billing | easy | | | | | |
| RP-022 | billing | easy | | | | | |
| RP-023 | billing | easy | | | | | |
| RP-024 | billing | medium | | | | | |
| RP-025 | billing | medium | | | | | |
| RP-026 | billing | medium | | | | | |
| RP-027 | billing | hard | | | | | |
| RP-028 | billing | hard | | | | | |
| RP-029 | billing | hard | | | | | |
| RP-030 | billing | easy | | | | | |
| RP-031 | referral | easy | | | | | |
| RP-032 | referral | easy | | | | | |
| RP-033 | referral | easy | | | | | |
| RP-034 | referral | medium | | | | | |
| RP-035 | referral | medium | | | | | |
| RP-036 | referral | medium | | | | | |
| RP-037 | referral | hard | | | | | |
| RP-038 | referral | hard | | | | | |
| RP-039 | referral | hard | | | | | |
| RP-040 | referral | easy | | | | | |
| RP-041 | insurance | easy | | | | | |
| RP-042 | insurance | easy | | | | | |
| RP-043 | insurance | easy | | | | | |
| RP-044 | insurance | medium | | | | | |
| RP-045 | insurance | medium | | | | | |
| RP-046 | insurance | medium | | | | | |
| RP-047 | insurance | hard | | | | | |
| RP-048 | insurance | hard | | | | | |
| RP-049 | insurance | hard | | | | | |
| RP-050 | insurance | easy | | | | | |
| RP-051 | appointment_scheduling | medium | | | | | |
| RP-052 | appointment_scheduling | hard | | | | | |
| RP-053 | prescription_refill | medium | | | | | |
| RP-054 | prescription_refill | hard | | | | | |
| RP-055 | billing | medium | | | | | |
| RP-056 | billing | hard | | | | | |
| RP-057 | referral | medium | | | | | |
| RP-058 | referral | easy | | | | | |
| RP-059 | insurance | medium | | | | | |
| RP-060 | insurance | hard | | | | | |

## After all 60

- [ ] Audio files in one folder (e.g. `data/pub/roleplay_audio/` — not committed if large)
- [ ] **Wait for Nikhil confirmation that Phase 2 GPU work is done** before full Whisper large-v3 batch
- [ ] Run STT → `data/pub/roleplay_60.jsonl` (see README)
- [ ] Blind labels (Nikhil) — after transcripts exist
