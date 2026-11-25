# Stable audit v4.2

**Date:** 2026-11-25  
**Status:** Signed off for training (Mac first, then 4090)  
**Canonical stable:** `reports/gecx_stable_v4_2.jsonl`  
**SFT:** `data/sft/`

Deterministic pre-training pass only (no LLM, no transcript regeneration).

---

## Split counts (unchanged from v4.1)

| Split | Count | Exported |
|---|---|---|
| train | 1,302 | yes |
| val | 192 | yes |
| test_iid | 184 | yes |
| test_novel | 205 | yes |
| unassigned_held_out | 58 | no |
| **Total stable** | **1,941** | **1,883** SFT lines |

---

## Fix 1 — DISP (`disposition_code` recomputed)

`disposition_code` = intent prefix + `_` + `outcome.upper()`  
Prefixes: APPT / RX / BILL / REF / INS

| File | Records changed |
|---|---|
| Stable | **68** (train 42, val 5, test_iid 13, test_novel 8) |
| Quarantine | 65 |

| Check | Result |
|---|---|
| Mismatched codes in stable | **0** |
| Mismatched codes in quarantine | **0** |
| Mismatched codes in `data/sft/*.jsonl` | **0** |
| `label_schema.json` disposition enum | **25** codes |
| System prompt includes code rule | yes |
| Validator / audit reject mismatches | yes (`disposition_code_mismatch`) |

Examples corrected: HC-0482 / HC-0490 → `APPT_CALLBACK_NEEDED`; HC-0520 → `INS_*` (was `RX_*` after D8).

---

## Fix 4 — SFT export checks

`python scripts/check_sft.py` → **PASS** on all four splits (1,883 examples).

| Check | Result |
|---|---|
| roles = system / user / assistant | pass |
| system == `system_prompt.txt` | pass |
| user starts with `Transcript:\n`; speakers `Agent:` / `Caller:` only | pass |
| user matches noisy `transcript` | pass |
| assistant key order + schema (incl. disposition enum) | pass |
| Spot-check samples | `reports/sft_spotcheck.md` |
| Rough tokens max / p95 | 1737 / 1397 (0 over 4096) |

---

## Fixes 2–3 — `eval/score.py`

### C2-full (invented summary details)

Looks up `--stable` by id; flags constraint values (`medication`, `payer`, `provider`, `amount`, `date`, `clinic`) present in the predicted summary but not said on `transcript_clean` (uses `said()` from `scripts/audit_stable.py`).

| Self-test | Result |
|---|---|
| Gold-as-prediction (`test_iid`) | **0%** invented; 100% field accuracy |
| Gold-as-prediction (`test_novel`) | **0%** invented; 100% field accuracy |
| Injected unsaid payer into one novel pred | **1/205** flagged (`payer`) |

### Held-out next-step F1 (`test_novel`)

Report prints next-step macro-F1 **twice**: all labels, and excluding labels with &lt; 5 train examples.

| Metric (gold-as-pred) | Value |
|---|---|
| macro-F1 (all) | 1.0000 |
| macro-F1 (excl. train&lt;5) | 1.0000 |
| Excluded labels | `resubmit_claim_to_insurance` |
| Per-label note | `resubmit_claim_to_insurance` marked `(held-out label)` |

---

## Acceptance summary

| Check | Target | Result |
|---|---|---|
| Mismatched `disposition_code` (stable, quarantine, SFT) | 0 | **0** |
| Disposition enum size | 25 | **25** |
| `check_sft.py` | Pass | **Pass** |
| `eval/score.py` gold-as-prediction | 100% fields, 0% invented | **Pass** |
| `test_novel` dual F1 + excluded list | shown | **Pass** |
| Split counts vs v4.1 | unchanged | **Unchanged** |

---

## Train from here

```powershell
# Fine-tune on:
data/sft/train.jsonl
# Early-stop:
data/sft/val.jsonl
# Same system prompt at inference:
data/sft/system_prompt.txt

python eval/score.py --gold data/sft/test_iid.jsonl --pred preds_iid.jsonl --split-name test_iid --stable reports/gecx_stable_v4_2.jsonl
python eval/score.py --gold data/sft/test_novel.jsonl --pred preds_novel.jsonl --split-name test_novel --stable reports/gecx_stable_v4_2.jsonl
```

**Later (not blocking):** NSC-H on 79 clarity decisions; generator amount/clarify/name pools; keep drift calls as `secondary_intents` in a future version.
