# Phase 7 prep — role-played clinic calls (60)

**Branch:** `phase7-roleplay`  
**Status:** PREP only. Cards, consent, actor sheet, recording guide, and STT code are ready. **Recordings and full Whisper large-v3 transcription wait on Nikhil** (and on Phase 2 GPU work finishing).

## Precedent

Acted clinical conversations are an established evaluation path when real call audio cannot be released. Cite **PriMock57** (mock primary-care consultations; ACL 2022) as precedent in the Phase 7 report (`reports/pub/roleplay.md`, later).

## Layout

| Path | Purpose |
|---|---|
| `cards/*.md` | 60 scenario cards (~12 per intent; easy/medium/hard) |
| `cards/INDEX.md` | ID → intent → difficulty |
| `ACTOR_SHEET.md` | Cast + per-call checklist |
| `RECORDING_GUIDE.md` | Improvised wording, accents, capture |
| `CONSENT.md` | Written consent to record |
| `sample/cpu_smoke.wav` | Tiny silent WAV for CPU pipeline smoke test |
| `../../scripts/roleplay_stt.py` | Whisper STT → `Agent:`/`Caller:` → JSONL |

## Intents covered

`appointment_scheduling`, `prescription_refill`, `billing`, `referral`, `insurance`  
Cards use invented names and fake DOBs only. **No transcripts copied from the dataset.**

## How to record (Nikhil + volunteers)

1. Everyone signs `CONSENT.md` first.
2. Follow `RECORDING_GUIDE.md` and log takes in `ACTOR_SHEET.md`.
3. Store audio locally (e.g. `data/pub/roleplay_audio/`) — large binaries stay out of git.
4. Prefer stereo: left = Agent, right = Caller.

## STT pipeline

```text
python scripts/roleplay_stt.py --audio path\to\file.wav --card-id RP-001 --device cpu
```

- Default model: **Whisper large-v3** (full batch later).
- Speaker map: stereo channels → `Agent:` / `Caller:`; mono uses pause-based turns with Agent first by default (override with flags).
- Batch mode can write `data/pub/roleplay_60.jsonl` when all 60 audio files exist.

### CPU smoke test (done in prep)

A short silent sample (`pub/roleplay/sample/cpu_smoke.wav`) was transcribed with **`--device cpu --model tiny`**. Whisper warned “Performing inference on CPU when CUDA is available” — GPU was **not** used. Silent audio correctly produced 0 turns / empty transcript (`data/pub/roleplay_smoke.jsonl`).

WAV files load via Python (`wave` + numpy) so **ffmpeg is not required for `.wav`**. Install ffmpeg later for `.m4a` / `.mp3` if needed.

Default code path remains **`--model large-v3`**. Full 60-call large-v3 run is **blocked** until Nikhil confirms Phase 2 latency / Phase 4 training are done with the 4090.

```text
# Smoke (CPU, tiny model OK for silence check):
python scripts/roleplay_stt.py --audio pub/roleplay/sample/cpu_smoke.wav --card-id RP-SMOKE --device cpu --model tiny --out-jsonl data/pub/roleplay_smoke.jsonl
```

## Explicit waits

| Item | Wait for |
|---|---|
| Full Whisper large-v3 on all recordings | Nikhil: Phase 2 GPU free + recordings complete |
| Blind labels | Transcripts in `data/pub/roleplay_60.jsonl` |
| Model scoring / `reports/pub/roleplay.md` | Labels + same model set as Phase 5 |
| CallCenterEN / human sheets (Phases 5–6) | **Skipped in this prep** |

## GPU policy for this prep

**Do not use the GPU.** Phase 2 bench and Phase 4 training may own the 4090. This prep used CPU-only STT smoke testing.
