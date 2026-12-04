#!/usr/bin/env python3
"""Post-export SFT checks. Fails on any error.

Usage: python scripts/check_sft.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SFT = ROOT / "data" / "sft"
STABLE = ROOT / "reports" / "gecx_stable_v4_2.jsonl"
SPLITS = ["train", "val", "test_iid", "test_novel"]
KEY_ORDER = [
    "intent",
    "secondary_intents",
    "outcome",
    "next_step",
    "next_step_clear",
    "sentiment",
    "disposition_code",
    "summary",
]


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def format_transcript(turns: list[dict]) -> str:
    lines = []
    for t in turns:
        who = "Agent" if t.get("speaker") == "agent" else "Caller"
        lines.append(f"{who}: {t.get('text', '')}")
    return "Transcript:\n" + "\n".join(lines)


def main() -> int:
    system_prompt = (SFT / "system_prompt.txt").read_text(encoding="utf-8")
    schema = json.loads((SFT / "label_schema.json").read_text(encoding="utf-8"))
    disp_enum = set(schema["properties"]["disposition_code"]["enum"])
    if len(disp_enum) != 25:
        print(f"FAIL: disposition enum size {len(disp_enum)} != 25")
        return 1

    stable_by_id = {r["id"]: r for r in load_jsonl(STABLE)}
    errors: list[str] = []
    spot: list[str] = ["# SFT spot-check", ""]
    counts: dict[str, int] = {}
    rng = random.Random(42)

    for split in SPLITS:
        path = SFT / f"{split}.jsonl"
        rows = load_jsonl(path)
        counts[split] = len(rows)
        sample = rows if len(rows) <= 3 else rng.sample(rows, 3)
        spot.append(f"## {split} (n={len(rows)})")
        spot.append("")
        for ex in sample:
            spot.append(f"### {ex['id']}")
            spot.append("```json")
            spot.append(json.dumps(ex, indent=2, ensure_ascii=False)[:4000])
            spot.append("```")
            spot.append("")

        for ex in rows:
            eid = ex.get("id", "?")
            msgs = ex.get("messages")
            if not isinstance(msgs, list) or len(msgs) != 3:
                errors.append(f"{split}/{eid}: messages length != 3")
                continue
            roles = [m.get("role") for m in msgs]
            if roles != ["system", "user", "assistant"]:
                errors.append(f"{split}/{eid}: roles {roles}")
            if msgs[0].get("content") != system_prompt:
                errors.append(f"{split}/{eid}: system prompt mismatch")
            user = msgs[1].get("content", "")
            if not user.startswith("Transcript:\n"):
                errors.append(f"{split}/{eid}: user missing Transcript: prefix")
            if "Patient:" in user:
                errors.append(f"{split}/{eid}: contains Patient: speaker")
            if "Agent:" not in user and "Caller:" not in user:
                errors.append(f"{split}/{eid}: missing Agent:/Caller: labels")

            src = stable_by_id.get(eid)
            if src is None:
                errors.append(f"{split}/{eid}: not in stable v4.2")
            else:
                if src.get("meta", {}).get("quarantine") is True:
                    errors.append(f"{split}/{eid}: quarantined")
                want_user = format_transcript(src.get("transcript") or [])
                if user != want_user:
                    errors.append(f"{split}/{eid}: user transcript != noisy transcript")

            try:
                asst = json.loads(msgs[2].get("content", ""))
            except json.JSONDecodeError as e:
                errors.append(f"{split}/{eid}: assistant JSON {e}")
                continue
            keys = list(asst.keys())
            if keys != KEY_ORDER:
                errors.append(f"{split}/{eid}: key order {keys}")
            if asst.get("disposition_code") not in disp_enum:
                errors.append(f"{split}/{eid}: disposition not in enum")
            # schema enums
            for field in ("intent", "outcome", "next_step", "sentiment"):
                allowed = schema["properties"][field]["enum"]
                if asst.get(field) not in allowed:
                    errors.append(f"{split}/{eid}: {field}={asst.get(field)} not in enum")
            if not isinstance(asst.get("next_step_clear"), bool):
                errors.append(f"{split}/{eid}: next_step_clear not bool")
            # DISP consistency
            PREFIX = {
                "appointment_scheduling": "APPT",
                "prescription_refill": "RX",
                "billing": "BILL",
                "referral": "REF",
                "insurance": "INS",
            }
            want = PREFIX[asst["intent"]] + "_" + asst["outcome"].upper()
            if asst.get("disposition_code") != want:
                errors.append(f"{split}/{eid}: disposition mismatch want {want}")

    spot_path = ROOT / "reports" / "sft_spotcheck.md"
    spot_path.write_text("\n".join(spot), encoding="utf-8")

    report_path = SFT / "export_report.json"
    report = {}
    if report_path.exists():
        report = json.loads(report_path.read_text(encoding="utf-8"))
    report["check_sft"] = {
        "ok": len(errors) == 0,
        "error_count": len(errors),
        "errors_sample": errors[:20],
        "counts": counts,
        "disposition_enum_size": len(disp_enum),
        "spotcheck": str(spot_path.relative_to(ROOT)).replace("\\", "/"),
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if errors:
        print(f"FAIL: {len(errors)} errors")
        for e in errors[:30]:
            print(" ", e)
        return 1
    print(f"PASS: check_sft on {sum(counts.values())} examples; spotcheck → {spot_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
