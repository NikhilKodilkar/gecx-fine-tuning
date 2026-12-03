# Paper tables (stubs → filled from completed phases)

**Date:** 2026-11-29  
**Commit:** fill at freeze. Sources: `reports/pub/*.md`.

Phases 5–7 skipped (need Nikhil). Second frontier provider skipped.  
test_novel Gemini primary = **d8fix** (`system_prompt_d8fix.txt`; Flash 6×205 complete 2026-11-29).  
Pro novel d8fix **complete 205/205 OK (run date 2026-12-01)** — `gemini_pro_tier_status.md`.  
`data/sft/system_prompt.txt` **unchanged** (Q8 training prompt).

---

## T1 — Dataset

| Split | n | next_step_clear=true | Source |
|---|---:|---:|---|
| train | 1,302 | 1,253 | `data/sft/train.jsonl` (v4.2) |
| val | 192 | 186 | `data/sft/val.jsonl` |
| test_iid | 184 | 180 | `data/sft/test_iid.jsonl` |
| test_novel | 205 | 205 | `data/sft/test_novel.jsonl` |
| v1 ablation train (∩ stable_1782) | 1,151 | — | `data/sft_v1/train.jsonl` |
| v1 ablation val | 167 | — | `data/sft_v1/val.jsonl` |

v1→v4 audit change counts: see prior audit reports / Phase 0 notes.  
**Cite:** `data/sft_v1/build_report.json`, `next_step_clear_counts.md`, master plan.

---

## T2 — Main results (fill from Phases 0, 1, 3)

Paired significance (Q8/seed − Gemini): bootstrap n=10 000, seed 20261129, McNemar exact + Holm; invalid JSON = wrong.  
**Verdict rules (symmetric):** **beats** / **worse** require Δ sign + CI excludes 0 + Holm p<0.05; **matches** = |Δ|≤0.03 and CI includes 0; else **inconclusive**.  
**Macro-F1:** gold labels only. See `significance_q8_vs_gemini.md`.

| System | test_iid next_step | test_iid outcome | test_novel next_step | test_novel outcome | Verdict (vs Gemini) |
|---|---:|---:|---:|---:|---|
| Run 0 | see `frontier.md` | | | | — |
| Fine-tuned 3-seed mean±std | acc **0.920±0.019** / F1 **0.792±0.023** | acc **0.967±0.005** / F1 **0.972±0.014** | acc **0.896±0.025** / F1 **0.739±0.052** | acc **0.980±0.005** / F1 **0.984±0.004** | vs best Gemini: see significance; prior “worse” without Holm → inconclusive under symmetric rules |
| Q8_0 (parent bf16 **seed4242**) | acc 0.908 / F1 0.791 | acc 0.967 / F1 0.978 | acc 0.922 / F1 0.755 | acc 0.980 / F1 0.985 | iid: **beats** `gemini-3.7-flash/zero_shot_thinking_default`; novel next_step **beats** `few_shot_d8fix`; novel outcome **matches** d8fix Flash |
| Gemini Pro `gemini-3.1-pro-preview` zero_shot (thinkingBudget=128) | acc 0.918 / F1 0.786 | acc 0.973 / F1 0.944 | acc 0.942 / F1 0.805 (d8fix, 2026-12-01) | acc 0.956 / F1 0.956 (d8fix, 2026-12-01) | test_iid original D8; novel d8fix 205/205 OK; Q8 **matches** Pro on novel next_step/outcome/intent (sentiment inconclusive) — `significance_q8_vs_gemini.md` |
| Gemini Flash × `*_d8fix` (test_novel) | — | — | see significance | see significance | Primary novel Gemini; original-D8 novel in appendix |
| Gemini × settings (iid / appendix) | see `frontier.md` | | | | Best next_step novel primary: flash-lite/structured_d8fix. 2nd provider SKIP |

### T2b — Invalid-JSON rate (model × split)

From `reports/pub/scores/significance_q8_vs_gemini.json` → `invalid_rates` (invalid counted wrong in paired tests).

