#!/usr/bin/env python3
import json
from pathlib import Path

d = json.loads(
    (
        Path(__file__).resolve().parents[1]
        / "reports"
        / "pub"
        / "scores"
        / "significance_q8_vs_gemini.json"
    ).read_text(encoding="utf-8")
)
print("invalid_rates Pro-related:")
for k, ir in sorted(d["invalid_rates"].items()):
    if "pro" in k.lower() or k.startswith("Q8"):
        print(k, ir)
print("Q8 vs Pro rows:")
for r in d["q8_vs_gemini"]:
    if "pro" not in str(r.get("model_b", "")).lower() and "pro" not in str(
        r.get("gemini_model", "")
    ).lower():
        continue
    if not r.get("available"):
        print(
            "MISSING",
            r.get("split"),
            r.get("field"),
            r.get("model_b"),
            r.get("reason"),
        )
        continue
    if r.get("field") not in ("next_step", "outcome", "intent"):
        continue
    print(
        r["split"],
        r["field"],
        "dacc",
        r["delta_acc"],
        "verdict",
        r["verdict"],
        "acc_q8",
        r["acc_a"],
        "acc_pro",
        r["acc_b"],
    )
