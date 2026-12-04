# GECX final review & training pack (v4.1)

**Date:** 2026-11-25  
**Status:** Ready to fine-tune  
**Canonical stable file:** `reports/gecx_stable_v4_2.jsonl`  
**SFT export:** `data/sft/`  
**Latest audit:** `reports/stable_audit_v4_2.md`

This document is the single handoff for review and training. Transcripts were never regenerated after generation; v2→v4.2 changed labels, schema, quarantine, and export only. **v4.2** recomputed all `disposition_code` values (DISP) and tightened eval/SFT checks.

---

## 1. Verdict

| Question | Answer |
|---|---|
| Is the set clean enough to train? | **Yes** |
| What do I train on? | `data/sft/train.jsonl` (+ early-stop on `val.jsonl`) |
| What do I never train on? | `test_iid`, `test_novel`, quarantine, `unassigned_held_out` |
| Any blocking open items? | **No.** Optional: 79 low-confidence `next_step_clear` decisions in `nsc_review_v4.md` (apply later as `NSC-H`) |

---

## 2. Dataset size (train + eval — not “train only”)

### Stable v4.1 — 1,941 records

| Split | Count | Role |
|---|---|---|
| **train** | 1,302 | Fine-tune |
| **val** | 192 | Early stop / tuning |
| **test_iid** | 184 | In-distribution eval — **never train** |
| **test_novel** | 205 | Held-out sub-intents — **never train** |
| **unassigned_held_out** | 58 | Reserved — **not exported** |
| **Total stable** | **1,941** | |

### SFT export — 1,883 examples

| File | Count |
|---|---|
| `data/sft/train.jsonl` | 1,302 |
| `data/sft/val.jsonl` | 192 |
| `data/sft/test_iid.jsonl` | 184 |
| `data/sft/test_novel.jsonl` | 205 |
| `data/sft/system_prompt.txt` | fixed system text (train + inference) |
| `data/sft/label_schema.json` | allowed values per field |
| `data/sft/export_report.json` | export check results |

### Intent mix (stable)

| Intent | Count |
|---|---|
| appointment_scheduling | 701 |
| prescription_refill | 327 |
| billing | 322 |
| referral | 313 |
| insurance | 278 |

### Other rates

| Metric | Value |
|---|---|
| `next_step_clear = false` | 61 (3.1%) |
| `clarify_with_patient` | 49 (2.5%) — thin by design; next gen targets 8–12% |
| Quarantined (D10 drops, do not train) | 119 in `gecx_quarantine_v4_1.jsonl` |

---

## 3. Acceptance checklist (all green)

| Check | Result |
|---|---|
| Scenario vs `expected_output` mismatches | **0** |
| Held-out sub_intent in train | **0** |
| Quarantined IDs in any `data/sft/*.jsonl` | **0** |
| Same ID in more than one SFT split | **0** |
| Assistant targets parse + pass `label_schema.json` | **100%** |
| Rough token length &gt; 4,096 | **0** (max 1,708; p95 1,367) |
| Non-D10 quarantine drops | **0** |
| REVIEW bucket | **0** |
| D10R low-confidence | **0** |

Detail tables (per-split label counts, low-support next_steps): `reports/stable_audit_v4_1.md`.

**Low-support `next_step` in train (&lt; 20 examples):**  
`request_medical_records` (16), `send_itemized_statement` (18), `resubmit_claim_to_insurance` (2). Expect noisy per-label scores for these.

---

## 4. What the model must predict

Compact JSON, **fixed key order**:

```json
{
  "intent": "...",
  "secondary_intents": [],
  "outcome": "...",
  "next_step": "...",
  "next_step_clear": true,
  "sentiment": "...",
  "disposition_code": "...",
  "summary": "..."
}
```

| Field | Rule of thumb |
|---|---|
| `intent` | One of five families |
| `outcome` | Who finishes the request / who acts |
| `next_step` | Best concrete follow-up label |
| `next_step_clear` | `false` only if ownership is explicitly uncertain **and** no concrete commitment |
| `sentiment` | Caller closing turns only |
| `summary` | Spoken facts + how the call ended; no invented constraints |

### Label rules baked into the system prompt

