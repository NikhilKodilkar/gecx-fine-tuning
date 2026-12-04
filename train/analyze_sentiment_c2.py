#!/usr/bin/env python3
"""Nice-to-have dig: sentiment errors + C2 invented-amount IDs on test_iid."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gold_from_example(ex: dict) -> dict:
    for m in ex.get("messages", []):
        if m.get("role") == "assistant":
            return json.loads(m["content"])
    raise ValueError(ex.get("id"))


def main() -> int:
    gold_rows = [
        json.loads(l)
        for l in (ROOT / "data" / "sft" / "test_iid.jsonl").read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]
    gold_by_id = {r["id"]: gold_from_example(r) for r in gold_rows}

    pred_path = ROOT / "reports" / "runB_winner_test_iid_preds.jsonl"
    preds = [
        json.loads(l) for l in pred_path.read_text(encoding="utf-8").splitlines() if l.strip()
    ]

    sent_conf = Counter()
    sent_errors = []
    for p in preds:
        gid = p["id"]
        g = gold_by_id[gid]
        pred = p.get("prediction") or {}
        gs, ps = g.get("sentiment"), pred.get("sentiment")
        if gs != ps:
            sent_conf[(gs, ps)] += 1
            if len(sent_errors) < 12:
                sent_errors.append({"id": gid, "gold": gs, "pred": ps})

    score = json.loads((ROOT / "reports" / "runB_winner_test_iid_score.json").read_text())
    c2 = score.get("summary_c2_full", {})

    out = {
        "split": "test_iid",
        "n": len(preds),
        "sentiment_accuracy": score["fields"]["sentiment"]["accuracy"],
        "sentiment_confusion_gold_pred": {
            f"{a}->{b}": n for (a, b), n in sent_conf.most_common()
        },
        "sentiment_error_examples": sent_errors,
        "c2_invented_share": c2.get("invented_share"),
        "c2_invented_count": c2.get("invented_count"),
        "c2_by_field": c2.get("by_field"),
        "c2_example_ids": c2.get("example_ids"),
        "notes": [
            "Sentiment is the weakest field after fine-tune; common swaps listed in confusion.",
            "C2 errors are dominated by invented amount strings in summaries.",
        ],
    }
    out_path = ROOT / "reports" / "runB_sentiment_c2_dig.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