| Model / setting / split | Invalid / n | Rate |
|---|---:|---:|
| Q8_0 / test_iid | 0 / 184 | 0.00% |
| Q8_0 / test_novel | 0 / 205 | 0.00% |
| gemini-3.5-flash-lite / zero_shot / test_iid | 4 / 184 | 2.17% |
| gemini-3.5-flash-lite / zero_shot / test_novel | 3 / 205 | 1.46% |
| gemini-3.5-flash-lite / few_shot / test_iid | 0 / 184 | 0.00% |
| gemini-3.5-flash-lite / few_shot / test_novel | 0 / 205 | 0.00% |
| gemini-3.5-flash-lite / structured / test_iid | 0 / 184 | 0.00% |
| gemini-3.5-flash-lite / structured / test_novel | 0 / 205 | 0.00% |
| gemini-3.5-flash-lite / zero_shot_thinking_default / test_iid | 0 / 184 | 0.00% |
| gemini-3.5-flash-lite / zero_shot_thinking_default / test_novel | 0 / 205 | 0.00% |
| gemini-3.7-flash / zero_shot / test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash / zero_shot / test_novel | 0 / 205 | 0.00% |
| gemini-3.7-flash / few_shot / test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash / few_shot / test_novel | 0 / 205 | 0.00% |
| gemini-3.7-flash / structured / test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash / structured / test_novel | 1 / 205 | 0.49% |
| gemini-3.7-flash / zero_shot_thinking_default / test_iid | 36 / 184 | 19.57% |
| gemini-3.7-flash / zero_shot_thinking_default / test_novel | 72 / 205 | 35.12% |
| gemini-3.1-pro-preview / zero_shot / test_iid | 0 / 184 | 0.00% |
| gemini-3.1-pro-preview / zero_shot_d8fix / test_novel | 0 / 205 | 0.00% (run 2026-12-01; 205/205 OK) |
| gemini-3.5-flash-lite / zero_shot_d8fix / test_novel | see significance JSON | refreshed 2026-11-29 |
| gemini-3.5-flash-lite / few_shot_d8fix / test_novel | see significance JSON | refreshed 2026-11-29 |
| gemini-3.5-flash-lite / structured_d8fix / test_novel | see significance JSON | refreshed 2026-11-29 |
| gemini-3.7-flash / zero_shot_d8fix / test_novel | see significance JSON | refreshed 2026-11-29 |
| gemini-3.7-flash / few_shot_d8fix / test_novel | see significance JSON | refreshed 2026-11-29 |
| gemini-3.7-flash / structured_d8fix / test_novel | see significance JSON | refreshed 2026-11-29 |

**Cite:** `reports/pub/frontier.md`, `reports/pub/seeds_ci.md`, `reports/pub/significance_q8_vs_gemini.md`, `reports/pub/phase0_summary.md`.

---

## T2d — Eval run dates (Gemini + Q8_0)

Dates from pred-file mtimes (local). Prompt: original = `system_prompt.txt`; d8fix = `system_prompt_d8fix.txt` (original file not mutated).

| System | Split | Setting / note | Run date |
|---|---|---|---|
| Q8_0 | test_iid | llama.cpp eval | 2026-11-28 |
| Q8_0 | test_novel | llama.cpp eval | 2026-11-29 |
| gemini-3.5-flash-lite | test_iid | zero_shot / few_shot / structured / thinking_default | 2026-11-28 |
| gemini-3.5-flash-lite | test_novel | zero_shot / few_shot / structured / thinking_default (original D8; appendix) | 2026-11-28 |
| gemini-3.5-flash-lite | test_novel | zero_shot_d8fix / few_shot_d8fix / structured_d8fix | 2026-11-29 |
| gemini-3.7-flash | test_iid | zero_shot / few_shot / structured / thinking_default | 2026-11-28 |
| gemini-3.7-flash | test_novel | zero_shot / few_shot / structured / thinking_default (original D8; appendix) | 2026-11-28 |
| gemini-3.7-flash | test_novel | zero_shot_d8fix / few_shot_d8fix / structured_d8fix | 2026-11-29 |
| gemini-3.1-pro-preview | test_iid | zero_shot (thinkingBudget=128; original D8) | 2026-11-29 |
| gemini-3.1-pro-preview | test_novel | zero_shot_d8fix | 2026-12-01 (205/205 OK; started 2026-11-29, quota-interrupted) |

### T2c — Q8 vs bf16 parent agreement

Parent: **seed4242** `final_lr2e-4_seed4242` (val-64 combo). Cite `q8_vs_bf16_parent_agreement.md`.

