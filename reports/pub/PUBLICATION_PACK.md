# GECX publication pack (final-checks snapshot)

**Date:** 2026-11-29  
**Workspace:** `D:\projects\gecx-optimizer`  
**Phase 7:** SKIPPED. Nothing pushed public.

This folder is a local snapshot of key MDs + JSON scores after final significance checks. Full env/data/timeline inventory from the earlier pack brief is only partially filled — use **UNKNOWN** where not recorded below.

---

## Final-check outcomes

| Item | Status |
|---|---|
| Gemini Pro `gemini-3.1-pro-preview` zero_shot **test_iid** | Complete (184) |
| Gemini Pro zero_shot **test_novel** (d8fix, primary) | **Complete 205/205 OK (2026-12-01)**; preds + significance refreshed. Original-D8 Pro novel remains incomplete (appendix only). |
| Prompt rule (a) prior-auth → insurance | **Present but oversimplified** — see `prior_auth_check.md` for corrected D8 (in-memory 86-call rerun only; `system_prompt.txt` not mutated) |
| Prompt rule (b) “last two caller turns” | **Absent** (exact). Related: “Sentiment from the caller's last turns only.” |
| `gemini-3.7-flash` / `few_shot+rules` test_novel | **N/A / excluded** from significance — rules already in base `system_prompt.txt`; not a separate setting (see `gemini_flash_few_shot_rules_status.md`) |
| Symmetric verdicts (worse needs Holm p<0.05) | Applied in `significance_q8_vs_gemini.py` |
| Macro-F1 | **Gold labels only** in significance |
| next_step_clear filter | Confirmed; novel clear=true for all 205 |
| Q8 parent | **seed4242** `final_lr2e-4_seed4242` (val-64 combo) |

---

## next_step_clear counts

| Split | n | clear=true |
|---|---:|---:|
| train | 1302 | 1253 |
| val | 192 | 186 |
| test_iid | 184 | 180 |
| test_novel | 205 | 205 |

Filter applied in significance field `next_step_clear_only` (scores `next_step` on clear=true gold only). Cite `next_step_clear_check.md`.

---

## Q8_0 vs bf16 parent agreement

Parent export: Unsloth Q8_0 from `final_lr2e-4_seed4242` (`reports/runC_exports.json`).

| Split | intent | outcome | next_step | sentiment | disposition |
|---|---:|---:|---:|---:|---:|
| test_iid | 1.000 | 1.000 | 0.995 | 0.978 | 1.000 |
| test_novel | 0.995 | 1.000 | 1.000 | 1.000 | 0.995 |

Cite `q8_parent_seed.md`, `q8_vs_bf16_parent_agreement.json`.

---

## Macro-F1 policy

- Label set: **gold labels only** (`f1_macro(..., labels_from="gold")` in paired significance).
- Invalid / missing preds → `__INVALID__` sentinel (count as wrong for accuracy; hurt gold-class recall/precision for F1).
- Pred-only OOV classes are **not** averaged into macro-F1.

---

## Files in this pack

- `BOTTOM_LINE.md` — canonical shareable summary (supersedes earlier informal summaries)
- `PAPER_TABLES.md`
- `significance_q8_vs_gemini.md` + `significance_q8_vs_gemini.json`
- `cost_latency.md`, `fig1_cost_f1.json`
- `ablation_v1_v4.md`, `seeds_ci.md`, `c2_full.md`, `test_novel_check.md`
- `intent_errors_test_novel_final.md`
- `next_step_clear_check.md`, `q8_parent_seed.md`
- `gemini_pro_tier_status.md`, `gemini_flash_few_shot_rules_status.md` (**few_shot+rules = N/A / excluded**)
- `prior_auth_check.md` (+ companion `prior_auth_calls_86.json`)
- Leftover `*few_shot+rules*` score/pred artifacts are **not** publication baselines

Canonical live copies also under `reports/pub/` (re-copy after significance finishes if timestamps differ).

---

## Environment / training (filled from WSL logs + cache)

Sources: `~/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/` (`run_config.json`, `checkpoint-489/trainer_state.json`, `training_args.bin`, train log), HF cache `~/ai-model-cache/hub/models--unsloth--Qwen3.5-4B`, `~/.unsloth/llama.cpp`, `train/seq_length_report.json`. Canonical machine fields also in `env.json`.

| Field | Value |
|---|---|
| Base model (trained) | `unsloth/Qwen3.5-4B` (config alias `Qwen/Qwen3.5-4B`) |
| HF revision | `3764fa359b9082ea5a1e4a5e3ac3aaf6e9671636` |
| Licence | Apache-2.0 (model `LICENSE` + README `license: apache-2.0`) |
| Parameter count | 4,571,730,432 total; trainable 32,464,896 (**0.71%**) |
| Winner run | `final_lr2e-4_seed4242` — LR `2e-4`, seed `4242` |
| Optimizer steps | **489** (`trainer_state` / Unsloth banner) |
| Epochs | **3.0** |
| Effective batch | **8** (1 × grad_accum 8) |
| max_seq_length | **2048** |
| weight_decay | **0.001** (`training_args.bin` / SFTConfig default) |
| Wall-clock | **1220.16 s** (~20.3 min `train_runtime`; started→finished ~20.5 min) |
| Peak VRAM (train) | **9.11 GB** |
| Tokens seen | **4,261,836** = mean×n×epochs from `train/seq_length_report.json` (frozen `train/chat_template.jinja`; no re-tokenize for this fill) |
| Python (final train) | **3.12.3** |
| GPU / driver | RTX 4090 24564 MiB / driver **610.88** |
| OS | WSL2 Ubuntu **24.04.4 LTS**, kernel 5.15.167.4-microsoft-standard-WSL2 |
| llama.cpp | Unsloth prebuilt (no `.git`): build **12776**, commit **5a0c0deaa**, tag `b12776-mix-ef2df21` at `~/.unsloth/llama.cpp` |

## Still UNKNOWN / incomplete for a full paper dump

- Full spend ledger (Fireworks / Gemini / GPU) — **UNKNOWN** (Nikhil to fill from billing pages).
- Name-scan report — not re-run in this pass.
- Pro test_novel d8fix full preds — done 2026-12-01 (205/205).
