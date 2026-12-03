#!/usr/bin/env python3
"""Build data/sft_v1/ from gecx_stable_1782.jsonl intersected with v4.2 split IDs.

v1 labels: original next_step, sentiment, summary (no next_step_clear).
Uses v4.2 transcripts for matched IDs so the text matches the ablation pair.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STABLE = ROOT / "reports" / "gecx_stable_1782.jsonl"
SFT = ROOT / "data" / "sft"
OUT = ROOT / "data" / "sft_v1"

SYSTEM_V1 = """You extract post-call labels from a clinic phone transcript.
Return one compact JSON object with keys in this exact order:
intent, secondary_intents, outcome, next_step, sentiment, disposition_code, summary.
disposition_code = intent prefix (APPT, RX, BILL, REF, INS) + "_" + outcome in upper case, e.g. APPT_CALLBACK_NEEDED.
intent enum: appointment_scheduling, prescription_refill, billing, referral, insurance
outcome enum: resolved, callback_needed, escalated, transferred, patient_action_required
next_step enum: none, call_patient_when_slot_opens, send_appointment_confirmation, send_refill_to_pharmacy, submit_prior_auth, route_to_nurse, provider_review_required, send_itemized_statement, set_up_payment_plan, open_billing_dispute, resubmit_claim_to_insurance, follow_up_with_specialist_office, request_medical_records, verify_coverage_with_payer, update_insurance_on_file, patient_to_contact_insurer, patient_to_contact_other_party, patient_to_call_back_with_info, clinic_to_call_back, clarify_with_patient
sentiment enum: positive, neutral, negative
secondary_intents: array of secondary intent strings (may be empty).
summary: short factual summary of what was said and how the call ended. Do not invent amounts, payers, meds, or providers not said on the call.
Rules:
- D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).
- D9: When both sides have a next move, outcome follows who must act first (patient supplies info first → patient_action_required; clinic acts first → callback_needed).
- R1: An agent asking for one specific missing detail (question or 'I need X') is a valid ending → clarify_with_patient.
- Sentiment from the caller's last turns only."""


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def user_transcript_from_v4(row: dict) -> str:
    for m in row.get("messages", []):
        if m.get("role") == "user":
            return m.get("content", "")
    raise KeyError(f"no user message in {row.get('id')}")


def assistant_v1(expected: dict) -> str:
    obj = {
        "intent": expected.get("intent"),
        "secondary_intents": expected.get("secondary_intents") or [],
        "outcome": expected.get("outcome"),
        "next_step": expected.get("next_step"),
        "sentiment": expected.get("sentiment"),
        "disposition_code": expected.get("disposition_code"),
        "summary": expected.get("summary"),
    }
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def main() -> int:
    stable_by_id = {}
    for row in load_jsonl(STABLE):
        stable_by_id[row["id"]] = row

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "system_prompt.txt").write_text(SYSTEM_V1 + "\n", encoding="utf-8")

    report = {"source_stable": str(STABLE), "splits": {}}

    for split in ("train", "val"):
        v4_rows = load_jsonl(SFT / f"{split}.jsonl")
        v4_ids = [r["id"] for r in v4_rows]
        inter = [i for i in v4_ids if i in stable_by_id]
        missing = [i for i in v4_ids if i not in stable_by_id]
        out_rows = []
        for row in v4_rows:
            eid = row["id"]
            if eid not in stable_by_id:
                continue
            expected = stable_by_id[eid].get("expected_output") or {}
            user = user_transcript_from_v4(row)
            out_rows.append(
                {
                    "id": eid,
                    "messages": [
                        {"role": "system", "content": SYSTEM_V1},
                        {"role": "user", "content": user},
                        {"role": "assistant", "content": assistant_v1(expected)},
                    ],
                }
            )
        out_path = OUT / f"{split}.jsonl"
        with out_path.open("w", encoding="utf-8") as f:
            for r in out_rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        report["splits"][split] = {
            "v4_count": len(v4_ids),
            "intersection_count": len(inter),
            "missing_from_stable": len(missing),
            "written": len(out_rows),
            "out": str(out_path),
        }
        print(
            f"{split}: v4={len(v4_ids)} intersection={len(inter)} "
            f"missing={len(missing)} written={len(out_rows)}"
        )

    meta_path = OUT / "build_report.json"
    meta_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("wrote", meta_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
