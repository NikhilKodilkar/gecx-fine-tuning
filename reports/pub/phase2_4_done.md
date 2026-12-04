# Phases 2–4 complete

**Date:** 2026-11-28  
**Status:** DONE (Phases 2, 3, 4). Phases 5–6 SKIPPED. Phase 7 Whisper not started here.

## Done

| Phase | Result | Report |
|---|---|---|
| 2 — Cost & latency | Q8_0 owned ≈ $0.061/1k (med 980 ms); Gemini caches priced 2026-11-28 | `reports/pub/cost_latency.md`, `fig1_cost_f1.json` |
| 3 — Seeds & CI | 3-seed mean test_iid next_step **0.920±0.019**; quote mean not seed4242 | `reports/pub/seeds_ci.md` |
| 4 — v1 vs v4 ablation | test_iid next_step v4 **0.920±0.019** vs v1 **0.480±0.025** (paired sig); v1 clarify share ≈ 0.48 | `reports/pub/ablation_v1_v4.md`, `scores/ablation_v1_v4_paired.json` |

Paper stubs: `reports/pub/PAPER_TABLES.md` (T3/T4/T7 filled from above; T5a/T5b/T6 remain SKIP).

## Skipped (need Nikhil)

- **Phase 5 — CallCenterEN:** prep may exist elsewhere; blind labels wait on Nikhil. **Not started.**
- **Phase 6 — Human agreement:** sheet/labelling wait on Nikhil. **Not started.**

## Phase 7 — role-play

- Prep lives on branch **`phase7-roleplay`** (cards / consent / checklist / STT pipeline prep — no GPU Whisper in this session).
- **Full Whisper (large-v3) waits on:** Nikhil confirm after Phase 2 (Phase 2 is already done) **plus** his recording confirm / volunteer recordings.
- **Do not start GPU Whisper** until those are confirmed.

## GPU note

Phase 4 train+score finished; no further GPU jobs from this handoff. No Phase 5/6/7 Whisper launches.
