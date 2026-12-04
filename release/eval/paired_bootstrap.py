#!/usr/bin/env python3
"""Paired bootstrap helper: model A vs model B on the same gold examples.

Usage:
  python eval/paired_bootstrap.py \\
    --gold data/sft/test_iid.jsonl \\
    --pred-a reports/runB_winner_test_iid_preds.jsonl \\
    --pred-b reports/run0_baseline_test_iid_preds.jsonl \\
    --field next_step --metric accuracy
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score import (  # noqa: E402
    gold_from_example,
    load_jsonl,
    paired_bootstrap_diff,
    pred_from_row,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True)
    ap.add_argument("--pred-a", required=True)
    ap.add_argument("--pred-b", required=True)
    ap.add_argument("--field", default="next_step")
    ap.add_argument("--metric", default="accuracy", choices=["accuracy", "macro_f1"])
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    gold = load_jsonl(Path(args.gold))
    pred_a = {r["id"]: r for r in load_jsonl(Path(args.pred_a)) if "id" in r}
    pred_b = {r["id"]: r for r in load_jsonl(Path(args.pred_b)) if "id" in r}

    yt, ya, yb = [], [], []
    for gex in gold:
        gid = gex["id"]
        if gid not in pred_a or gid not in pred_b:
            continue
        pa, ea = pred_from_row(pred_a[gid])
        pb, eb = pred_from_row(pred_b[gid])
        if ea or eb or pa is None or pb is None:
            continue
        gold_obj = gold_from_example(gex)
        yt.append(str(gold_obj.get(args.field)))
        ya.append(str(pa.get(args.field)))
        yb.append(str(pb.get(args.field)))

    result = paired_bootstrap_diff(
        yt, ya, yb, metric=args.metric, n_boot=args.n_boot, seed=args.seed
    )
    result["field"] = args.field
    result["n_paired"] = len(yt)
    result["pred_a"] = args.pred_a
    result["pred_b"] = args.pred_b
    print(json.dumps(result, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