| Split | intent | outcome | next_step | sentiment | disposition |
|---|---:|---:|---:|---:|---:|
| test_iid | 1.000 | 1.000 | 0.995 | 0.978 | 1.000 |
| test_novel | 0.995 | 1.000 | 1.000 | 1.000 | 0.995 |

---

## T3 — Data-cleaning ablation (Phase 4)

**Cite:** `reports/pub/ablation_v1_v4.md`. Train intersection n=1,151.

| Split / field | v4 mean±std acc | v1 mean±std acc | Δ (v4−v1) |
|---|---:|---:|---:|
| test_iid next_step | **0.920±0.019** | 0.480±0.025 | **+0.440** (sig paired) |
| test_iid outcome | 0.967±0.005 | 0.960±0.006 | +0.007 (n.s.) |
| test_novel next_step | **0.896±0.025** | 0.480±0.049 | **+0.416** (sig) |
| test_iid clarify_with_patient share | 0.020±0.006 | 0.480±0.033 | cleanup effect |
| test_iid C2-full invented | 0.024±0.041 | 0.074±0.006 | |

---

## T4 — Cost and latency (Phase 2)

**Cite:** `reports/pub/cost_latency.md`, `reports/pub/fig1_cost_f1.json`.

| Model / setting | next_step F1 | outcome F1 | med lat | p95 lat | $/1k | Source date |
|---|---:|---:|---:|---:|---:|---|
| Q8_0 owned 4090 | 0.791 | 0.978 | 980 ms | 1129 ms | **$0.061** | bench 2026-11-28 |
| Q8_0 rented 4090 | 0.791 | 0.978 | 980 ms | 1129 ms | **$0.093** | RunPod $0.34/h · 2026-11-28 |
| bf16 winner (quality ref) | 0.786 | 0.978 | — | — | — | Phase 3 seed4242 |
| gemini-3.5-flash-lite / zero_shot | 0.719 | 0.951 | 776 ms | 950 ms | $0.92 | pricing 2026-11-28 |
| gemini-3.7-flash / zero_shot | 0.710 | 0.848 | 2535 ms | 3257 ms | $1.89 | as 3.8-flash promo |
| gemini-3.1-pro-preview / zero_shot (test_iid) | 0.786 | 0.944 | 7946 ms | 10705 ms | **$15.49** | thinkingBudget=128; test_novel d8fix 2026-12-01 (next_step acc 0.942 / F1 0.805; outcome F1 0.956); cost/latency not re-measured |

---

## T5a — Role-play clinic calls

**SKIP** — Phase 7 needs Nikhil + volunteers.

---

## T5b — CallCenterEN real calls

**SKIP** — Phase 5 needs Nikhil blind labels.

---

## T6 — Human agreement

**SKIP** — Phase 6 needs Nikhil labelling.

---

## T7 — Quantization (Run C, rescored Phase 0)

| Model | test_iid next_step acc / F1 | outcome acc / F1 | C2-full invented | Source |
|---|---:|---:|---:|---|
| bf16 winner (seed4242) | 0.902 / 0.786 | 0.967 / 0.978 | 0% | `runB_winner_test_iid_score.json` |
| Q8_0 | 0.908 / 0.791 | 0.967 / 0.978 | 0% | `runC_q8_0_test_iid_score.json` |
| Q8_0 test_novel | 0.922 / 0.755 | 0.980 / 0.985 | 0% | `runC_q8_0_test_novel_score.json` |
| Q4_K_M | 0.935 / 0.776 | 0.962 / 0.948 | 0% | `runC_q4_k_m_test_iid_score.json` |

**Cite:** `reports/pub/phase0_summary.md`, `reports/pub/frontier.md`, `reports/pub/c2_full.md`. Q4_K_M novel not scored here.

---

## T8 — Summary faithfulness (C2-full)

| Model | test_iid | test_novel | Notes |
|---|---:|---:|---|
| Fine-tuned / Q8 / Gemini | 0% (Phase 0/1) | 0% where scored | Invented-detail was scoring artefact after C2-full |

**Cite:** `reports/pub/c2_full.md`, `frontier.md`.

---

## Fig 1 — macro-F1 vs cost / 1k

Data: `reports/pub/fig1_cost_f1.json` (Q8_0 owned $0.061 / F1 0.791 sits far left of Gemini).

---

## Fig 2 — synthetic→real gap

**SKIP** — Phase 5.
