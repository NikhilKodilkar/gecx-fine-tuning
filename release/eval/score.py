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
import random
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

DISP_PREFIX = {
    "appointment_scheduling": "APPT",
    "prescription_refill": "RX",
    "billing": "BILL",
    "referral": "REF",
    "insurance": "INS",
}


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


def f1_macro(
    y_true: list[str],
    y_pred: list[str],
    exclude: set[str] | None = None,
    labels_from: str = "union",
) -> float:
    """Macro-F1 over a label set.

    labels_from:
      - \"union\": gold ∪ pred (legacy; OOV pred-only classes dilute the mean)
      - \"gold\": gold labels only (invalid/OOV preds still hurt recall/precision of gold classes)
    """
    if labels_from == "gold":
        labels = sorted(set(y_true))
    else:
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
    fields: list[str] | None = None,
    use_said_for_summary: bool = True,
) -> list[str]:
    """Return constraint field names that appear in summary but are not said on the call."""
    if not constraints:
        return []
    spoken = join_turns(transcript_clean)
    bad: list[str] = []
    for field in fields or CONSTRAINT_FIELDS:
        val = constraints.get(field)
        if val is None or val == "":
            continue
        in_summary = said(summary, val) if use_said_for_summary else (str(val).lower() in summary.lower())
        if not in_summary:
            continue
        if not said(spoken, val):
            bad.append(field)
    return bad


def invented_amount_only_naive(
    summary: str,
    constraints: dict | None,
    transcript_clean: list[dict],
) -> list[str]:
    """Legacy amount-only check: plain substring in summary AND transcript (no said())."""
    if not constraints:
        return []
    amount = constraints.get("amount")
    if amount is None or amount == "":
        return []
    spoken = join_turns(transcript_clean)
    a = str(amount)
    if a.lower() in summary.lower() and a.lower() not in spoken.lower():
        return ["amount"]
    return []


def expected_disposition(intent: object, outcome: object) -> str | None:
    if not isinstance(intent, str) or not isinstance(outcome, str):
        return None
    prefix = DISP_PREFIX.get(intent)
    if not prefix:
        return None
    return prefix + "_" + outcome.upper()


def train_label_counts(train_sft: Path | None, field: str) -> Counter:
    counts: Counter = Counter()
    if not train_sft or not train_sft.exists():
        return counts
    for ex in load_jsonl(train_sft):
        gold = gold_from_example(ex)
        counts[str(gold.get(field))] += 1
    return counts


def per_label_table(
    y_true: list[str],
    y_pred: list[str],
    train_counts: Counter,
    low_support_threshold: int = 20,
) -> dict:
    labels = sorted(set(y_true) | set(y_pred))
    out: dict = {}
    for lab in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p == lab)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lab and p == lab)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p != lab)
        support = sum(1 for t in y_true if t == lab)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 0.0 if (prec + rec) == 0 else 2 * prec * rec / (prec + rec)
        train_n = train_counts.get(lab, 0)
        note = ""
        if lab == "resubmit_claim_to_insurance":
            note = "held-out label"
        elif train_n < 5:
            note = f"low train support ({train_n})"
        elif train_n < low_support_threshold:
            note = f"train<{low_support_threshold} ({train_n})"
        out[lab] = {
            "count": support,
            "correct": tp,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "train_count": train_n,
            "note": note,
        }
    return out


def bootstrap_metric_ci(
    y_true: list[str],
    y_pred: list[str],
    n_boot: int = 1000,
    seed: int = 0,
) -> dict:
    """Bootstrap 95% CI for accuracy and macro-F1."""
    n = len(y_true)
    if n == 0:
        return {
            "accuracy": {"point": 0.0, "lo": 0.0, "hi": 0.0},
            "macro_f1": {"point": 0.0, "lo": 0.0, "hi": 0.0},
            "n_boot": n_boot,
        }
    rng = random.Random(seed)
    accs = []
    f1s = []
    idxs = list(range(n))
    for _ in range(n_boot):
        sample = [rng.choice(idxs) for _ in range(n)]
        yt = [y_true[i] for i in sample]
        yp = [y_pred[i] for i in sample]
        accs.append(accuracy(yt, yp))
        f1s.append(f1_macro(yt, yp))
    accs.sort()
    f1s.sort()
    lo_i = int(0.025 * n_boot)
    hi_i = int(0.975 * n_boot)
    if hi_i >= n_boot:
        hi_i = n_boot - 1
    return {
        "accuracy": {
            "point": round(accuracy(y_true, y_pred), 4),
            "lo": round(accs[lo_i], 4),
            "hi": round(accs[hi_i], 4),
        },
        "macro_f1": {
            "point": round(f1_macro(y_true, y_pred), 4),
            "lo": round(f1s[lo_i], 4),
            "hi": round(f1s[hi_i], 4),
        },
        "n_boot": n_boot,
    }


