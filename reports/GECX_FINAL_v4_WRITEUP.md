# GECX post-call dataset — final set (v4)

**Date:** 2026-11-25  
**Owner:** Nikhil / Cursor pipeline  
**Training-ready file:** `gecx_stable_v4_1.jsonl` (**1,941** records — train + eval, not train-only)  
**SFT export:** `data/sft/{train,val,test_iid,test_novel}.jsonl` (+ `system_prompt.txt`, `label_schema.json`)  
**Quarantine / drops:** `gecx_quarantine_v4_1.jsonl` (D10 drops; never train)

Transcripts were **never regenerated**. All work from v2→v4 was relabelling, schema fields, scenario sync, promotion/drop decisions, and short LLM judge passes.

---

## 1. What this set is for

Fine-tuning a post-call labeler that, given a clinic phone transcript, predicts:

| Field | Notes |
|---|---|
| `intent` | appointments / refill / billing / referral / insurance |
| `outcome` | resolved, callback_needed, patient_action_required, escalated, transferred |
| `next_step` | taxonomy enum (incl. clarify / patient callback / clinic callback, etc.) |
| `next_step_clear` | **new in v3+** — `false` only when the agent leaves ownership uncertain *and* makes no concrete commitment |
| `sentiment` | from caller's last turns |
| `summary` | spoken facts only; no invented constraints |

Use **only** records with `meta.quarantine !== true` and `accepted !== false`. The SFT export guard enforces this.

---

## 2. Final counts

### Stable (`gecx_stable_v4_1.jsonl`) — 1,941 (train + eval)

| Split | Count |
|---|---|
| train | 1,302 |
| val | 192 |
| test_iid | 184 |
| test_novel | 205 |
| unassigned_held_out | 58 (not exported) |

| Intent | Count |
|---|---|
| appointment_scheduling | 695 |
| prescription_refill | 327 |
| billing | 322 |
| referral | 313 |
| insurance | 278 |

| Metric | Value |
|---|---|
| `next_step_clear = false` | 61 (3.2%) |
| `clarify_with_patient` | 48 (2.5%) — thin by design after stricter definition; next gen targets 8–12% |

### Quarantine (`gecx_quarantine_v4.jsonl`)

| Status | Count |
|---|---|
| Still quarantined (`quarantine=true`, `accepted=false`) | 125 |
| Of which `drop_reason = D10` (cancel/scheduling → billing drift) | 125 |
| Promoted copies still in file (`quarantine=false`) for audit trail | 256 |

**Do not train on quarantined rows.**

---

## 3. Path from raw → v4 (short history)

| Version | Stable | What happened |
|---|---|---|
| Baseline → v2 | 1,771 | Path-1 audit: clarify without question fixed, invented summaries cleared, sentiment/next-step relabels, change log |
| v2 → v3 | 2,023 | `next_step_clear` labelled; quarantine marked; scenario synced to labels; 252 promoted from quarantine |
| v3 → v4 | **1,935** | R1 + REVIEW promotions (+10); D8 scenario intent sync (4); D10 sweep removed 98 appointment drift calls from stable |

Net vs early accepted sets: cleaner labels, clearer next-step ownership, and cancel→billing junk held out of train.

---

## 4. Label rules that matter (v4)

- **D8** — Prior auth for a medication → `insurance` / `preauth_status` (scenario.intent synced).
- **D9** — When both sides have a next move, outcome follows who acts **first**.
- **D10** — Appointment/cancellation call that drifts into a billing dispute → drop (`call_quality_ok` false).
- **R1** — Ending on an agent ask for one missing detail (question or “I need X”) is a **valid** complete call → `clarify_with_patient`. Do not drop for “incomplete ending” alone.
- **`next_step_clear = false`** only when ownership is explicitly uncertain **and** there is no concrete commitment. Always still fill a best-guess `next_step`.

---

## 5. Acceptance (v4) — all green

| Check | Result |
|---|---|
| Scenario vs `expected_output` mismatches | **0** |
| C2 invented summary values | **0** (prior pass; no transcript regen) |
| Non-D10 quarantine drops | **0** |
| REVIEW bucket | **0** (all 4 resolved) |
| Held-out sub_intent in train | **0** |
| Quarantined IDs in SFT-eligible export | **0** |
| Confirmed D10 drift left in stable | **0** |
| D10 low-confidence left for Nikhil | **0** |
| `next_step_clear` present | **100%** |
| `next_step_clear = false` share | **3.2%** (≤12%) |

---

## 6. What still needs Nikhil (non-blocking for a first fine-tune)

`nsc_review_v4.md` — **79** low-confidence `next_step_clear` calls.  
Format: ID, labels, evidence quote, last 6 turns, blank `Decision:` line.  
Apply later with check_id `NSC-H`. Safe to train now; these are borderline clarity flags, not broken transcripts.

C3a sentiment leftovers (11) were signed off as-is in the v3 review.

---

## 7. Code / pipeline (confirmed in repo)

- SFT export refuses `meta.quarantine` / `accepted=false` (`gen/split.ts`)
- Validator: LLM “asks for one detail” judge for clarify; `?` is warning-only (`gen/validate.ts`)
- Generator: agent/caller name pools; ambiguous → `next_step_clear=false`; clarify may be statement-form (`gen/generate_calls.ts`, `sample_scenarios.ts`)
- Label guide includes D8–D10 + R1 (`prompts/label_guide_v3.md`)

---

## 8. Files in this pack

| File | Role |
|---|---|
| `gecx_stable_v4.jsonl` | **Train / eval source of truth** (1,935) |
| `gecx_quarantine_v4.jsonl` | Quarantine + D10 drops + promoted audit trail |
| `stable_audit_v4.md` | Acceptance table + D10 ID list |
| `nsc_review_v4.md` | 79 NSC decisions for Nikhil |
| `GECX_FINAL_v4_WRITEUP.md` | This write-up |
| `issues_v3.json` | Last deterministic audit snapshot before D10 (reference) |

---

## 9. Recommended next step

1. Fine-tune on stable v4 train/val (exclude quarantine via export helper).  
2. Evaluate next-step accuracy **only where `next_step_clear = true`**; track precision/recall for `clear = false`.  
3. Return NSC decisions when ready; apply `NSC-H` without regenerating transcripts.  
4. Next generation run: aim for 8–12% true `clarify_with_patient` and keep name-pool diversity.
