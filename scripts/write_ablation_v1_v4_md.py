#!/usr/bin/env python3
"""Write reports/pub/ablation_v1_v4.md from v1 vs v4 seed scores."""
from __future__ import annotations

import json
import math
import statistics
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

PUB = ROOT / "reports" / "pub"
OUT = PUB / "ablation_v1_v4.md"
SEEDS = [3407, 4242, 7777]
FIELDS = ["intent", "outcome", "next_step", "sentiment"]
SPLITS = ["test_iid", "test_novel"]
PAIRED_FIELDS = ["next_step", "outcome"]


def mean_std(vals):
    vals = [v for v in vals if v is not None and not (isinstance(v, float) and math.isnan(v))]
    if not vals:
        return None, None
    if len(vals) == 1:
        return vals[0], 0.0
    return statistics.mean(vals), statistics.stdev(vals)


def fmt(x, nd=4):
    if x is None:
        return "—"
    return f"{x:.{nd}f}"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def v4_score_path(seed: int, split: str) -> Path | None:
    cands = [
        PUB / "scores" / f"runB_seed{seed}_{split}_score.json",
        ROOT / "reports" / f"runB_seed{seed}_{split}_score.json",
    ]
    if seed == 4242:
        cands = [
            PUB / "scores" / f"runB_winner_{split}_score.json",
            ROOT / "reports" / f"runB_winner_{split}_score.json",
        ] + cands
    for p in cands:
        if p.exists():
            return p
    return None


def v1_score_path(seed: int, split: str) -> Path | None:
    p = PUB / "scores" / f"ablation_v1_seed{seed}_{split}_score.json"
    return p if p.exists() else None


def pred_path(kind: str, seed: int, split: str) -> Path | None:
    if kind == "v1":
        p = PUB / "preds" / f"ablation_v1_seed{seed}_{split}_preds.jsonl"
    else:
        if seed == 4242:
            for cand in [
                PUB / "preds" / f"runB_winner_{split}_preds.jsonl",
                ROOT / "reports" / f"runB_winner_{split}_preds.jsonl",
            ]:
                if cand.exists():
                    return cand
        p = PUB / "preds" / f"runB_seed{seed}_{split}_preds.jsonl"
        if not p.exists():
            p = ROOT / "reports" / f"runB_seed{seed}_{split}_preds.jsonl"
    return p if p.exists() else None


def load_preds(path: Path) -> dict:
    out = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            eid = row.get("id")
            pred = row.get("prediction") or row.get("pred") or {}
            if isinstance(pred, str):
                try:
                    pred = json.loads(pred)
                except Exception:
                    pred = {}
            out[eid] = pred
    return out


def clarify_share(preds: dict) -> float | None:
    if not preds:
        return None
    n = 0
    hit = 0
    for pred in preds.values():
        if not isinstance(pred, dict):
            continue
        n += 1
        if pred.get("next_step") == "clarify_with_patient":
            hit += 1
    return hit / n if n else None


def c2_share(rep: dict) -> float | None:
    c2 = rep.get("summary_c2_full") or {}
    if "invented_share" in c2:
        return float(c2["invented_share"])
    return None


def field_metrics(rep: dict, field: str):
    f = (rep.get("fields") or {}).get(field) or {}
    return f.get("accuracy"), f.get("macro_f1")


