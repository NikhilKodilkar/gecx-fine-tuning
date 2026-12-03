#!/usr/bin/env python3
"""Paired significance: Q8_0 / 3-seed v4 vs Gemini (cached preds only).

No API calls. No model loads. CPU-only.

Writes:
  reports/pub/significance_q8_vs_gemini.md
  reports/pub/scores/significance_q8_vs_gemini.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score import (  # noqa: E402
    accuracy,
    f1_macro,
    gold_from_example,
    load_jsonl,
    paired_bootstrap_diff,
    pred_from_row,
)

PUB = ROOT / "reports" / "pub"
PREDS = PUB / "preds"
SCORES = PUB / "scores"
N_BOOT = 10000
SEED = 20261129
INVALID = "__INVALID__"

GEMINI_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.7-flash",
    "gemini-3.1-pro-preview",  # Pro-tier zero_shot; novel blocked by Tier-1 250/day quota
)
# test_iid keeps original-prompt settings (Q8 was trained with system_prompt.txt).
SETTINGS_IID = (
    "zero_shot",
    "few_shot",
    "structured",
    "zero_shot_thinking_default",
)
# test_novel primary: corrected D8 (system_prompt_d8fix.txt). Skip thinking_default.
SETTINGS_NOVEL_PRIMARY = (
    "zero_shot_d8fix",
    "few_shot_d8fix",
    "structured_d8fix",
)
# Appendix: original D8 wording on test_novel (pre-d8fix caches).
SETTINGS_NOVEL_APPENDIX = (
    "zero_shot",
    "few_shot",
    "structured",
    "zero_shot_thinking_default",
)
# Back-compat alias used where a flat list is needed for iteration helpers.
SETTINGS = SETTINGS_IID
SPLITS = ("test_iid", "test_novel")
FIELDS = (
    "intent",
    "outcome",
    "next_step",
    "sentiment",
    "disposition_code",
    "next_step_clear_only",
)


def primary_settings_for_split(split: str) -> tuple[str, ...]:
    if split == "test_novel":
        # Flash: *_d8fix. Pro: zero_shot_d8fix only (no few_shot/structured Pro runs).
        return SETTINGS_NOVEL_PRIMARY
    return SETTINGS_IID


def settings_for_model_split(model: str, split: str) -> tuple[str, ...]:
    if split != "test_novel":
        if model == "gemini-3.1-pro-preview":
            return ("zero_shot",)
        return SETTINGS_IID
    if model == "gemini-3.1-pro-preview":
        return ("zero_shot_d8fix",)
    return SETTINGS_NOVEL_PRIMARY

SEED_PATHS = {
    3407: {
        "test_iid": ROOT / "reports" / "runB_seed3407_test_iid_preds.jsonl",
        "test_novel": ROOT / "reports" / "runB_seed3407_test_novel_preds.jsonl",
    },
    4242: {
        "test_iid": PREDS / "runB_seed4242_test_iid_preds.jsonl",
        "test_novel": PREDS / "runB_seed4242_test_novel_preds.jsonl",
    },
    7777: {
        "test_iid": PREDS / "runB_seed7777_test_iid_preds.jsonl",
        "test_novel": PREDS / "runB_seed7777_test_novel_preds.jsonl",
    },
}

Q8_PATHS = {
    "test_iid": ROOT / "reports" / "runC_q8_0_test_iid_preds.jsonl",
    "test_novel": ROOT / "reports" / "runC_q8_0_test_novel_preds.jsonl",
}


def gemini_pred_path(model: str, setting: str, split: str) -> Path:
    return PREDS / f"gemini_{model}_{setting}_{split}_preds.jsonl"


def load_pred_map(path: Path | None) -> dict[str, dict] | None:
    if path is None or not path.exists():
        return None
    rows = load_jsonl(path)
    return {r["id"]: r for r in rows if "id" in r}


def label_from_pred_row(row: dict | None, field: str) -> tuple[str, bool]:
    """Return (label, is_invalid). Invalid/missing → INVALID sentinel (counts wrong)."""
    if row is None:
        return INVALID, True
    if row.get("invalid") is True:
        return INVALID, True
    pred, err = pred_from_row(row)
    if err or pred is None:
        return INVALID, True
    if field not in pred or pred.get(field) is None:
        return INVALID, True
    return str(pred[field]), False


def align_field(
    gold_rows: list[dict],
    pred_a: dict[str, dict],
    pred_b: dict[str, dict],
    field: str,
    clear_only: bool = False,
) -> dict:
    """Align on all gold IDs. Missing/invalid preds count as wrong (kept)."""
    yt: list[str] = []
    ya: list[str] = []
    yb: list[str] = []
    ids: list[str] = []
    inv_a = 0
    inv_b = 0
    score_field = "next_step" if clear_only else field

    for gex in gold_rows:
        gold = gold_from_example(gex)
        if clear_only and not bool(gold.get("next_step_clear")):
            continue
        gid = gex["id"]
        gval = gold.get(score_field)
        if gval is None:
            continue
        la, ia = label_from_pred_row(pred_a.get(gid), score_field)
        lb, ib = label_from_pred_row(pred_b.get(gid), score_field)
        if ia:
            inv_a += 1
        if ib:
            inv_b += 1
        yt.append(str(gval))
        ya.append(la)
        yb.append(lb)
        ids.append(gid)

    return {
        "y_true": yt,
        "y_a": ya,
        "y_b": yb,
        "ids": ids,
        "n": len(yt),
        "invalid_a": inv_a,
        "invalid_b": inv_b,
        "invalid_rate_a": (inv_a / len(yt)) if yt else 0.0,
        "invalid_rate_b": (inv_b / len(yt)) if yt else 0.0,
    }


def mcnemar_exact_pvalue(correct_a: list[bool], correct_b: list[bool]) -> dict:
    """Two-sided exact McNemar (binomial mid-null on discordant pairs)."""
    b = sum(1 for a, bb in zip(correct_a, correct_b) if a and not bb)
    c = sum(1 for a, bb in zip(correct_a, correct_b) if (not a) and bb)
    n = b + c
    if n == 0:
        return {"b": b, "c": c, "n_discordant": 0, "p_value": 1.0}
    k_obs = min(b, c)
    # P(X <= k_obs) under Bin(n, 0.5), two-sided = min(1, 2 * tail)
    tail = 0
    for k in range(k_obs + 1):
        tail += math.comb(n, k)
    denom = 1 << n
    p = min(1.0, 2.0 * tail / denom)
    return {"b": b, "c": c, "n_discordant": n, "p_value": float(p)}


def holm_adjust(p_values: list[float]) -> list[float]:
    m = len(p_values)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: p_values[i])
    adj = [1.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        factor = m - rank
        val = min(1.0, p_values[idx] * factor)
        if val < running:
            val = running
        adj[idx] = val
        running = val
    return adj


def verdict_from_rules(delta: float, lo: float, hi: float, holm_p: float | None) -> str:
    """Apply section-4 verdict rules (primary: accuracy + McNemar Holm).

    Symmetric: both beats and worse require CI excludes 0 AND Holm p<0.05.
    """
    ci_excludes_0 = not (lo <= 0.0 <= hi)
    ci_includes_0 = lo <= 0.0 <= hi
    if delta > 0 and ci_excludes_0 and holm_p is not None and holm_p < 0.05:
        return "beats"
    if abs(delta) <= 0.03 and ci_includes_0:
        return "matches"
    if delta < 0 and ci_excludes_0 and holm_p is not None and holm_p < 0.05:
        return "worse"
    return "inconclusive"


def f1_verdict_from_rules(delta: float, lo: float, hi: float, holm_p: float | None = None) -> str:
    """F1 has no McNemar; primary gate is CI. Optional holm_p ignored for F1.

    worse/beats for F1 use CI exclude 0 only (documented); accuracy uses Holm.
    """
    ci_excludes_0 = not (lo <= 0.0 <= hi)
    ci_includes_0 = lo <= 0.0 <= hi
    if delta > 0 and ci_excludes_0:
        return "beats"
    if abs(delta) <= 0.03 and ci_includes_0:
        return "matches"
    if delta < 0 and ci_excludes_0:
        return "worse"
    return "inconclusive"


def field_key(field: str) -> tuple[str, bool]:
    if field == "next_step_clear_only":
        return "next_step", True
    return field, False


def compare_pair(
    gold_rows: list[dict],
    pred_a: dict[str, dict],
    pred_b: dict[str, dict],
    field: str,
    name_a: str,
    name_b: str,
) -> dict:
    score_field, clear_only = field_key(field)
    aligned = align_field(gold_rows, pred_a, pred_b, score_field, clear_only=clear_only)
    n = aligned["n"]
    if n == 0:
        return {
            "available": False,
            "reason": "no_aligned_examples",
            "field": field,
            "model_a": name_a,
            "model_b": name_b,
        }

    yt, ya, yb = aligned["y_true"], aligned["y_a"], aligned["y_b"]
    boot_acc = paired_bootstrap_diff(
        yt, ya, yb, metric="accuracy", n_boot=N_BOOT, seed=SEED
    )
    boot_f1 = paired_bootstrap_diff(
        yt, ya, yb, metric="macro_f1", n_boot=N_BOOT, seed=SEED, f1_labels_from="gold"
    )
    correct_a = [t == p for t, p in zip(yt, ya)]
    correct_b = [t == p for t, p in zip(yt, yb)]
    mcn = mcnemar_exact_pvalue(correct_a, correct_b)

    acc_a = accuracy(yt, ya)
    acc_b = accuracy(yt, yb)
    f1_a = f1_macro(yt, ya, labels_from="gold")
    f1_b = f1_macro(yt, yb, labels_from="gold")

    return {
        "available": True,
        "field": field,
        "model_a": name_a,
        "model_b": name_b,
        "n_paired": n,
        "acc_a": round(acc_a, 6),
        "acc_b": round(acc_b, 6),
        "f1_a": round(f1_a, 6),
        "f1_b": round(f1_b, 6),
        "delta_acc": boot_acc["diff_point"],
        "delta_acc_lo": boot_acc["lo"],
        "delta_acc_hi": boot_acc["hi"],
        "delta_f1": boot_f1["diff_point"],
        "delta_f1_lo": boot_f1["lo"],
        "delta_f1_hi": boot_f1["hi"],
        "mcnemar": mcn,
        "mcnemar_p_raw": mcn["p_value"],
        "invalid_rate_a": round(aligned["invalid_rate_a"], 6),
        "invalid_rate_b": round(aligned["invalid_rate_b"], 6),
        "invalid_count_a": aligned["invalid_a"],
        "invalid_count_b": aligned["invalid_b"],
        "n_boot": N_BOOT,
        "seed": SEED,
    }


def fmt_delta(d: float, lo: float, hi: float) -> str:
    return f"{d:+.4f} [{lo:+.4f}, {hi:+.4f}]"


def fmt_p(p: float) -> str:
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


def setting_label(model: str, setting: str) -> str:
    return f"{model}/{setting}"


def pick_best_gemini(
    gemini_preds: dict[tuple[str, str], dict[str, dict]],
    gold_rows: list[dict],
    field: str,
) -> dict | None:
    """Best Gemini setting = highest accuracy on this field/split (invalid=wrong)."""
    score_field, clear_only = field_key(field)
    best = None
    for (model, setting), pmap in gemini_preds.items():
        yt, yp = [], []
        for gex in gold_rows:
            gold = gold_from_example(gex)
            if clear_only and not bool(gold.get("next_step_clear")):
                continue
            gval = gold.get(score_field)
            if gval is None:
                continue
            lab, _ = label_from_pred_row(pmap.get(gex["id"]), score_field)
            yt.append(str(gval))
            yp.append(lab)
        if not yt:
            continue
        acc = accuracy(yt, yp)
        cand = {
            "model": model,
            "setting": setting,
            "label": setting_label(model, setting),
            "accuracy": acc,
            "n": len(yt),
            "pred_map": pmap,
        }
        if best is None or acc > best["accuracy"]:
            best = cand
        elif abs(acc - best["accuracy"]) < 1e-12:
            # tie-break: prefer flash-lite, then setting name
            if (model, setting) < (best["model"], best["setting"]):
                best = cand
    return best


def apply_holm_to_group(rows: list[dict]) -> None:
    avail = [r for r in rows if r.get("available")]
    pvals = [r["mcnemar_p_raw"] for r in avail]
    adj = holm_adjust(pvals)
    for r, hp in zip(avail, adj):
        r["mcnemar_p_holm"] = float(hp)
        r["verdict_acc"] = verdict_from_rules(
            r["delta_acc"], r["delta_acc_lo"], r["delta_acc_hi"], hp
        )
        r["verdict_f1"] = f1_verdict_from_rules(
            r["delta_f1"], r["delta_f1_lo"], r["delta_f1_hi"]
        )
        r["verdict"] = r["verdict_acc"]


def claim_sentences(row: dict) -> list[str]:
    """Only Holm-gated accuracy beats; optional F1 when its CI also excludes 0."""
    if not row.get("available") or row.get("verdict_acc") != "beats":
        return []
    field = row["field"]
    if field == "next_step_clear_only":
        field_txt = "next_step (gold next_step_clear=true)"
    else:
        field_txt = field
    split = row["split"]
    d_acc = row["delta_acc"]
    lo_acc = row["delta_acc_lo"]
    hi_acc = row["delta_acc_hi"]
    out = [
        (
            f"{row['model_a']} outperforms {row['model_b']} on {field_txt} accuracy "
            f"on {split} (Δ={d_acc:+.4f}, 95% CI [{lo_acc:+.4f}, {hi_acc:+.4f}]; "
            f"Holm McNemar p={row['mcnemar_p_holm']:.4g})"
        )
    ]
    f1_excludes = not (row["delta_f1_lo"] <= 0.0 <= row["delta_f1_hi"])
    if row["delta_f1"] > 0 and f1_excludes:
        d_f1 = row["delta_f1"]
        lo_f1 = row["delta_f1_lo"]
        hi_f1 = row["delta_f1_hi"]
        out.append(
            f"{row['model_a']} outperforms {row['model_b']} on {field_txt} macro-F1 "
            f"on {split} (Δ={d_f1:+.4f}, 95% CI [{lo_f1:+.4f}, {hi_f1:+.4f}])"
        )
    return out


def main() -> int:
    SCORES.mkdir(parents=True, exist_ok=True)
    gold_by_split = {
        sp: load_jsonl(ROOT / "data" / "sft" / f"{sp}.jsonl") for sp in SPLITS
    }

    # Load Gemini preds (primary per split + novel appendix original-D8)
    gemini_by_split: dict[str, dict[tuple[str, str], dict[str, dict]]] = {
        sp: {} for sp in SPLITS
    }
    gemini_appendix_novel: dict[tuple[str, str], dict[str, dict]] = {}
    gemini_missing: list[dict] = []

    def _load_setting(model: str, setting: str, split: str, store: dict) -> None:
        path = gemini_pred_path(model, setting, split)
        pmap = load_pred_map(path)
        if pmap is None:
            gemini_missing.append(
                {
                    "model": model,
                    "setting": setting,
                    "split": split,
                    "path": str(path.as_posix()),
                    "reason": "pred_file_missing",
                }
            )
        else:
            store[(model, setting)] = pmap

    for split in SPLITS:
        for model in GEMINI_MODELS:
            for setting in settings_for_model_split(model, split):
                _load_setting(model, setting, split, gemini_by_split[split])

    # Appendix: original D8 wording on test_novel (flash + old Pro zero_shot if any)
    for model in ("gemini-3.5-flash-lite", "gemini-3.7-flash"):
        for setting in SETTINGS_NOVEL_APPENDIX:
            _load_setting(model, setting, "test_novel", gemini_appendix_novel)
    _load_setting(
        "gemini-3.1-pro-preview", "zero_shot", "test_novel", gemini_appendix_novel
    )

    # Load Q8
    q8_by_split: dict[str, dict[str, dict] | None] = {}
    for split in SPLITS:
        q8_by_split[split] = load_pred_map(Q8_PATHS[split])

    # Load seeds
    seed_by_split: dict[int, dict[str, dict[str, dict] | None]] = {}
    for seed, paths in SEED_PATHS.items():
        seed_by_split[seed] = {
            split: load_pred_map(paths[split]) for split in SPLITS
        }

    q8_comparisons: list[dict] = []
    seed_comparisons: list[dict] = []
    invalid_rates: dict[str, dict] = {}

    # --- Q8 vs every Gemini setting ---
    for split in SPLITS:
        gold = gold_by_split[split]
        q8 = q8_by_split[split]
        split_rows: list[dict] = []

        # Invalid rates for Gemini (and Q8 when present) on this split
        if q8 is not None:
            inv = 0
            for gex in gold:
                _, is_inv = label_from_pred_row(q8.get(gex["id"]), "next_step")
                if is_inv:
                    inv += 1
            invalid_rates[f"Q8_0/{split}"] = {
                "invalid": inv,
                "n": len(gold),
                "rate": inv / len(gold) if gold else 0.0,
            }

        for model in GEMINI_MODELS:
            for setting in settings_for_model_split(model, split):
                key = (model, setting)
                gmap = gemini_by_split[split].get(key)
                label_b = setting_label(model, setting)
                if gmap is not None:
                    inv_g = 0
                    for gex in gold:
                        _, is_inv = label_from_pred_row(
                            gmap.get(gex["id"]), "next_step"
                        )
                        if is_inv:
                            inv_g += 1
                    invalid_rates[f"{label_b}/{split}"] = {
                        "invalid": inv_g,
                        "n": len(gold),
                        "rate": inv_g / len(gold) if gold else 0.0,
                    }

                if q8 is None:
                    for field in FIELDS:
                        split_rows.append(
                            {
                                "available": False,
                                "reason": "Q8_0 preds missing for this split",
                                "split": split,
                                "field": field,
                                "model_a": "Q8_0",
                                "model_b": label_b,
                                "gemini_model": model,
                                "gemini_setting": setting,
                                "comparison_group": "q8_vs_gemini",
                                "prompt_variant": (
                                    "d8fix" if "d8fix" in setting else "original_d8"
                                ),
                            }
                        )
                    continue

                if gmap is None:
                    for field in FIELDS:
                        split_rows.append(
                            {
                                "available": False,
                                "reason": "Gemini preds missing",
                                "split": split,
                                "field": field,
                                "model_a": "Q8_0",
                                "model_b": label_b,
                                "gemini_model": model,
                                "gemini_setting": setting,
                                "comparison_group": "q8_vs_gemini",
                                "prompt_variant": (
                                    "d8fix" if "d8fix" in setting else "original_d8"
                                ),
                            }
                        )
                    continue

                for field in FIELDS:
                    print(f"Q8 vs {label_b} | {split} | {field}", flush=True)
                    row = compare_pair(gold, q8, gmap, field, "Q8_0", label_b)
                    row["split"] = split
                    row["comparison_group"] = "q8_vs_gemini"
                    row["gemini_model"] = model
                    row["gemini_setting"] = setting
                    row["prompt_variant"] = (
                        "d8fix" if "d8fix" in setting else "original_d8"
                    )
                    split_rows.append(row)

        # Holm within (split, field) across Gemini settings
        for field in FIELDS:
            group = [
                r
                for r in split_rows
                if r.get("field") == field and r.get("available")
            ]
            apply_holm_to_group(group)
            # mark missing rows
            for r in split_rows:
                if r.get("field") == field and not r.get("available"):
                    r["mcnemar_p_holm"] = None
                    r["verdict"] = "missing"
                    r["verdict_acc"] = "missing"
                    r["verdict_f1"] = "missing"

        q8_comparisons.extend(split_rows)

    # --- Appendix: Q8 vs original-D8 Gemini on test_novel ---
    appendix_comparisons: list[dict] = []
    gold_novel = gold_by_split["test_novel"]
    q8_novel = q8_by_split["test_novel"]
    appendix_rows: list[dict] = []
    for (model, setting), gmap in sorted(gemini_appendix_novel.items()):
        label_b = setting_label(model, setting)
        if q8_novel is None:
            for field in FIELDS:
                appendix_rows.append(
                    {
                        "available": False,
                        "reason": "Q8_0 preds missing for this split",
                        "split": "test_novel",
                        "field": field,
                        "model_a": "Q8_0",
                        "model_b": label_b,
                        "gemini_model": model,
                        "gemini_setting": setting,
                        "comparison_group": "q8_vs_gemini_appendix_original_d8",
                        "prompt_variant": "original_d8",
                    }
                )
            continue
        for field in FIELDS:
            print(f"[appendix original D8] Q8 vs {label_b} | test_novel | {field}", flush=True)
            row = compare_pair(gold_novel, q8_novel, gmap, field, "Q8_0", label_b)
            row["split"] = "test_novel"
            row["comparison_group"] = "q8_vs_gemini_appendix_original_d8"
            row["gemini_model"] = model
            row["gemini_setting"] = setting
            row["prompt_variant"] = "original_d8"
            appendix_rows.append(row)
    for field in FIELDS:
        group = [
            r
            for r in appendix_rows
            if r.get("field") == field and r.get("available")
        ]
        apply_holm_to_group(group)
        for r in appendix_rows:
            if r.get("field") == field and not r.get("available"):
                r["mcnemar_p_holm"] = None
                r["verdict"] = "missing"
                r["verdict_acc"] = "missing"
                r["verdict_f1"] = "missing"
    appendix_comparisons.extend(appendix_rows)

    # --- 3-seed vs best Gemini per field ---
    best_gemini: dict[str, dict[str, dict]] = {}
    for split in SPLITS:
        gold = gold_by_split[split]
        best_gemini[split] = {}
        for field in FIELDS:
            best = pick_best_gemini(gemini_by_split[split], gold, field)
            if best is None:
                best_gemini[split][field] = {
                    "available": False,
                    "reason": "no Gemini preds for split",
                }
            else:
                best_gemini[split][field] = {
                    "available": True,
                    "model": best["model"],
                    "setting": best["setting"],
                    "label": best["label"],
                    "accuracy": round(best["accuracy"], 6),
                    "n": best["n"],
                }

        for field in FIELDS:
            bg = best_gemini[split][field]
            field_seed_rows: list[dict] = []
            for seed in (3407, 4242, 7777):
                smap = seed_by_split[seed][split]
                name_a = f"v4_seed{seed}"
                if smap is None:
                    field_seed_rows.append(
                        {
                            "available": False,
                            "reason": f"seed {seed} preds missing for {split}",
                            "split": split,
                            "field": field,
                            "model_a": name_a,
                            "model_b": bg.get("label", "best_gemini"),
                            "comparison_group": "seed_vs_best_gemini",
                            "seed": seed,
                        }
                    )
                    continue
                if not bg.get("available"):
                    field_seed_rows.append(
                        {
                            "available": False,
                            "reason": bg.get("reason", "best Gemini unavailable"),
                            "split": split,
                            "field": field,
                            "model_a": name_a,
                            "model_b": "best_gemini",
                            "comparison_group": "seed_vs_best_gemini",
                            "seed": seed,
                        }
                    )
                    continue
                gmap = gemini_by_split[split][(bg["model"], bg["setting"])]
                print(
                    f"seed{seed} vs best {bg['label']} | {split} | {field}",
                    flush=True,
                )
                row = compare_pair(gold, smap, gmap, field, name_a, bg["label"])
                row["split"] = split
                row["comparison_group"] = "seed_vs_best_gemini"
                row["seed"] = seed
                row["best_gemini"] = {
                    "model": bg["model"],
                    "setting": bg["setting"],
                    "label": bg["label"],
                    "accuracy": bg["accuracy"],
                }
                field_seed_rows.append(row)

            apply_holm_to_group([r for r in field_seed_rows if r.get("available")])
            for r in field_seed_rows:
                if not r.get("available"):
                    r["mcnemar_p_holm"] = None
                    r["verdict"] = "missing"
                    r["verdict_acc"] = "missing"
                    r["verdict_f1"] = "missing"
            seed_comparisons.extend(field_seed_rows)

    # Headline verdicts for next_step / outcome
    def find_q8(split: str, field: str, model: str, setting: str) -> dict | None:
        for r in q8_comparisons:
            if (
                r.get("split") == split
                and r.get("field") == field
                and r.get("gemini_model") == model
                and r.get("gemini_setting") == setting
            ):
                return r
        return None

    def summarize_field(split: str, field: str) -> str:
        rows = [
            r
            for r in q8_comparisons
            if r.get("split") == split and r.get("field") == field
        ]
        if not rows:
            return f"{split}/{field}: no rows"
        if all(not r.get("available") for r in rows):
            reason = rows[0].get("reason", "missing")
            return f"{split}/{field}: missing ({reason})"
        beats = [r for r in rows if r.get("verdict") == "beats"]
        worse = [r for r in rows if r.get("verdict") == "worse"]
        matches = [r for r in rows if r.get("verdict") == "matches"]
        if beats:
            labels = ", ".join(r["model_b"] for r in beats)
            return f"{split}/{field}: beats {labels}"
        if worse and not matches:
            return f"{split}/{field}: worse vs some Gemini settings (none beats)"
        if matches and not worse:
            return f"{split}/{field}: matches Gemini settings (no significant beat)"
        return f"{split}/{field}: mostly inconclusive vs Gemini settings"

    headline_ns_iid = summarize_field("test_iid", "next_step")
    headline_out_iid = summarize_field("test_iid", "outcome")
    headline_ns_novel = summarize_field("test_novel", "next_step")
    headline_out_novel = summarize_field("test_novel", "outcome")

    # Build claims (Holm-gated accuracy beats only)
    claims_unique: list[str] = []
    seen: set[str] = set()
    for r in q8_comparisons + seed_comparisons:
        for s in claim_sentences(r):
            if s not in seen:
                seen.add(s)
                claims_unique.append(s)
    soft_claims: list[str] = []
    for r in q8_comparisons:
        if (
            r.get("available")
            and r.get("verdict") == "matches"
            and r.get("field") in ("next_step", "outcome")
        ):
            soft_claims.append(
                f"Q8_0 matches {r['model_b']} on {r['field']} accuracy on {r['split']} "
                f"(|Δ|={abs(r['delta_acc']):.4f}≤0.03, CI includes 0)."
            )

    payload = {
        "meta": {
            "n_boot": N_BOOT,
            "seed": SEED,
            "delta_definition": "model_a - model_b (Q8/seed - Gemini)",
            "invalid_json_policy": "count_as_wrong",
            "best_gemini_rule": "highest accuracy on field/split among primary settings; ties break by (model, setting) lex",
            "test_novel_primary_prompt": "data/sft/system_prompt_d8fix.txt",
            "test_novel_primary_settings": list(SETTINGS_NOVEL_PRIMARY),
            "test_novel_appendix": "original D8 wording (pre-d8fix caches)",
            "test_iid_prompt": "data/sft/system_prompt.txt (unchanged; Q8 trained with it)",
            "verdict_rules": {
                "beats": "Δ>0 and 95% CI excludes 0 and Holm-adjusted McNemar p<0.05",
                "matches": "|Δ|≤0.03 and CI includes 0",
                "worse": "Δ<0 and 95% CI excludes 0 and Holm-adjusted McNemar p<0.05",
                "inconclusive": "anything else (incl. Δ<0 with CI excluding 0 but Holm p≥0.05)",
            },
            "macro_f1_label_set": "gold_labels_only",
            "macro_f1_invalid_oov": (
                "Invalid/missing preds use sentinel __INVALID__; OOV pred labels not in gold "
                "do not enter the macro-F1 label set (still count as wrong via accuracy / FN)."
            ),
            "no_api": True,
            "no_gpu": True,
        },
        "invalid_rates": invalid_rates,
        "best_gemini_per_field": best_gemini,
        "gemini_missing": gemini_missing,
        "q8_vs_gemini": q8_comparisons,
        "q8_vs_gemini_appendix_original_d8": appendix_comparisons,
        "seed_vs_best_gemini": seed_comparisons,
        "headlines": {
            "test_iid_next_step": headline_ns_iid,
            "test_iid_outcome": headline_out_iid,
            "test_novel_next_step": headline_ns_novel,
            "test_novel_outcome": headline_out_novel,
        },
        "claims": claims_unique,
        "claims_match_soft": soft_claims,
    }

    # Strip large nested from disk? Keep full but drop y vectors (already not stored)
    out_json = SCORES / "significance_q8_vs_gemini.json"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # --- Markdown ---
    lines: list[str] = []
    lines.append("# Significance: Q8_0 / 3-seed v4 vs Gemini")
    lines.append("")
    lines.append(
        f"**Method:** paired bootstrap n={N_BOOT}, seed={SEED}; "
        "McNemar exact on per-call correctness; Holm within field×split across Gemini settings. "
        "Δ = (Q8 or seed) − Gemini. Invalid JSON / failed calls count as wrong. "
        "Macro-F1 uses **gold labels only** (pred-only OOV classes excluded from the mean)."
    )
    lines.append("")
    lines.append(
        "**Verdict rules (accuracy, Holm-gated, symmetric):** "
        "**beats** = Δ>0, CI excludes 0, Holm p<0.05; "
        "**worse** = Δ<0, CI excludes 0, Holm p<0.05; "
        "**matches** = |Δ|≤0.03 and CI includes 0; else **inconclusive**."
    )
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(
        "test_novel primary Gemini rows use **corrected D8** "
        "(`data/sft/system_prompt_d8fix.txt`, settings `*_d8fix`). "
        "test_iid uses original `system_prompt.txt` (Q8 training prompt). "
        "Original-D8 novel results are in the appendix."
    )
    lines.append("")
    lines.append(f"1. **next_step:** {headline_ns_iid}; {headline_ns_novel}.")
    lines.append(f"2. **outcome:** {headline_out_iid}; {headline_out_novel}.")
    q8_novel_ok = q8_by_split.get("test_novel") is not None
    pro_novel = gemini_pred_path(
        "gemini-3.1-pro-preview", "zero_shot_d8fix", "test_novel"
    )
    pro_novel_n = 0
    if pro_novel.exists():
        pro_novel_n = sum(1 for _ in pro_novel.open(encoding="utf-8"))
    if q8_novel_ok:
        if pro_novel.exists() and pro_novel_n >= 205:
            pro_note = "Pro zero_shot_d8fix test_novel included."
        else:
            pro_note = (
                "Pro-tier (`gemini-3.1-pro-preview`) included for test_iid (original D8); "
                "test_novel Pro d8fix **missing or incomplete** (Tier-1 quota / 429) — "
                "`gemini_pro_tier_status.md`."
            )
        lines.append(
            "3. Q8_0 preds present for both splits. Invalid JSON counted as wrong. " + pro_note
        )
    else:
        lines.append(
            "3. Q8_0 test_novel preds are **missing** on disk — all Q8 vs Gemini novel rows marked missing; "
            "3-seed v4 vs best Gemini covers both splits."
        )
    lines.append("")

    def write_table(
        title: str,
        rows: list[dict],
        split: str,
        settings_fn=settings_for_model_split,
    ) -> None:
        lines.append(f"## {title}")
        lines.append("")
        lines.append(
            "| Field | Gemini setting | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |"
        )
        lines.append("|---|---|---|---|---|---|")
        for field in FIELDS:
            for model in GEMINI_MODELS:
                for setting in settings_fn(model, split):
                    label = setting_label(model, setting)
                    row = None
                    for r in rows:
                        if (
                            r.get("split") == split
                            and r.get("field") == field
                            and r.get("model_b") == label
                        ):
                            row = r
                            break
                    field_disp = (
                        "next_step (clear)"
                        if field == "next_step_clear_only"
                        else field
                    )
                    if row is None:
                        lines.append(
                            f"| {field_disp} | {label} | — | — | — | missing |"
                        )
                        continue
                    if not row.get("available"):
                        reason = row.get("reason", "missing")
                        lines.append(
                            f"| {field_disp} | {label} | — | — | — | missing ({reason}) |"
                        )
                        continue
                    dacc = fmt_delta(
                        row["delta_acc"], row["delta_acc_lo"], row["delta_acc_hi"]
                    )
                    df1 = fmt_delta(
                        row["delta_f1"], row["delta_f1_lo"], row["delta_f1_hi"]
                    )
                    prow = fmt_p(row["mcnemar_p_raw"])
                    pholm = fmt_p(row.get("mcnemar_p_holm", 1.0))
                    lines.append(
                        f"| {field_disp} | {label} | {dacc} | {df1} | {prow} / {pholm} | {row['verdict']} |"
                    )
        lines.append("")

    for split in SPLITS:
        write_table(
            f"Q8_0 vs Gemini — {split}",
            [r for r in q8_comparisons if r.get("split") == split],
            split,
        )

    # Appendix table: original D8 wording
    lines.append("## Appendix — original D8 wording (test_novel)")
    lines.append("")
    lines.append(
        "These rows use the **original** `system_prompt.txt` D8 "
        "(`Prior authorization for a medication → intent insurance`). "
        "Primary test_novel tables above use corrected D8 (`*_d8fix`)."
    )
    lines.append("")

    def appendix_settings_fn(model: str, split: str) -> tuple[str, ...]:
        if model == "gemini-3.1-pro-preview":
            return ("zero_shot",)
        return SETTINGS_NOVEL_APPENDIX

    write_table(
        "Q8_0 vs Gemini — test_novel (original D8 wording)",
        appendix_comparisons,
        "test_novel",
        settings_fn=appendix_settings_fn,
    )

    lines.append("## 3-seed v4 vs best Gemini (per field)")
    lines.append("")
    lines.append(
        "Best Gemini = highest accuracy on that field/split among **primary** settings "
        "(test_iid: original prompt × zero_shot/few_shot/structured/thinking_default; "
        "test_novel: d8fix × zero_shot/few_shot/structured)."
    )
    lines.append("")
    for split in SPLITS:
        lines.append(f"### {split}")
        lines.append("")
        lines.append(
            "| Field | Seed | Best Gemini | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |"
        )
        lines.append("|---|---:|---|---|---|---|---|")
        for field in FIELDS:
            bg = best_gemini[split].get(field) or {}
            bg_label = bg.get("label", "—") if bg.get("available") else "—"
            for seed in (3407, 4242, 7777):
                row = None
                for r in seed_comparisons:
                    if (
                        r.get("split") == split
                        and r.get("field") == field
                        and r.get("seed") == seed
                    ):
                        row = r
                        break
                field_disp = (
                    "next_step (clear)"
                    if field == "next_step_clear_only"
                    else field
                )
                if row is None or not row.get("available"):
                    reason = (row or {}).get("reason", "missing")
                    lines.append(
                        f"| {field_disp} | {seed} | {bg_label} | — | — | — | missing ({reason}) |"
                    )
                    continue
                dacc = fmt_delta(
                    row["delta_acc"], row["delta_acc_lo"], row["delta_acc_hi"]
                )
                df1 = fmt_delta(
                    row["delta_f1"], row["delta_f1_lo"], row["delta_f1_hi"]
                )
                prow = fmt_p(row["mcnemar_p_raw"])
                pholm = fmt_p(row.get("mcnemar_p_holm", 1.0))
                lines.append(
                    f"| {field_disp} | {seed} | {bg_label} | {dacc} | {df1} | {prow} / {pholm} | {row['verdict']} |"
                )
        lines.append("")

    lines.append("## Invalid-JSON rates")
    lines.append("")
    lines.append("| Model / split | Invalid / n | Rate |")
    lines.append("|---|---:|---:|")
    for key in sorted(invalid_rates.keys()):
        ir = invalid_rates[key]
        lines.append(
            f"| {key} | {ir['invalid']} / {ir['n']} | {ir['rate']:.2%} |"
        )
    lines.append("")

    lines.append("## What we can claim")
    lines.append("")
    lines.append(
        "Holm-gated **beats** only (Δ>0, CI excludes 0, Holm McNemar p<0.05):"
    )
    lines.append("")
    if claims_unique:
        for c in claims_unique:
            lines.append(f"- {c}")
    else:
        lines.append("- (none)")
    lines.append("")
    lines.append("Allowed **matches** soft claims (headline fields):")
    lines.append("")
    if soft_claims:
        for c in soft_claims:
            lines.append(f"- {c}")
    else:
        lines.append("- (none)")
    lines.append("")
    lines.append("## Artifacts")
    lines.append("")
    lines.append(f"- Machine-readable: `{out_json.as_posix()}`")
    lines.append("- Q8_0 iid preds: `reports/runC_q8_0_test_iid_preds.jsonl`")
    if q8_novel_ok:
        lines.append("- Q8_0 novel preds: `reports/runC_q8_0_test_novel_preds.jsonl`")
    else:
        lines.append("- Q8_0 novel: **missing**")
    lines.append("- Gemini preds: `reports/pub/preds/gemini_*_preds.jsonl` (from Phase 1 caches)")
    lines.append("- No API calls; no GPU used.")
    lines.append("")

    out_md = PUB / "significance_q8_vs_gemini.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_md}")
    print(f"Wrote {out_json}")
    print("HEADLINES:")
    print(headline_ns_iid)
    print(headline_out_iid)
    print(headline_ns_novel)
    print(headline_out_novel)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
