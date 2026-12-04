#!/usr/bin/env python3
"""Build reports/pub/cost_latency.md from Gemini caches + Q8 bench JSON."""
from __future__ import annotations

import json
import statistics
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "reports" / "pub"
CACHE = PUB / "cache"
BENCH = PUB / "bench_q8_llamacpp.json"
SCORES = PUB / "scores"
OUT = PUB / "cost_latency.md"

# Prices checked 2026-11-28
PRICE_CHECKED = "2026-11-28"
GEMINI_PRICES = {
    # https://ai.google.dev/gemini-api/docs/pricing
    "gemini-3.5-flash-lite": {
        "input_per_m": 0.30,
        "output_per_m": 2.50,
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "note": "Paid tier Standard; output includes thinking tokens",
    },
    # gemini-3.7-flash is deprecated and auto-routed to gemini-3.8-flash
    "gemini-3.7-flash": {
        "input_per_m": 0.75,
        "output_per_m": 3.75,
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "note": "Priced as gemini-3.8-flash (3.7 auto-routes); promo thru 2026-12-31",
    },
    "gemini-3.1-pro-preview": {
        "input_per_m": 2.00,
        "output_per_m": 12.00,
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "note": "Pro preview; thinkingBudget=128; output includes thinking tokens",
    },
}

# Owned GPU assumptions
ELECTRICITY_USD_PER_KWH = 0.14  # US residential-ish; stated assumption
GPU_MSRP_USD = 1600.0
AMORT_MONTHS = 36
HOURS_PER_MONTH = 30 * 8  # 8h/day useful inference
AMORT_USD_PER_HOUR = GPU_MSRP_USD / (AMORT_MONTHS * HOURS_PER_MONTH)

# Rented GPU (dated)
RENTED_USD_PER_HOUR = 0.34
RENTED_SOURCE = "https://www.runpod.io/pricing (Community Cloud RTX 4090)"
RENTED_CHECKED = "2026-11-28"


def percentile(vals: list[float], p: float) -> float:
    if not vals:
        return float("nan")
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    if f == c:
        return s[f]
    return s[f] + (s[c] - s[f]) * (k - f)


def load_score_macro(path: Path, field: str) -> float | None:
    if not path.exists():
        return None
    d = json.loads(path.read_text(encoding="utf-8"))
    return float(d.get("fields", {}).get(field, {}).get("macro_f1", 0.0))


def gemini_setting_stats(model: str, setting: str, split: str) -> dict:
    """Support frontier layout (split/id__setting.json) and phase1 (setting/split/id.json)."""
    frontier_folder = CACHE / model / split
    phase1_folder = CACHE / model / setting / split
    files = list(frontier_folder.glob(f"*__{setting}.json"))
    layout = "frontier"
    if not files and phase1_folder.is_dir():
        files = list(phase1_folder.glob("*.json"))
        layout = "phase1"

    lats = []
    prompt_tok = 0
    cand_tok = 0
    thoughts = 0
    n_ok = 0
    for fp in files:
        d = json.loads(fp.read_text(encoding="utf-8"))
        if layout == "phase1":
            if d.get("error"):
                continue
            if d.get("latency_s") is not None:
                lats.append(float(d["latency_s"]) * 1000.0)
            usage = d.get("usage") or {}
            pt = int(usage.get("promptTokenCount") or 0)
            ct = int(usage.get("candidatesTokenCount") or 0)
            tt = int(usage.get("thoughtsTokenCount") or 0)
            if d.get("prediction") is not None or pt or ct:
                n_ok += 1
                prompt_tok += pt
                cand_tok += ct
                thoughts += tt
        else:
            if d.get("latency_ms") is not None:
                lats.append(float(d["latency_ms"]))
            toks = d.get("tokens") or {}
            if d.get("ok"):
                n_ok += 1
                prompt_tok += int(toks.get("prompt_tokens") or 0)
                cand_tok += int(toks.get("candidates_tokens") or 0)
                thoughts += int(toks.get("thoughts_tokens") or 0)
    # output billable ≈ candidates + thoughts (Gemini docs: output includes thinking)
    out_tok = cand_tok + thoughts
    prices = GEMINI_PRICES.get(model)
    if prices is None:
        return {
            "n": len(files),
            "n_ok": n_ok,
            "prompt_tokens": prompt_tok,
            "output_tokens_billed": out_tok,
            "candidates_tokens": cand_tok,
            "thoughts_tokens": thoughts,
            "latency_median_ms": percentile(lats, 50) if lats else None,
            "latency_p95_ms": percentile(lats, 95) if lats else None,
            "cost_per_1k_usd": None,
            "prices": None,
        }
    n = max(1, n_ok if n_ok else len(files))
    cost_per_call = (
        (prompt_tok / n) / 1_000_000 * prices["input_per_m"]
        + (out_tok / n) / 1_000_000 * prices["output_per_m"]
    )
    return {
        "n": len(files),
        "n_ok": n_ok,
        "prompt_tokens": prompt_tok,
        "output_tokens_billed": out_tok,
        "candidates_tokens": cand_tok,
        "thoughts_tokens": thoughts,
        "latency_median_ms": percentile(lats, 50) if lats else None,
        "latency_p95_ms": percentile(lats, 95) if lats else None,
        "cost_per_1k_usd": cost_per_call * 1000.0,
        "prices": prices,
    }


