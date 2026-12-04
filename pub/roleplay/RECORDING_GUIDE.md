# Recording guide — GECX role-play clinic calls

## Why acted calls

We need clinic-like phone audio that we own for evaluation. Scenario cards define **intent, facts, and ending** only — actors improvise the wording. This follows the spirit of acted clinical dialogue corpora such as **PriMock57** (mock primary-care consultations; ACL 2022): useful for methods work when real call audio is restricted, with clear disclosure that the data are role-played.

## Improvised wording (required)

- Do **not** copy or paraphrase transcripts from the GECX training set or CallCenterEN.
- Do **not** read a polished script. Glance at the card, then talk like a real phone call.
- Keep every name, DOB, medication, payer, and dollar amount aligned with the card. If it is not on the card, do not invent it.
- Filler, interruptions, mild frustration, and accents are welcome — that is the point.

## Varied accents & delivery

- Rotate callers across volunteers (different regional accents, pacing, formality).
- Mix calm resolved calls with harder cards (upset billing, early controlled refill, urgent triage).
- Agent should stay professional; escalate or take callbacks when the card says so.

## Suggested structure of a take (2–5 minutes)

1. Agent greeting + identity check (name + DOB from card)
2. Caller states the reason
3. Agent gathers missing card facts naturally
4. Reach the card’s **how the call should end**
5. Brief polite close

Retake if: real PHI slipped in, ending contradicts the card, or audio is unusable (clipping, both talking over each other the whole time).

## Capture tips

- Quiet room; phones on Do Not Disturb
- Prefer headset mics; keep consistent distance
- **Stereo / dual-track** (agent left, caller right) makes `Agent:` / `Caller:` mapping reliable for STT
- If mono: leave a short pause between turns
- Save lossless or high-bitrate audio when possible; 16 kHz is enough for Whisper

## What not to do

- No real patient names, real member IDs, or real clinic account numbers
- No GPU Whisper batch until Phase 2 latency work is confirmed done
- Phases 5–6 materials are out of scope for this folder

## After recording

See `README.md` for STT and the Phase 2 wait gate. Blind labeling happens only after transcripts exist.
