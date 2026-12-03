# Rerun + release status

**Date:** 2026-11-29  
**Workspace:** `D:\projects\gecx-optimizer`  
**Constraints honored:** no public push; no training; no new evals except Pro attempt; PowerShell; no directory deletes.

---

## 1. Pro (`gemini-3.1-pro-preview` zero_shot_d8fix / test_novel)

| Item | Status |
|---|---|
| Prompt | `data/sft/system_prompt_d8fix.txt` |
| Cache | `reports/pub/cache/gemini-3.1-pro-preview/zero_shot_d8fix/test_novel/` |
| **OK predictions** | **205 / 205** (as of 2026-12-01) |
| Cached HTTP 429 | 0 remaining |
| **Remaining** | **0 / 205** |
| Preds JSONL (full) | written: `reports/pub/preds/gemini_gemini-3.1-pro-preview_zero_shot_d8fix_test_novel_preds.jsonl` |
| Score / significance refresh | **done** (2026-12-01) |
| Blocker | Tier-1 daily quota 250 for `gemini-3.1-pro` — resume still 429 on 2026-11-29 ~19:03 EDT |

Detail: `gemini_pro_tier_status.md`.

Resume after quota reset:

```powershell
python -u scripts/phase1_gemini_eval.py --models gemini-3.1-pro-preview --splits test_novel --settings zero_shot --thinking-budget 128 --workers 1 --system-prompt data/sft/system_prompt_d8fix.txt --score
python -u scripts/significance_q8_vs_gemini.py
```

Flash `*_d8fix` matrix remains complete (6×205).

---

## 2. `paper_facts.md`

| Path | Status |
|---|---|
| `reports/pub/publication_pack/paper_facts.md` | **done** |
| `reports/pub/paper_facts.md` | mirror |

Contents:

- **A. Funnel** v1→v4.2 with C1–C6 / D10; raw scenarios generated marked **UNKNOWN** (source gap); earliest documented pool 2,071; final SFT 1,883.
- **B. Full label counts** outcome / next_step / sentiment / disposition_code × train/val/test_iid/test_novel.
- **C. Four test_novel examples** vs `gemini-3.7-flash` `few_shot_d8fix`: HC-0046, HC-0507 (Q8 right / Gemini wrong); HC-1527, HC-2019 (reverse).
- **D. Call length** — no timestamps; **words ÷ 150 wpm** (all-SFT mean ~2.47 min).

---

## 3. `release/` (local only)

**Root:** `D:\projects\gecx-optimizer\release\` (~105 files)

| Bundle | Notes |
|---|---|
| `README.md`, `.gitignore` (includes `.env`) | stub |
| `data/sft/` | all 4 splits + both system prompts + schema |
| `eval/` | `score.py`, `paired_bootstrap.py`, `frontier_gemini.py` |
| `train/` | Unsloth / export scripts (no training runs) |
| `scripts/` | phase1 Gemini, significance, d8fix runner, etc. |
| `reports/publication_pack/` | pack copy (excl. `name_scan.json`, internal README/master plan) |
| `models/seed4242_adapter/` | **copied** from WSL `.../runB/final_lr2e-4_seed4242/adapter` |
| `models/README.md` | Q8_0 GGUF path + SHA256 (not copied; ~4.3G) |

**Q8_0 GGUF (documented, not copied):**

- Path: `/home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf`
- SHA256: `5e2ac30975ba16c10cb28a9b2854493ce1414cf2ce84acc544c715deffc7c8f2`

**Excluded:** `GECX Post-Call Fine-Tuning Plan.md`, `reports/pub/README.md`, `.env`, caches, CallCenterEN, `name_scan.json` (contained Miratech hit text).

---

## 4. Release rescan

**File:** `release/SCAN_HITS.json`  
**Hit count:** **162**

| Class | Count | Notes |
|---:|---:|---|
| `tokenizer_vocab_fp` | 121 | e.g. `ĠHartford`, `apiKey` tokens in `models/seed4242_adapter/tokenizer.json` |
| `code_identifier` | 36 | `api_key` / `client` variable names in eval scripts |
| `env_placeholder` | 5 | empty `*_API_KEY=` lines in `.env.example` |
| `client_or_org_name` | **0** | Miratech / Hartford / HHC removed from pack content (aside from tokenizer vocab FP) |
| Live API key values | **0** | no secrets left in `release/` |

Full hit list is in `release/SCAN_HITS.json` (every match).

---

## 5. Temp repos for Nikhil to delete

`gh` **not installed** on Windows or WSL (`gh: command not found`). List below from `reports/pub/publication_pack/results_all.json` `temp_repos` (may be stale — re-check with `gh`).

| Name | URL | Visibility (as recorded) |
|---|---|---|
| `gecx-ccen-phase5-temp` | https://github.com/NikhilKodilkar/gecx-ccen-phase5-temp | **PRIVATE** (user confirmed 2026-11-29: made private; not public; not deleted) |
| `gecx-final-review-training-temp` | https://github.com/NikhilKodilkar/gecx-final-review-training-temp | PRIVATE |
| `gecx-stable-v4-final-temp` | https://github.com/NikhilKodilkar/gecx-stable-v4-final-temp | PRIVATE |
| `gecx-stable-v3-review-temp` | https://github.com/NikhilKodilkar/gecx-stable-v3-review-temp | PRIVATE |
| `gecx-stable-v2-review-temp` | https://github.com/NikhilKodilkar/gecx-stable-v2-review-temp | PRIVATE |
| `gecx-stable-transcripts-temp` | https://github.com/NikhilKodilkar/gecx-stable-transcripts-temp | PRIVATE |
| `gecx-quarantine-289-review-temp` | https://github.com/NikhilKodilkar/gecx-quarantine-289-review-temp | PRIVATE |

How to re-check / delete once `gh` is available:

```powershell
gh repo list NikhilKodilkar --limit 200
# filter names containing gecx and temp, then:
# gh repo delete NikhilKodilkar/<name> --yes
```

---

## 6. Paths checklist

| Artifact | Path |
|---|---|
| Paper facts | `reports/pub/publication_pack/paper_facts.md` |
| This status | `reports/pub/publication_pack/rerun_and_release_status.md` |
| Pro status | `reports/pub/publication_pack/gemini_pro_tier_status.md` |
| Release root | `release/` |
| Scan hits | `release/SCAN_HITS.json` |
| Adapter | `release/models/seed4242_adapter/` |
| GGUF instructions | `release/models/README.md` |