def fmt(x, nd=4):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def main() -> int:
    lines = []
    lines.append(
        "**What:** Phase 2 cost & latency — Q8_0 on RTX 4090 (llama.cpp) + Gemini API from Phase 1 caches.  \n"
        f"**Headline:** see table (cost per 1k calls). Prices checked {PRICE_CHECKED}.  \n"
        "**Caveat:** Second frontier provider skipped; concurrency uses one llama.cpp context "
        "(serialized decode under a lock)."
    )
    lines.append("")
    lines.append("# Cost and latency — Phase 2")
    lines.append("")
    lines.append(f"**Date:** {date.today().isoformat()}")
    lines.append("")

    # --- Q8 bench ---
    bench = None
    if BENCH.exists():
        bench = json.loads(BENCH.read_text(encoding="utf-8"))
        lines.append("## Q8_0 on owned RTX 4090 (llama.cpp)")
        lines.append("")
        b1 = bench.get("batch1", {})
        lines.append(f"- GGUF: `{bench.get('gguf')}`")
        lines.append(f"- Split: `{bench.get('split')}` n={bench.get('n_examples')} × {len(b1.get('runs', []))} runs")
        lines.append(
            f"- Batch-1 latency median / p95: "
            f"**{fmt(b1.get('latency_median_s'), 3)} s** / **{fmt(b1.get('latency_p95_s'), 3)} s**"
        )
        lines.append(
            f"- TTFT median: **{fmt(b1.get('ttft_median_s'), 3)} s**; "
            f"tok/s median: **{fmt(b1.get('tok_s_median'), 1)}**"
        )
        lines.append(f"- Peak VRAM: **{fmt(bench.get('peak_vram_mib'), 0)} MiB**")
        pw = bench.get("power_w_samples") or {}
        lines.append(
            f"- Power samples: mean={fmt(pw.get('mean'), 1)} W, max={fmt(pw.get('max'), 1)} W "
            f"(n={pw.get('n')})"
        )
        lines.append("")
        lines.append("### Throughput (concurrency)")
        lines.append("")
        lines.append("| Concurrency | calls/min | wall s | note |")
        lines.append("|---|---:|---:|---|")
        for k, v in (bench.get("concurrency") or {}).items():
            lines.append(
                f"| {k} | {fmt(v.get('calls_per_min'), 2)} | {fmt(v.get('wall_s'), 1)} | "
                f"{v.get('note', '')} |"
            )
        lines.append("")

        # Cost calc
        mean_wall = b1.get("mean_total_wall_s_per_run") or 0.0
        n_ex = bench.get("n_examples") or 184
        sec_per_call = mean_wall / max(1, n_ex)
        power_w = pw.get("mean") or 250.0
        kwh_per_call = (power_w / 1000.0) * (sec_per_call / 3600.0)
        elec_per_1k = kwh_per_call * 1000.0 * ELECTRICITY_USD_PER_KWH
        hours_per_1k = (sec_per_call * 1000.0) / 3600.0
        amort_per_1k = hours_per_1k * AMORT_USD_PER_HOUR
        owned_per_1k = elec_per_1k + amort_per_1k
        rented_per_1k = hours_per_1k * RENTED_USD_PER_HOUR

        lines.append("### Cost per 1,000 calls (Q8_0)")
        lines.append("")
        lines.append("| Mode | $/1k calls | Assumptions |")
        lines.append("|---|---:|---|")
        lines.append(
            f"| Owned GPU (power + amort.) | **{owned_per_1k:.4f}** | "
            f"power≈{power_w:.0f} W × {sec_per_call:.3f} s/call; "
            f"electricity ${ELECTRICITY_USD_PER_KWH}/kWh; "
            f"GPU ${GPU_MSRP_USD:.0f} / {AMORT_MONTHS} mo / {HOURS_PER_MONTH} h/mo "
            f"(=${AMORT_USD_PER_HOUR:.4f}/h); elec ${elec_per_1k:.4f} + amort ${amort_per_1k:.4f} |"
        )
        lines.append(
            f"| Rented RTX 4090 | **{rented_per_1k:.4f}** | "
            f"${RENTED_USD_PER_HOUR}/h · {RENTED_SOURCE} · checked {RENTED_CHECKED}; "
            f"{hours_per_1k:.4f} GPU-h / 1k calls |"
        )
        lines.append("")
        q8_cost_owned = owned_per_1k
        q8_cost_rented = rented_per_1k
        q8_lat_med_ms = (b1.get("latency_median_s") or 0) * 1000
        q8_lat_p95_ms = (b1.get("latency_p95_s") or 0) * 1000
    else:
        lines.append("## Q8_0 bench")
        lines.append("")
        lines.append(f"**PENDING** — `{BENCH.name}` not found yet. Re-run `scripts/bench_q8_llamacpp.py`.")
        lines.append("")
        q8_cost_owned = None
        q8_cost_rented = None
        q8_lat_med_ms = None
        q8_lat_p95_ms = None

    # --- Gemini ---
    lines.append("## Frontier API (Gemini Phase 1 caches)")
    lines.append("")
    lines.append(
        f"Prices from [{GEMINI_PRICES['gemini-3.5-flash-lite']['source']}]"
        f"({GEMINI_PRICES['gemini-3.5-flash-lite']['source']}) checked **{PRICE_CHECKED}**."
    )
    lines.append("")
    lines.append(
        "| Model | $/1M in | $/1M out | Notes |"
    )
    lines.append("|---|---:|---:|---|")
    for mid, p in GEMINI_PRICES.items():
        lines.append(f"| `{mid}` | {p['input_per_m']} | {p['output_per_m']} | {p['note']} |")
    lines.append("")

    settings = [
        "zero_shot",
        "few_shot",
        "structured",
        "zero_shot_thinking_default",
        # few_shot+rules SKIPPED — redundant with system_prompt.txt
    ]
    models = ["gemini-3.5-flash-lite", "gemini-3.7-flash", "gemini-3.1-pro-preview"]

    lines.append("### test_iid token / latency / cost")
    lines.append("")
    lines.append(
        "| Model | setting | n | prompt tok | out tok (bill) | med lat ms | p95 lat ms | $/1k |"
    )
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|")

    fig_points = []

    # Local baselines for Fig 1 F1
    q8_ns = load_score_macro(SCORES / "runC_q8_0_test_iid_score.json", "next_step")
    if q8_ns is None:
        q8_ns = load_score_macro(ROOT / "reports" / "runC_q8_0_test_iid_score.json", "next_step")
    winner_ns = load_score_macro(ROOT / "reports" / "runB_winner_test_iid_score.json", "next_step")
    winner_out = load_score_macro(ROOT / "reports" / "runB_winner_test_iid_score.json", "outcome")
    q8_out = load_score_macro(ROOT / "reports" / "runC_q8_0_test_iid_score.json", "outcome")
    if q8_out is None:
        q8_out = load_score_macro(SCORES / "runC_q8_0_test_iid_score.json", "outcome")

    for model in models:
        model_settings = settings
        if model == "gemini-3.1-pro-preview":
            model_settings = ["zero_shot"]  # Pro: zero_shot only
        for setting in model_settings:
            st = gemini_setting_stats(model, setting, "test_iid")
            if st["n"] == 0 and model == "gemini-3.1-pro-preview":
                lines.append(
                    f"| `{model}` | {setting} | — | — | — | — | — | "
                    f"**missing** (see gemini_pro_tier_status.md) |"
                )
                continue
            if st["n"] == 0:
                continue
            # Incomplete Pro caches: require full split coverage for cost rows
            if model == "gemini-3.1-pro-preview" and st["n_ok"] < 184:
                lines.append(
                    f"| `{model}` | {setting} | {st['n_ok']}/{st['n']} | — | — | — | — | "
                    f"**incomplete** |"
                )
                continue
            lines.append(
                f"| `{model}` | {setting} | {st['n_ok'] or st['n']} | {st['prompt_tokens']} | "
                f"{st['output_tokens_billed']} | {fmt(st['latency_median_ms'], 1)} | "
                f"{fmt(st['latency_p95_ms'], 1)} | {fmt(st['cost_per_1k_usd'], 4)} |"
            )
            score_name = f"gemini_{model}_{setting}_test_iid_score.json"
            ns = load_score_macro(SCORES / score_name, "next_step")
            oc = load_score_macro(SCORES / score_name, "outcome")
            fig_points.append(
                {
                    "label": f"{model}/{setting}",
                    "cost_per_1k": st["cost_per_1k_usd"],
                    "next_step_macro_f1": ns,
                    "outcome_macro_f1": oc,
                    "latency_median_ms": st["latency_median_ms"],
                }
            )

    lines.append("")
    lines.append("### Pro test_novel")
    lines.append("")
    lines.append(
        "`gemini-3.1-pro-preview` / zero_shot / test_novel: **missing (Tier-1 250 req/day quota)**. "
        "Do not use partial caches (~59/205) in cost or significance tables. "
        "See `gemini_pro_tier_status.md`. Resume only after quota reset."
    )
    lines.append("")
    pro_novel = gemini_setting_stats("gemini-3.1-pro-preview", "zero_shot", "test_novel")
    lines.append(
        f"Partial cache note (not used in tables): n_files={pro_novel['n']}, "
        f"n_ok≈{pro_novel['n_ok']}."
    )
    lines.append("")

    # Combined table
    lines.append("## Combined table (test_iid)")
    lines.append("")
    lines.append(
        "| Model / setting | next_step F1 | outcome F1 | med lat | p95 lat | $/1k |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|")
    if q8_cost_owned is not None:
        lines.append(
            f"| Q8_0 owned 4090 | {fmt(q8_ns)} | {fmt(q8_out)} | "
            f"{fmt(q8_lat_med_ms, 0)} ms | {fmt(q8_lat_p95_ms, 0)} ms | {fmt(q8_cost_owned, 4)} |"
        )
        lines.append(
            f"| Q8_0 rented 4090 | {fmt(q8_ns)} | {fmt(q8_out)} | "
            f"{fmt(q8_lat_med_ms, 0)} ms | {fmt(q8_lat_p95_ms, 0)} ms | {fmt(q8_cost_rented, 4)} |"
        )
        fig_points.append(
            {
                "label": "Q8_0 owned",
                "cost_per_1k": q8_cost_owned,
                "next_step_macro_f1": q8_ns,
                "outcome_macro_f1": q8_out,
                "latency_median_ms": q8_lat_med_ms,
            }
        )
        fig_points.append(
            {
                "label": "Q8_0 rented",
                "cost_per_1k": q8_cost_rented,
                "next_step_macro_f1": q8_ns,
                "outcome_macro_f1": q8_out,
                "latency_median_ms": q8_lat_med_ms,
            }
        )
    if winner_ns is not None:
        lines.append(
            f"| bf16 winner (quality ref) | {fmt(winner_ns)} | {fmt(winner_out)} | — | — | — |"
        )

    for p in fig_points:
        if p["label"].startswith("Q8"):
            continue
        lines.append(
            f"| {p['label']} | {fmt(p['next_step_macro_f1'])} | {fmt(p['outcome_macro_f1'])} | "
            f"{fmt(p['latency_median_ms'], 0)} ms | — | {fmt(p['cost_per_1k'], 4)} |"
        )

    lines.append("")
    lines.append("## Figure 1 data — next_step macro-F1 vs cost per 1k (log x)")
    lines.append("")
    lines.append("```mermaid")
    lines.append("%%{init: {'themeVariables': {'xyChart': {'plotColorPalette': '#1f77b4'}}}}%%")
    lines.append("xychart-beta")
    lines.append('  title "Fig 1: next_step macro-F1 vs $/1k calls"')
    # mermaid xychart doesn't do true log well; provide table + scatter via markdown
    lines.append("```")
    lines.append("")
    lines.append("| Point | next_step macro-F1 | $/1k |")
    lines.append("|---|---:|---:|")
    for p in sorted(fig_points, key=lambda x: (x["cost_per_1k"] or 0)):
        if p.get("next_step_macro_f1") is None or p.get("cost_per_1k") is None:
            continue
        lines.append(
            f"| {p['label']} | {fmt(p['next_step_macro_f1'])} | {fmt(p['cost_per_1k'], 4)} |"
        )
    lines.append("")
    lines.append(
        "*Plot tip:* x = log10($/1k), y = next_step macro-F1. Q8_0 owned sits far left; "
        "thinking_default flagship sits right (tokens + latency)."
    )
    lines.append("")

    fig_path = PUB / "fig1_cost_f1.json"
    fig_path.write_text(json.dumps({"points": fig_points, "checked": PRICE_CHECKED}, indent=2), encoding="utf-8")
    lines.append(f"Machine-readable Fig 1 points: `{fig_path.relative_to(ROOT)}`.")
    lines.append("")
    lines.append("## Sources")
    lines.append("")
    lines.append(
        f"- Gemini pricing: https://ai.google.dev/gemini-api/docs/pricing (checked {PRICE_CHECKED})"
    )
    lines.append(
        f"- RunPod RTX 4090 Community: {RENTED_SOURCE} (checked {RENTED_CHECKED})"
    )
    lines.append(f"- Bench JSON: `{BENCH.relative_to(ROOT) if BENCH.exists() else 'PENDING'}`")
    lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