- **D8** — Prior auth for a medication → `insurance` / `preauth_status`
- **D9** — Dual next moves → outcome follows who acts **first**
- **R1** — Ending on “one missing detail” ask (question or “I need X”) → valid `clarify_with_patient`
- **D10** — Billing as **main topic** or charge **dispute** → drop (not in SFT). A balance hold that only blocks booking is **not** drift

Full system text: `data/sft/system_prompt.txt` (use the **same** string at inference).

---

## 5. Training input format

Each SFT line:

```json
{
  "id": "HC-0001",
  "messages": [
    {"role": "system", "content": "<contents of system_prompt.txt>"},
    {"role": "user", "content": "Transcript:\nAgent: ...\nCaller: ..."},
    {"role": "assistant", "content": "{...labels JSON...}"}
  ]
}
```

- User transcript = **`transcript` (noisy / ASR-like)**, not `transcript_clean`
- Speakers labelled **`Agent:` / `Caller:`** (not Patient)
- Compatible with **MLX-LM (Mac)** and **Unsloth / Axolotl (4090)**

---

## 6. How to train & evaluate

### Train

1. Copy `data/sft/` to the fine-tune machine (or mount the repo).
2. Fine-tune on `train.jsonl` only.
3. Early-stop / checkpoint select on `val.jsonl`.
4. Keep system prompt identical to `system_prompt.txt`.

### Evaluate (report `test_iid` and `test_novel` separately)

```powershell
python eval/score.py --gold data/sft/test_iid.jsonl --pred preds_iid.jsonl --split-name test_iid --out reports/score_test_iid.json
python eval/score.py --gold data/sft/test_novel.jsonl --pred preds_novel.jsonl --split-name test_novel --out reports/score_test_novel.json
```

Prediction line shape:

```json
{"id": "HC-0001", "prediction": { "intent": "...", "secondary_intents": [], "outcome": "...", "next_step": "...", "next_step_clear": true, "sentiment": "...", "disposition_code": "...", "summary": "..." }}
```

### Scoring rules (in `eval/score.py`)

- Accuracy + macro-F1 for `intent`, `outcome`, `next_step`, `sentiment`
- **`next_step` accuracy only where gold `next_step_clear = true`**
- Precision / recall for predicting `next_step_clear = false`
- Per-label next_step scores (watch low-support labels)
- Invalid JSON rate
- Summary C2-lite (invented `$` amounts)

**Alert:** if the model predicts `next_step_clear = false` at &gt; 1.5× the test-set rate (~3%), treat it as a catch-all and investigate.

---

## 7. Path to this version (short)

| Version | Stable n | Change |
|---|---|---|
| v2 | 1,771 | Clarify / summary / sentiment audit fixes |
| v3 | 2,023 | `next_step_clear`; quarantine mark; promote 252 |
| v4 | 1,935 | R1 + REVIEW promotes; D10 sweep (−98 drift) |
| **v4.1** | **1,941** | D10R: restore 9 balance-holds; drop 3 true disputes; SFT export |

---

## 8. File index

| Path | Use |
|---|---|
| `reports/gecx_stable_v4_2.jsonl` | Full labelled stable set |
| `reports/gecx_quarantine_v4_2.jsonl` | Drops / quarantine (never train) |
| `reports/stable_audit_v4_2.md` | v4.2 DISP + export + eval self-test |
| `reports/stable_audit_v4_1.md` | Label support tables (still useful) |
| `reports/nsc_review_v4.md` | 79 optional NSC decisions for Nikhil |
| `data/sft/train.jsonl` | **Train** |
| `data/sft/val.jsonl` | Validation |
| `data/sft/test_iid.jsonl` | IID test |
| `data/sft/test_novel.jsonl` | Novel / held-out sub-intent test |
| `data/sft/system_prompt.txt` | System prompt |
| `data/sft/label_schema.json` | Schema for validation |
| `eval/score.py` | Scoring script |
| `taxonomy.yaml` | Canonical enums + definitions |

---

## 9. Reviewer sign-off

- [ ] Split counts understood (1,941 = train **and** eval)
- [ ] Will not train on `test_*` or quarantine
- [ ] System prompt locked for train + inference
- [ ] Eval will report IID and novel separately; next_step gated on `next_step_clear`
- [ ] Optional later: fill `nsc_review_v4.md` decisions (`NSC-H`)

**Signed off for training:** _________________ **Date:** _________