def paired_bootstrap_diff(
    y_true: list[str],
    y_pred_a: list[str],
    y_pred_b: list[str],
    metric: str = "accuracy",
    n_boot: int = 1000,
    seed: int = 0,
    f1_labels_from: str = "gold",
) -> dict:
    """Paired bootstrap of (metric_A - metric_B). Significant if 95% CI excludes 0.

    For macro_f1, default label set is gold-only so pred-only OOV classes do not
    inflate/deflate the macro mean. Invalid/OOV preds still hurt via FN/FP on gold labels.
    """
    n = len(y_true)
    if n == 0 or len(y_pred_a) != n or len(y_pred_b) != n:
        return {"diff_point": 0.0, "lo": 0.0, "hi": 0.0, "significant": False, "metric": metric}

    def metric_fn(yt, yp):
        if metric == "macro_f1":
            return f1_macro(yt, yp, labels_from=f1_labels_from)
        return accuracy(yt, yp)

    point = metric_fn(y_true, y_pred_a) - metric_fn(y_true, y_pred_b)
    rng = random.Random(seed)
    diffs = []
    idxs = list(range(n))
    for _ in range(n_boot):
        sample = [rng.choice(idxs) for _ in range(n)]
        yt = [y_true[i] for i in sample]
        ya = [y_pred_a[i] for i in sample]
        yb = [y_pred_b[i] for i in sample]
        diffs.append(metric_fn(yt, ya) - metric_fn(yt, yb))
    diffs.sort()
    lo_i = int(0.025 * n_boot)
    hi_i = int(0.975 * n_boot)
    if hi_i >= n_boot:
        hi_i = n_boot - 1
    lo, hi = diffs[lo_i], diffs[hi_i]
    return {
        "metric": metric,
        "diff_point": round(point, 4),
        "lo": round(lo, 4),
        "hi": round(hi, 4),
        "significant": not (lo <= 0.0 <= hi),
        "n_boot": n_boot,
    }