def main() -> int:
    build = {}
    br = ROOT / "data" / "sft_v1" / "build_report.json"
    if br.exists():
        build = load_json(br)

    missing = []
    rows = {split: {"v1": {}, "v4": {}} for split in SPLITS}
    for split in SPLITS:
        for seed in SEEDS:
            p4 = v4_score_path(seed, split)
            p1 = v1_score_path(seed, split)
            if p4 is None:
                missing.append(f"v4 seed{seed}/{split}")
            else:
                rows[split]["v4"][seed] = load_json(p4)
            if p1 is None:
                missing.append(f"v1 seed{seed}/{split}")
            else:
                rows[split]["v1"][seed] = load_json(p1)

    # Headline from test_iid next_step mean
    def means(split, kind, field, key):
        vals = []
        for seed in SEEDS:
            rep = rows[split][kind].get(seed)
            if not rep:
                continue
            acc, mf1 = field_metrics(rep, field)
            vals.append(acc if key == "acc" else mf1)
        return mean_std(vals)

    v4_m, v4_s = means("test_iid", "v4", "next_step", "acc")
    v1_m, v1_s = means("test_iid", "v1", "next_step", "acc")

    lines = []
    inter = (build.get("splits") or {}).get("train", {}).get("intersection_count")
    lines.append(
        "**What:** Phase 4 ablation — same winner config × 3 seeds trained on v1 labels "
        f"(intersection train n={inter}) vs v4.2 labels; scored on v4.2 test labels.  \n"
        f"**Headline:** test_iid next_step acc v4 {fmt(v4_m)}±{fmt(v4_s)} vs v1 {fmt(v1_m)}±{fmt(v1_s)}.  \n"
        "**Caveat:** Shared fields only; v1 prompt omits `next_step_clear`. "
        "151 v4.2 train IDs absent from stable_1782 were dropped for v1."
    )
    lines.append("")
    lines.append("# Data-cleaning ablation (v1 vs v4) — Phase 4")
    lines.append("")
    if missing:
        lines.append(f"**Missing:** {', '.join(missing)}")
        lines.append("")

    lines.append("## Data")
    lines.append("")
    lines.append("| Split | v4.2 count | intersection with stable_1782 | written |")
    lines.append("|---|---:|---:|---:|")
    for split, info in (build.get("splits") or {}).items():
        lines.append(
            f"| {split} | {info.get('v4_count')} | {info.get('intersection_count')} | {info.get('written')} |"
        )
    lines.append("")
    lines.append(
        "v1 labels from `reports/gecx_stable_1782.jsonl` `expected_output` "
        "(original next_step / sentiment / summary; no `next_step_clear`). "
        "Transcripts taken from v4.2 SFT rows for matched IDs."
    )
    lines.append("")

    for split in SPLITS:
        lines.append(f"## {split} — mean ± std over seeds")
        lines.append("")
        lines.append("| Field | v4 mean±std acc | v4 F1 | v1 mean±std acc | v1 F1 | Δacc (v4−v1) |")
        lines.append("|---|---|---|---|---|---|")
        for field in FIELDS:
            v4a, v4as = means(split, "v4", field, "acc")
            v4f, v4fs = means(split, "v4", field, "f1")
            v1a, v1as = means(split, "v1", field, "acc")
            v1f, v1fs = means(split, "v1", field, "f1")
            delta = None if v4a is None or v1a is None else v4a - v1a
            lines.append(
                f"| {field} | {fmt(v4a)}±{fmt(v4as)} | {fmt(v4f)}±{fmt(v4fs)} | "
                f"{fmt(v1a)}±{fmt(v1as)} | {fmt(v1f)}±{fmt(v1fs)} | {fmt(delta)} |"
            )
        lines.append("")

        # clarify + C2
        clar_v4, clar_v1, c2_v4, c2_v1 = [], [], [], []
        for seed in SEEDS:
            pp4 = pred_path("v4", seed, split)
            pp1 = pred_path("v1", seed, split)
            if pp4:
                clar_v4.append(clarify_share(load_preds(pp4)))
            if pp1:
                clar_v1.append(clarify_share(load_preds(pp1)))
            if seed in rows[split]["v4"]:
                c2_v4.append(c2_share(rows[split]["v4"][seed]))
            if seed in rows[split]["v1"]:
                c2_v1.append(c2_share(rows[split]["v1"][seed]))
        m4, s4 = mean_std(clar_v4)
        m1, s1 = mean_std(clar_v1)
        c4, cs4 = mean_std(c2_v4)
        c1, cs1 = mean_std(c2_v1)
        lines.append("| Extra | v4 mean±std | v1 mean±std |")
        lines.append("|---|---|---|")
        lines.append(f"| share `clarify_with_patient` | {fmt(m4)}±{fmt(s4)} | {fmt(m1)}±{fmt(s1)} |")
        lines.append(f"| C2-full invented rate | {fmt(c4)}±{fmt(cs4)} | {fmt(c1)}±{fmt(cs1)} |")
        lines.append("")

    # Disagreement examples (seed 4242 test_iid)
    lines.append("## Example disagreements (seed 4242, test_iid)")
    lines.append("")
    gold_by_id = {}
    gold_path = ROOT / "data" / "sft" / "test_iid.jsonl"
    with gold_path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            gold = None
            for m in row["messages"]:
                if m.get("role") == "assistant":
                    gold = json.loads(m["content"])
            gold_by_id[row["id"]] = gold

    p4 = pred_path("v4", 4242, "test_iid")
    p1 = pred_path("v1", 4242, "test_iid")
    examples = []
    if p4 and p1:
        preds4 = load_preds(p4)
        preds1 = load_preds(p1)
        candidates = []
        for eid in sorted(set(preds4) & set(preds1)):
            a = preds4[eid]
            b = preds1[eid]
            if not isinstance(a, dict) or not isinstance(b, dict):
                continue
            diffs = []
            for field in ("next_step", "outcome", "sentiment", "intent"):
                if a.get(field) != b.get(field):
                    diffs.append(field)
            if not diffs:
                continue
            g = gold_by_id.get(eid) or {}
            # Prefer next_step disagreements that illustrate clarify collapse
            priority = 0
            if "next_step" in diffs:
                priority += 2
            if a.get("next_step") != "clarify_with_patient" and b.get("next_step") == "clarify_with_patient":
                priority += 3
            if "outcome" in diffs:
                priority += 1
            candidates.append((priority, eid, diffs, g, a, b))
        candidates.sort(key=lambda t: (-t[0], t[1]))
        for _, eid, diffs, g, a, b in candidates[:5]:
            examples.append((eid, diffs, g, a, b))
    if not examples:
        lines.append("_No disagreement examples available yet (preds missing)._")
        lines.append("")
    else:
        for eid, diffs, g, a, b in examples:
            lines.append(f"### {eid} (diff on {', '.join(diffs)})")
            lines.append("")
            lines.append("| | next_step | outcome | sentiment |")
            lines.append("|---|---|---|---|")
            lines.append(
                f"| gold (v4.2) | {g.get('next_step')} | {g.get('outcome')} | {g.get('sentiment')} |"
            )
            lines.append(
                f"| v4 model | {a.get('next_step')} | {a.get('outcome')} | {a.get('sentiment')} |"
            )
            lines.append(
                f"| v1 model | {b.get('next_step')} | {b.get('outcome')} | {b.get('sentiment')} |"
            )
            lines.append("")

    # Paired bootstrap: v1 vs matching v4 seed, and vs v4 winner (4242)
    lines.append("## Paired bootstrap (accuracy Δ = v4 − v1)")
    lines.append("")
    lines.append(
        "Positive Δ means v4 wins. Significant if the 95% CI excludes 0. "
        "Also compare each v1 seed against the shipped v4 winner (seed 4242)."
    )
    lines.append("")

    gold_cache = {}
    for split in SPLITS:
        gold_path = ROOT / "data" / "sft" / f"{split}.jsonl"
        gold_cache[split] = load_jsonl(gold_path) if gold_path.exists() else []

    paired_out = PUB / "scores" / "ablation_v1_v4_paired.json"
    paired_results = {"per_seed": {}, "vs_winner": {}}

    def run_paired(gold_rows, path_a, path_b, field: str):
        if path_a is None or path_b is None:
            return None
        pred_a = {r["id"]: r for r in load_jsonl(path_a) if "id" in r}
        pred_b = {r["id"]: r for r in load_jsonl(path_b) if "id" in r}
        yt, ya, yb = [], [], []
        for gex in gold_rows:
            gid = gex["id"]
            if gid not in pred_a or gid not in pred_b:
                continue
            pa, ea = pred_from_row(pred_a[gid])
            pb, eb = pred_from_row(pred_b[gid])
            if ea or eb or pa is None or pb is None:
                continue
            gold_obj = gold_from_example(gex)
            yt.append(str(gold_obj.get(field)))
            ya.append(str(pa.get(field)))
            yb.append(str(pb.get(field)))
        if not yt:
            return None
        res = paired_bootstrap_diff(yt, ya, yb, metric="accuracy", n_boot=1000, seed=0)
        res["field"] = field
        res["n_paired"] = len(yt)
        return res

    for split in SPLITS:
        lines.append(f"### {split} — per-seed v4 vs v1")
        lines.append("")
        lines.append("| Seed | Field | Δacc | 95% CI | sig? | n |")
        lines.append("|---:|---|---:|---|---|---:|")
        paired_results["per_seed"][split] = {}
        for seed in SEEDS:
            paired_results["per_seed"][split][str(seed)] = {}
            pa = pred_path("v4", seed, split)
            pb = pred_path("v1", seed, split)
            for field in PAIRED_FIELDS:
                res = run_paired(gold_cache[split], pa, pb, field)
                if res is None:
                    lines.append(f"| {seed} | {field} | — | — | — | — |")
                    continue
                paired_results["per_seed"][split][str(seed)][field] = res
                lo = res.get("lo")
                hi = res.get("hi")
                diff = res.get("diff_point")
                sig = res.get("significant")
                lines.append(
                    f"| {seed} | {field} | {fmt(diff)} | "
                    f"[{fmt(lo)}, {fmt(hi)}] | {sig} | {res.get('n_paired')} |"
                )
        lines.append("")

        lines.append(f"### {split} — each v1 seed vs v4 winner (4242)")
        lines.append("")
        lines.append("| v1 seed | Field | Δacc (winner−v1) | 95% CI | sig? | n |")
        lines.append("|---:|---|---:|---|---|---:|")
        paired_results["vs_winner"][split] = {}
        pa_w = pred_path("v4", 4242, split)
        for seed in SEEDS:
            paired_results["vs_winner"][split][str(seed)] = {}
            pb = pred_path("v1", seed, split)
            for field in PAIRED_FIELDS:
                res = run_paired(gold_cache[split], pa_w, pb, field)
                if res is None:
                    lines.append(f"| {seed} | {field} | — | — | — | — |")
                    continue
                paired_results["vs_winner"][split][str(seed)][field] = res
                lo = res.get("lo")
                hi = res.get("hi")
                diff = res.get("diff_point")
                sig = res.get("significant")
                lines.append(
                    f"| {seed} | {field} | {fmt(diff)} | "
                    f"[{fmt(lo)}, {fmt(hi)}] | {sig} | {res.get('n_paired')} |"
                )
        lines.append("")

    paired_out.parent.mkdir(parents=True, exist_ok=True)
    paired_out.write_text(json.dumps(paired_results, indent=2), encoding="utf-8")
    lines.append(f"Paired JSON: `{paired_out.relative_to(ROOT).as_posix()}`.")
    lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT)
    print("wrote", paired_out)
    if missing:
        print("MISSING", missing)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
