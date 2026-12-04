#!/usr/bin/env python3
"""Write reports/pub/seeds_ci.md from 3-seed score JSONs."""
from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "reports" / "pub"
OUT = PUB / "seeds_ci.md"

SEEDS = [3407, 4242, 7777]
FIELDS = ["intent", "outcome", "next_step", "sentiment"]
SPLITS = ["test_iid", "test_novel"]


def find_score(seed: int, split: str) -> Path | None:
    candidates = [
        PUB / "scores" / f"runB_seed{seed}_{split}_score.json",
        ROOT / "reports" / f"runB_seed{seed}_{split}_score.json",
    ]
    if seed == 4242:
        candidates.extend(
            [
                PUB / "scores" / f"runB_winner_{split}_score.json",
                ROOT / "reports" / f"runB_winner_{split}_score.json",
                ROOT / "reports" / f"runB_final_lr2e-4_seed4242_{split}_score.json",
            ]
        )
    for p in candidates:
        if p.exists():
            return p
    return None


def field_acc_f1(rep: dict, field: str) -> tuple[float | None, float | None]:
    f = (rep.get("fields") or {}).get(field) or {}
    acc = f.get("accuracy")
    mf1 = f.get("macro_f1")
    return (
        float(acc) if acc is not None else None,
        float(mf1) if mf1 is not None else None,
    )


def mean_std(vals: list[float]) -> tuple[float | None, float | None]:
    vals = [v for v in vals if v is not None]
    if not vals:
        return None, None
    if len(vals) == 1:
        return vals[0], 0.0
    return statistics.mean(vals), statistics.stdev(vals)


def fmt(x, nd=4):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{x:.{nd}f}"


def main() -> int:
    data = {}
    missing = []
    for split in SPLITS:
        data[split] = {}
        for seed in SEEDS:
            path = find_score(seed, split)
            if path is None:
                missing.append(f"seed{seed}/{split}")
                data[split][seed] = None
                continue
            data[split][seed] = {
                "path": str(path),
                "rep": json.loads(path.read_text(encoding="utf-8")),
            }

    lines = []
    have_all = not missing
    headline_bits = []
    if have_all:
        for field in ("next_step", "outcome"):
            accs = []
            for seed in SEEDS:
                acc, _ = field_acc_f1(data["test_iid"][seed]["rep"], field)
                accs.append(acc)
            m, s = mean_std(accs)
            headline_bits.append(f"test_iid {field} acc {fmt(m)}±{fmt(s)}")
    lines.append(
        "**What:** Phase 3 — three seeds (3407, 4242, 7777) with winner config (lr 2e-4, 3 epochs).  \n"
        f"**Headline:** {'; '.join(headline_bits) if headline_bits else 'scores incomplete'}.  \n"
        "**Caveat:** Seed **4242 was selected on val-64**; quote the **3-seed mean**, not 4242 alone."
    )
    lines.append("")
    lines.append("# Seeds and confidence intervals — Phase 3")
    lines.append("")
    if missing:
        lines.append(f"**Missing artifacts:** {', '.join(missing)}")
        lines.append("")

    lines.append("## Setup")
    lines.append("")
    lines.append("| Item | Value |")
    lines.append("|---|---|")
    lines.append("| Config | lr `2e-4`, 3 epochs, same LoRA as Run B winner |")
    lines.append("| Seeds | 3407, 4242, 7777 |")
    lines.append("| Selection | 4242 chosen on val-64 combo (outcome+next_step macro-F1) |")
    lines.append("| Quote | **3-seed mean ± std** on held-out tests |")
    lines.append("")

    for split in SPLITS:
        lines.append(f"## {split}")
        lines.append("")
        lines.append("| Field | seed3407 acc / F1 | seed4242 acc / F1 | seed7777 acc / F1 | mean±std acc | mean±std F1 |")
        lines.append("|---|---|---|---|---|---|")
        for field in FIELDS:
            cells = []
            accs, f1s = [], []
            for seed in SEEDS:
                entry = data[split].get(seed)
                if not entry:
                    cells.append("—")
                    accs.append(None)
                    f1s.append(None)
                    continue
                acc, mf1 = field_acc_f1(entry["rep"], field)
                cells.append(f"{fmt(acc)} / {fmt(mf1)}")
                accs.append(acc)
                f1s.append(mf1)
            ma, sa = mean_std([a for a in accs if a is not None])
            mf, sf = mean_std([a for a in f1s if a is not None])
            # if some missing, mean over available
            ma, sa = mean_std(accs)
            mf, sf = mean_std(f1s)
            lines.append(
                f"| {field} | {cells[0]} | {cells[1]} | {cells[2]} | "
                f"{fmt(ma)}±{fmt(sa)} | {fmt(mf)}±{fmt(sf)} |"
            )
        lines.append("")

        # Bootstrap CIs for shipped model (4242) if present
        entry = data[split].get(4242)
        if entry:
            boot = entry["rep"].get("bootstrap_95") or {}
            lines.append(f"### Shipped seed 4242 bootstrap 95% (for reference) — {split}")
            lines.append("")
            lines.append("| Field | accuracy CI | macro-F1 CI |")
            lines.append("|---|---|---|")
            for field in FIELDS:
                b = boot.get(field) or {}
                acc_ci = b.get("accuracy") or b.get("acc") or {}
                f1_ci = b.get("macro_f1") or {}
                if isinstance(acc_ci, dict):
                    a_lo, a_hi = acc_ci.get("lo"), acc_ci.get("hi")
                else:
                    a_lo = a_hi = None
                if isinstance(f1_ci, dict):
                    f_lo, f_hi = f1_ci.get("lo"), f1_ci.get("hi")
                else:
                    f_lo = f_hi = None
                # alternate key shapes from score.py
                if a_lo is None and "accuracy_lo" in b:
                    a_lo, a_hi = b.get("accuracy_lo"), b.get("accuracy_hi")
                if f_lo is None and "macro_f1_lo" in b:
                    f_lo, f_hi = b.get("macro_f1_lo"), b.get("macro_f1_hi")
                lines.append(
                    f"| {field} | [{fmt(a_lo)}, {fmt(a_hi)}] | [{fmt(f_lo)}, {fmt(f_hi)}] |"
                )
            lines.append("")

    lines.append("## Note on selection")
    lines.append("")
    lines.append(
        "Seed **4242** was the Run B winner on the val-64 selection metric. "
        "For publication, prefer the **three-seed mean ± sample std** above; "
        "do not treat 4242 alone as an unbiased estimate of the recipe."
    )
    lines.append("")
    lines.append("## Artifacts")
    lines.append("")
    lines.append("| Seed | split | score path |")
    lines.append("|---|---|---|")
    for split in SPLITS:
        for seed in SEEDS:
            entry = data[split].get(seed)
            lines.append(
                f"| {seed} | {split} | `{entry['path'] if entry else 'MISSING'}` |"
            )
    lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT)
    if missing:
        print("MISSING", missing)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