def score_split(
    gold_rows: list[dict],
    pred_by_id: dict[str, dict],
    split_name: str,
    stable_by_id: dict[str, dict],
    train_counts_ns: Counter,
    train_counts_outcome: Counter,
    train_counts_sentiment: Counter,
    n_boot: int = 1000,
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

    invented_ids: list[str] = []
    invented_by_field: Counter = Counter()
    invented_details: list[dict] = []
    invented_amount_only_ids: list[str] = []
    scored_summaries = 0
    disp_ok = 0
    disp_scored = 0

    paired_ids: list[str] = []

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

        paired_ids.append(gid)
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

        # Disposition consistency on predicted intent+outcome
        want = expected_disposition(pred.get("intent"), pred.get("outcome"))
        if want is not None:
            disp_scored += 1
            if str(pred.get("disposition_code")) == want:
                disp_ok += 1

        # C2-full
        scored_summaries += 1
        stable = stable_by_id.get(gid, {})
        constraints = (stable.get("scenario") or {}).get("constraints") or {}
        summary = str(pred.get("summary", ""))
        turns = stable.get("transcript_clean") or []
        bad = invented_constraints(summary, constraints, turns)
        if bad:
            invented_ids.append(gid)
            for f in bad:
                invented_by_field[f] += 1
            if len(invented_details) < 20:
                invented_details.append(
                    {
                        "id": gid,
                        "fields": bad,
                        "summary": summary[:400],
                        "constraint_values": {f: constraints.get(f) for f in bad},
                    }
                )
        if invented_amount_only_naive(summary, constraints, turns):
            invented_amount_only_ids.append(gid)

    tp = sum(1 for t, p in zip(next_clear_true, next_clear_pred) if t is False and p is False)
    fp = sum(1 for t, p in zip(next_clear_true, next_clear_pred) if t is True and p is False)
    fn = sum(1 for t, p in zip(next_clear_true, next_clear_pred) if t is False and p is True)
    prec_false = tp / (tp + fp) if (tp + fp) else 0.0
    rec_false = tp / (tp + fn) if (tp + fn) else 0.0

    field_report = {}
    bootstrap = {}
    for f in ["intent", "outcome", "next_step", "sentiment", "disposition_code"]:
        yt = [str(x) for x in field_true[f]]
        yp = [str(x) for x in field_pred[f]]
        field_report[f] = {
            "accuracy": round(accuracy(yt, yp), 4),
            "macro_f1": round(f1_macro(yt, yp), 4),
            "n": len(yt),
        }
        bootstrap[f] = bootstrap_metric_ci(yt, yp, n_boot=n_boot, seed=hash(f) % 10000)

    yt_ns = [str(x) for x in field_true["next_step"]]
    yp_ns = [str(x) for x in field_pred["next_step"]]
    yt_out = [str(x) for x in field_true["outcome"]]
    yp_out = [str(x) for x in field_pred["outcome"]]
    yt_sent = [str(x) for x in field_true["sentiment"]]
    yp_sent = [str(x) for x in field_pred["sentiment"]]

    low_support = sorted([lab for lab, c in train_counts_ns.items() if c < 5])
    next_step_report = {
        "macro_f1_all": round(f1_macro(yt_ns, yp_ns), 4),
    }
    if split_name == "test_novel" or "novel" in split_name:
        next_step_report["macro_f1_excluding_low_train_support"] = round(
            f1_macro(yt_ns, yp_ns, exclude=set(low_support)),
            4,
        )
        next_step_report["excluded_labels_train_lt_5"] = low_support

    per_label_next = per_label_table(yt_ns, yp_ns, train_counts_ns)
    # annotate held-out
    if "resubmit_claim_to_insurance" in per_label_next:
        per_label_next["resubmit_claim_to_insurance"]["note"] = "held-out label"

    invented_share = len(invented_ids) / scored_summaries if scored_summaries else 0.0
    amount_only_share = (
        len(invented_amount_only_ids) / scored_summaries if scored_summaries else 0.0
    )

    return {
        "split": split_name,
        "n_gold": n,
        "missing_predictions": missing,
        "invalid_json": invalid,
        "fields": field_report,
        "bootstrap_95": bootstrap,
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
        "per_label": {
            "next_step": per_label_next,
            "outcome": per_label_table(yt_out, yp_out, train_counts_outcome),
            "sentiment": per_label_table(yt_sent, yp_sent, train_counts_sentiment),
        },
        # keep legacy key for older consumers
        "next_step_per_label": per_label_next,
        "disposition_consistency": {
            "match_share": round(disp_ok / disp_scored, 4) if disp_scored else 0.0,
            "matched": disp_ok,
            "scored": disp_scored,
        },
        "summary_c2_full": {
            "invented_share": round(invented_share, 4),
            "invented_count": len(invented_ids),
            "scored": scored_summaries,
            "by_field": dict(invented_by_field),
            "example_ids": invented_ids[:10],
            "examples": invented_details[:10],
        },
        "summary_c2_amount_only_naive": {
            "invented_share": round(amount_only_share, 4),
            "invented_count": len(invented_amount_only_ids),
            "scored": scored_summaries,
            "example_ids": invented_amount_only_ids[:10],
        },
        "scored_ids": paired_ids,
    }


def print_report(rep: dict) -> None:
    print(f"\n=== {rep['split']} ===")
    print(
        f"gold={rep['n_gold']} missing={rep['missing_predictions']} "
        f"invalid_json={rep['invalid_json']}"
    )
    for f, m in rep["fields"].items():
        ci = rep.get("bootstrap_95", {}).get(f, {})
        acc_ci = ci.get("accuracy", {})
        f1_ci = ci.get("macro_f1", {})
        print(
            f"  {f}: acc={m['accuracy']:.4f} "
            f"[{acc_ci.get('lo', '?')}-{acc_ci.get('hi', '?')}] "
            f"macro_f1={m['macro_f1']:.4f} "
            f"[{f1_ci.get('lo', '?')}-{f1_ci.get('hi', '?')}] n={m['n']}"
        )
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
    dc = rep["disposition_consistency"]
    print(
        f"  disposition consistency: {dc['match_share']:.2%} "
        f"({dc['matched']}/{dc['scored']})"
    )
    c2 = rep["summary_c2_full"]
    print(
        f"  summary C2-full invented: {c2['invented_share']:.2%} "
        f"({c2['invented_count']}/{c2['scored']}) by_field={c2['by_field']} "
        f"examples={c2['example_ids']}"
    )
    c2a = rep.get("summary_c2_amount_only_naive", {})
    if c2a:
        print(
            f"  summary C2 amount-only naive: {c2a['invented_share']:.2%} "
            f"({c2a['invented_count']}/{c2a['scored']})"
        )
    print("  next_step per-label:")
    for lab, m in rep["per_label"]["next_step"].items():
        note = f" ({m['note']})" if m.get("note") else ""
        print(
            f"    {lab}: P={m['precision']:.3f} R={m['recall']:.3f} F1={m['f1']:.3f} "
            f"n={m['count']} train={m['train_count']}{note}"
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True)
    ap.add_argument("--pred", required=True)
    ap.add_argument("--split-name", default=None)
    ap.add_argument("--stable", default=str(ROOT / "reports" / "gecx_stable_v4_2.jsonl"))
    ap.add_argument("--train-sft", default=str(ROOT / "data" / "sft" / "train.jsonl"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--n-boot", type=int, default=1000)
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
    train_path = Path(args.train_sft)
    train_counts_ns = train_label_counts(train_path, "next_step")
    train_counts_outcome = train_label_counts(train_path, "outcome")
    train_counts_sentiment = train_label_counts(train_path, "sentiment")
    split_name = args.split_name or gold_path.stem
    rep = score_split(
        gold,
        pred_by_id,
        split_name,
        stable_by_id,
        train_counts_ns,
        train_counts_outcome,
        train_counts_sentiment,
        n_boot=args.n_boot,
    )
    print_report(rep)
    if args.out:
        # drop long scored_ids from default report file? keep for paired bootstrap helpers
        Path(args.out).write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
