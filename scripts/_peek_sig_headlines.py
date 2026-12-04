#!/usr/bin/env python3
import json
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "reports" / "pub" / "scores" / "significance_q8_vs_gemini.json"
d = json.loads(p.read_text(encoding="utf-8"))
print("HEADLINES")
for k, v in d["headlines"].items():
    print(k, ":", v)
print("INVALID")
for k in sorted(d["invalid_rates"]):
    ir = d["invalid_rates"][k]
    print(k + ":", str(ir["invalid"]) + "/" + str(ir["n"]), "=", round(ir["rate"], 4))
rows = [
    r
    for r in d["q8_vs_gemini"]
    if r.get("split") == "test_novel"
    and r.get("available")
    and r.get("field") in ("next_step", "outcome")
]
print("NOVEL Q8 highlights")
for r in rows:
    mb = r.get("model_b", "")
    if "few_shot" in mb or mb.endswith("/zero_shot"):
        if "thinking" in mb:
            continue
        print(
            r["field"],
            mb,
            "dacc",
            r["delta_acc"],
            "verdict",
            r["verdict"],
            "acc_a",
            r["acc_a"],
            "acc_b",
            r["acc_b"],
        )
