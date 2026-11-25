#!/usr/bin/env python3
"""Score GECX post-call predictions against gold SFT labels.

Usage:
  python eval/score.py --gold data/sft/test_iid.jsonl --pred predictions.jsonl \\
    --stable reports/gecx_stable_v4_2.jsonl --train-sft data/sft/train.jsonl

Prediction JSONL lines:
  {"id":"HC-0001","prediction":{...labels...}}
  or {"id":"HC-0001","messages":[..., {"role":"assistant","content":"{...}"}]}
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_stable import said  # noqa: E402

LABEL_FIELDS = [
    "intent",
    "outcome",
    "next_step",
    "sentiment",
    "next_step_clear",
    "disposition_code",
]

CONSTRAINT_FIELDS = ["medication", "payer", "provider", "amount", "date", "clinic"]


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def gold_from_example(ex: dict) -> dict:
    for m in ex.get("messages", []):
        if m.get("role") == "assistant":
            return json.loads(m["content"])
    raise ValueError(f"no assistant gold for {ex.get('id')}")


def pred_from_row(row: dict) -> tuple[dict | None, str | None]:
    if "prediction" in row and isinstance(row["prediction"], dict):
        return row["prediction"], None
    if "prediction" in row and isinstance(row["prediction"], str):
        try:
            return json.loads(row["prediction"]), None
        except json.JSONDecodeError as e:
            return None, f"invalid_json: {e}"
    for m in row.get("messages", []):
        if m.get("role") == "assistant":
            try:
                return json.loads(m["content"]), None
            except json.JSONDecodeError as e:
                return None, f"invalid_json: {e}"
    return None, "missing_prediction"


def f1_macro(y_true: list[str], y_pred: list[str], exclude: set[str] | None = None) -> float:
    labels = sorted(set(y_true) | set(y_pred))
    if exclude:
        labels = [l for l in labels if l not in exclude]
    if not labels:
        return 0.0
    scores = []
    for lab in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p == lab)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lab and p == lab)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p != lab)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        scores.append(0.0 if (prec + rec) == 0 else 2 * prec * rec / (prec + rec))
    return sum(scores) / len(scores)


def accuracy(y_true: list, y_pred: list) -> float:
    if not y_true:
        return 0.0
    return sum(1 for t, p in zip(y_true, y_pred) if t == p) / len(y_true)


def join_turns(turns: list[dict]) -> str:
    return "\n".join(t.get("text", "") for t in turns)


def invented_constraints(
    summary: str,
    constraints: dict | None,
    transcript_clean: list[dict],
) -> list[str]:
    """Return constraint field names that appear in summary but are not said on the call."""
    if not constraints:
        return []
    spoken = join_turns(transcript_clean)
    bad: list[str] = []
    for field in CONSTRAINT_FIELDS:
        val = constraints.get(field)
        if val is None or val == "":
            continue
        if not said(summary, val):
            continue
        if not said(spoken, val):
            bad.append(field)
    return bad


def train_next_step_counts(train_sft: Path | None) -> Counter:
    counts: Counter = Counter()
    if not train_sft or not train_sft.exists():
        return counts
    for ex in load_jsonl(train_sft):
        gold = gold_from_example(ex)
        counts[str(gold.get("next_step"))] += 1
    return counts


def score_split(
    gold_rows: list[dict],
    pred_by_id: dict[str, dict],
    split_name: str,
    stable_by_id: dict[str, dict],
    train_counts: Counter,
) -> dict:
    n = 0
    invalid = 0
    missing = 0
    field_true: dict[str, list] = defaultdict(list)
    field_pred: dict[str, list] = defaultdict(list)
    next_clear_true: list[bool] = []
    next_clear_pred: list[bool] = []
    next_when_clear_t: list[str] = []
    next_when_clear_p: list[str] = []
    per_label_next: dict[str, Counter] = defaultdict(Counter)

    invented_ids: list[str] = []
    invented_by_field: Counter = Counter()
    scored_summaries = 0

    for gex in gold_rows:
        gid = gex["id"]
        gold = gold_from_example(gex)
        n += 1
        prow = pred_by_id.get(gid)
        if prow is None:
            missing += 1
            continue
        pred, err = pred_from_row(prow)
        if err or pred is None:
            invalid += 1
            continue

        for f in LABEL_FIELDS:
            field_true[f].append(gold.get(f))
            field_pred[f].append(pred.get(f))

        g_clear = bool(gold.get("next_step_clear"))
        p_clear = bool(pred.get("next_step_clear")) if "next_step_clear" in pred else False
        next_clear_true.append(g_clear)
        next_clear_pred.append(p_clear)
        if g_clear:
            next_when_clear_t.append(str(gold.get("next_step")))
            next_when_clear_p.append(str(pred.get("next_step")))

        g_ns = str(gold.get("next_step"))
        p_ns = str(pred.get("next_step"))
        if g_ns == p_ns:
            per_label_next[g_ns]["tp"] += 1
        else:
            per_label_next[g_ns]["fn"] += 1
            per_label_next[p_ns]["fp"] += 1

        # C2-full
        scored_summaries += 1
        stable = stable_by_id.get(gid, {})
        constraints = (stable.get("scenario") or {}).get("constraints") or {}
        # clinic may live under constraints.clinic
        bad = invented_constraints(
            str(pred.get("summary", "")),
            constraints,
            stable.get("transcript_clean") or [],
        )
        if bad:
            invented_ids.append(gid)
            for f in bad:
                invented_by_field[f] += 1

    tp = sum(1 for t, p in zip(next_clear_true, next_clear_pred) if t is False and p is False)
    fp = sum(1 for t, p in zip(next_clear_true, next_clear_pred) if t is True and p is False)
    fn = sum(1 for t, p in zip(next_clear_true, next_clear_pred) if t is False and p is True)
    prec_false = tp / (tp + fp) if (tp + fp) else 0.0
    rec_false = tp / (tp + fn) if (tp + fn) else 0.0

    field_report = {}
    for f in ["intent", "outcome", "next_step", "sentiment", "disposition_code"]:
        yt = [str(x) for x in field_true[f]]
        yp = [str(x) for x in field_pred[f]]
        field_report[f] = {
            "accuracy": round(accuracy(yt, yp), 4),
            "macro_f1": round(f1_macro(yt, yp), 4),
            "n": len(yt),
        }

    yt_ns = [str(x) for x in field_true["next_step"]]
    yp_ns = [str(x) for x in field_pred["next_step"]]
    low_support = sorted([lab for lab, c in train_counts.items() if c < 5])
    next_step_report = {
        "macro_f1_all": round(f1_macro(yt_ns, yp_ns), 4),
    }
    if split_name == "test_novel":
        next_step_report["macro_f1_excluding_low_train_support"] = round(
            f1_macro(yt_ns, yp_ns, exclude=set(low_support)),
            4,
        )
        next_step_report["excluded_labels_train_lt_5"] = low_support

    per_label = {}
    for lab, c in sorted(per_label_next.items()):
        tp_l, fp_l, fn_l = c["tp"], c["fp"], c["fn"]
        prec = tp_l / (tp_l + fp_l) if (tp_l + fp_l) else 0.0
        rec = tp_l / (tp_l + fn_l) if (tp_l + fn_l) else 0.0
        note = ""
        if lab == "resubmit_claim_to_insurance":
            note = "held-out label"
        elif train_counts.get(lab, 0) < 5:
            note = f"low train support ({train_counts.get(lab, 0)})"
        per_label[lab] = {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "support_tp": tp_l,
            "train_count": train_counts.get(lab, 0),
            "note": note,
        }

    invented_share = (
        len(invented_ids) / scored_summaries if scored_summaries else 0.0
    )

    return {
        "split": split_name,
        "n_gold": n,
        "missing_predictions": missing,
        "invalid_json": invalid,
        "fields": field_report,
        "next_step_extra": next_step_report,
        "next_step_when_clear_true": {
            "accuracy": round(accuracy(next_when_clear_t, next_when_clear_p), 4),
            "n": len(next_when_clear_t),
        },
        "next_step_clear_false": {
            "precision": round(prec_false, 4),
            "recall": round(rec_false, 4),
            "tp": tp,
            "fp": fp,
            "fn": fn,
        },
        "next_step_per_label": per_label,
        "summary_c2_full": {
            "invented_share": round(invented_share, 4),
            "invented_count": len(invented_ids),
            "scored": scored_summaries,
            "by_field": dict(invented_by_field),
            "example_ids": invented_ids[:10],
        },
    }


def print_report(rep: dict) -> None:
    print(f"\n=== {rep['split']} ===")
    print(
        f"gold={rep['n_gold']} missing={rep['missing_predictions']} "
        f"invalid_json={rep['invalid_json']}"
    )
    for f, m in rep["fields"].items():
        print(f"  {f}: acc={m['accuracy']:.4f} macro_f1={m['macro_f1']:.4f} n={m['n']}")
    nsc = rep["next_step_when_clear_true"]
    print(f"  next_step | clear=true: acc={nsc['accuracy']:.4f} n={nsc['n']}")
    nf = rep["next_step_clear_false"]
    print(
        f"  next_step_clear=false: P={nf['precision']:.4f} R={nf['recall']:.4f} "
        f"(tp={nf['tp']} fp={nf['fp']} fn={nf['fn']})"
    )
    extra = rep["next_step_extra"]
    print(f"  next_step macro_f1 (all labels): {extra['macro_f1_all']:.4f}")
    if "macro_f1_excluding_low_train_support" in extra:
        print(
            f"  next_step macro_f1 (excl. train<5): "
            f"{extra['macro_f1_excluding_low_train_support']:.4f}"
        )
        print(f"  excluded labels: {extra.get('excluded_labels_train_lt_5')}")
    c2 = rep["summary_c2_full"]
    print(
        f"  summary C2-full invented: {c2['invented_share']:.2%} "
        f"({c2['invented_count']}/{c2['scored']}) by_field={c2['by_field']} "
        f"examples={c2['example_ids']}"
    )
    print("  next_step per-label:")
    for lab, m in rep["next_step_per_label"].items():
        note = f" ({m['note']})" if m.get("note") else ""
        print(
            f"    {lab}: P={m['precision']:.3f} R={m['recall']:.3f} "
            f"train={m['train_count']}{note}"
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--split-name", default=None)
    ap.add_argument("--stable", default=str(ROOT / "reports" / "gecx_stable_v4_2.jsonl"))
    ap.add_argument("--train-sft", default=str(ROOT / "data" / "sft" / "train.jsonl"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    gold_path = Path(args.gold)
    pred_path = Path(args.pred)
    gold = load_jsonl(gold_path)
    pred_rows = load_jsonl(pred_path)
    pred_by_id = {r["id"]: r for r in pred_rows if "id" in r}
    stable_path = Path(args.stable)
    stable_by_id = (
        {r["id"]: r for r in load_jsonl(stable_path)} if stable_path.exists() else {}
    )
    train_counts = train_next_step_counts(Path(args.train_sft))
    split_name = args.split_name or gold_path.stem
    rep = score_split(gold, pred_by_id, split_name, stable_by_id, train_counts)
    print_report(rep)
    if args.out:
        Path(args.out).write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
