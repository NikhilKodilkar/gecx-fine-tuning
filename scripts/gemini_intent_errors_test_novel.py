#!/usr/bin/env python3
"""Intent confusion + error sub_intent breakdown for Q8_0 + Gemini on test_novel.

Writes reports/pub/intent_errors_test_novel_final.md
(also refreshes reports/pub/gemini_intent_errors_test_novel.md as a copy pointer note).

No API calls.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score import gold_from_example, load_jsonl, pred_from_row  # noqa: E402

PUB = ROOT / "reports" / "pub"
PREDS = PUB / "preds"
GOLD_PATH = ROOT / "data" / "sft" / "test_novel.jsonl"
STABLE_PATH = ROOT / "reports" / "gecx_stable_v4_2.jsonl"
SYSTEM_PROMPT_PATH = ROOT / "data" / "sft" / "system_prompt.txt"
OUT_MD = PUB / "intent_errors_test_novel_final.md"
OUT_LEGACY = PUB / "gemini_intent_errors_test_novel.md"

GEMINI_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.7-flash",
    "gemini-3.1-pro-preview",
)
SETTINGS = (
    "zero_shot",
    "few_shot",
    "structured",
    "zero_shot_thinking_default",
    # few_shot+rules SKIPPED — redundant; see gemini_flash_few_shot_rules_status.md
)

# sub_intents treated as prior-auth-for-medication
PRIOR_AUTH_SUBS = {
    "prior_auth_needed",
    "preauth_status",
    "prior_auth",
    "prior_authorization",
}


def sub_intent_from_stable(row: dict) -> str:
    eo = row.get("expected_output")
    if isinstance(eo, dict):
        for k in ("sub_intent", "subintent", "subIntent"):
            if eo.get(k):
                return str(eo[k])
        labels = eo.get("labels")
        if isinstance(labels, dict):
            for k in ("sub_intent", "subintent"):
                if labels.get(k):
                    return str(labels[k])
    sc = row.get("scenario")
    if isinstance(sc, dict):
        for k in ("sub_intent", "subintent", "subIntent"):
            if sc.get(k):
                return str(sc[k])
        for nested_key in ("labels", "expected", "gold"):
            nested = sc.get(nested_key)
            if isinstance(nested, dict):
                for k in ("sub_intent", "subintent"):
                    if nested.get(k):
                        return str(nested[k])
    meta = row.get("meta")
    if isinstance(meta, dict):
        for k in ("sub_intent", "subintent"):
            if meta.get(k):
                return str(meta[k])
    for k in ("sub_intent", "subintent"):
        if row.get(k):
            return str(row[k])
    return "(unknown)"


def find_line_containing(prompt_text: str, needles: list[str]) -> tuple[bool, str]:
    lines = prompt_text.splitlines()
    for line in lines:
        low = line.lower()
        for n in needles:
            if n.lower() in low:
                return True, line.strip()
    return False, ""


def pred_intent(row: dict | None) -> str:
    if row is None:
        return "__MISSING__"
    if row.get("invalid") is True:
        return "__INVALID__"
    pred, err = pred_from_row(row)
    if err or pred is None:
        return "__INVALID__"
    intent = pred.get("intent")
    if intent is None:
        return "__INVALID__"
    return str(intent)


def is_prior_auth_sub(sub: str) -> bool:
    low = sub.lower().replace("-", "_").replace(" ", "_")
    if low in PRIOR_AUTH_SUBS:
        return True
    if "prior_auth" in low or "preauth" in low:
        return True
    return False


def analyze_preds(
    gold_rows: list[dict],
    stable_by_id: dict[str, dict],
    pred_map: dict[str, dict],
) -> dict:
    confusion: Counter[tuple[str, str]] = Counter()
    gold_counts: Counter[str] = Counter()
    err_sub: Counter[str] = Counter()
    err_pairs: Counter[tuple[str, str, str]] = Counter()
    n_err = 0
    n_ok = 0
    n_invalid = 0
    # prior-auth pharmacy confusion
    pa_gold_refill_pred_insurance = 0
    pa_gold_insurance_pred_refill = 0
    pa_gold_refill_pred_refill = 0
    pa_total = 0
    pa_errors = 0

    for gex in gold_rows:
        gid = gex["id"]
        gold = gold_from_example(gex)
        g_intent = str(gold.get("intent"))
        gold_counts[g_intent] += 1
        p_intent = pred_intent(pred_map.get(gid))
        confusion[(g_intent, p_intent)] += 1
        st = stable_by_id.get(gid)
        sub = sub_intent_from_stable(st) if st else "(no_stable)"
        prior = is_prior_auth_sub(sub)

        if prior:
            pa_total += 1
            if g_intent == "prescription_refill" and p_intent == "insurance":
                pa_gold_refill_pred_insurance += 1
            if g_intent == "insurance" and p_intent == "prescription_refill":
                pa_gold_insurance_pred_refill += 1
            if g_intent == "prescription_refill" and p_intent == "prescription_refill":
                pa_gold_refill_pred_refill += 1

        if p_intent in ("__INVALID__", "__MISSING__"):
            n_invalid += 1
            n_err += 1
            if prior:
                pa_errors += 1
        elif p_intent != g_intent:
            n_err += 1
            err_sub[sub] += 1
            err_pairs[(g_intent, p_intent, sub)] += 1
            if prior:
                pa_errors += 1
        else:
            n_ok += 1

    return {
        "confusion": confusion,
        "gold_counts": gold_counts,
        "err_sub": err_sub,
        "err_pairs": err_pairs,
        "n_err": n_err,
        "n_ok": n_ok,
        "n_invalid": n_invalid,
        "pa_total": pa_total,
        "pa_errors": pa_errors,
        "pa_gold_refill_pred_insurance": pa_gold_refill_pred_insurance,
        "pa_gold_insurance_pred_refill": pa_gold_insurance_pred_refill,
        "pa_gold_refill_pred_refill": pa_gold_refill_pred_refill,
    }


def append_section(lines: list[str], title: str, pred_path: Path, stats: dict, n_gold: int) -> None:
    lines.append(f"## {title}")
    lines.append("")
    if not pred_path.exists():
        lines.append(f"**Missing preds:** `{pred_path.as_posix()}`")
        lines.append("")
        return
    lines.append(
        f"Preds: `{pred_path.name}` · correct={stats['n_ok']} · errors={stats['n_err']} "
        f"(incl. invalid/missing={stats['n_invalid']}) · n={n_gold}"
    )
    lines.append("")
    lines.append("### Confusion: gold intent → predicted intent (counts)")
    lines.append("")
    gold_labels = sorted(stats["gold_counts"].keys())
    pred_labels = sorted({p for (_, p) in stats["confusion"].keys()})
    header = "| gold \\ pred | " + " | ".join(pred_labels) + " | row n |"
    sep = "|---|" + "|".join(["---:" for _ in pred_labels]) + "|---:|"
    lines.append(header)
    lines.append(sep)
    for g in gold_labels:
        cells = []
        row_n = 0
        for p in pred_labels:
            c = stats["confusion"][(g, p)]
            row_n += c
            cells.append(str(c) if c else "·")
        lines.append(f"| {g} | " + " | ".join(cells) + f" | {row_n} |")
    lines.append("")

    lines.append("### Top sub_intents behind intent errors")
    lines.append("")
    if not stats["err_sub"]:
        lines.append("(no intent errors, or only invalid/missing without label mismatch)")
    else:
        lines.append("| sub_intent (gold/stable) | error count |")
        lines.append("|---|---:|")
        for sub, c in stats["err_sub"].most_common(15):
            lines.append(f"| {sub} | {c} |")
        lines.append("")
        lines.append("Top gold→pred×sub_intent triples:")
        lines.append("")
        lines.append("| gold | predicted | sub_intent | n |")
        lines.append("|---|---|---|---:|")
        for (g, p, sub), c in stats["err_pairs"].most_common(15):
            lines.append(f"| {g} | {p} | {sub} | {c} |")
    lines.append("")

    lines.append("### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance")
    lines.append("")
    lines.append(
        f"- Prior-auth sub_intent calls (stable): **{stats['pa_total']}** "
        f"(intent errors among them: {stats['pa_errors']})"
    )
    lines.append(
        f"- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): "
        f"**{stats['pa_gold_refill_pred_insurance']}**"
    )
    lines.append(
        f"- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): "
        f"**{stats['pa_gold_insurance_pred_refill']}**"
    )
    lines.append(
        f"- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: "
        f"**{stats['pa_gold_refill_pred_refill']}**"
    )
    lines.append("")


def main() -> int:
    gold_rows = load_jsonl(GOLD_PATH)
    stable_by_id = {r["id"]: r for r in load_jsonl(STABLE_PATH) if "id" in r}
    system_prompt = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

    d8_found, d8_quote = find_line_containing(
        system_prompt,
        [
            "Prior authorization for a medication",
            "D8:",
            "preauth_status",
        ],
    )
    # Exact "last two caller turns" wording
    last_two_found, last_two_quote = find_line_containing(
        system_prompt,
        ["last two caller", "last two turns", "caller's last two"],
    )
    sentiment_found, sentiment_quote = find_line_containing(
        system_prompt,
        ["Sentiment from the caller's last", "Sentiment from the caller"],
    )

    lines: list[str] = []
    lines.append("# Intent errors — test_novel (Q8_0 + Gemini)")
    lines.append("")
    lines.append(f"**Gold:** `{GOLD_PATH.as_posix()}` (n={len(gold_rows)})")
    lines.append(f"**Stable metadata:** `{STABLE_PATH.as_posix()}`")
    lines.append(
        f"**System prompt Gemini receives (prepended):** `{SYSTEM_PROMPT_PATH.as_posix()}`"
    )
    lines.append("")
    lines.append("## Prompt rules Gemini received")
    lines.append("")
    lines.append("### (a) Prior-auth → insurance")
    lines.append("")
    if d8_found:
        lines.append("**Present (YES).** Exact line:")
        lines.append("")
        lines.append(f"> {d8_quote}")
    else:
        lines.append("**Absent (NO).**")
    lines.append("")
    lines.append("### (b) Sentiment = last two caller turns")
    lines.append("")
    if last_two_found:
        lines.append('**Present (YES)** with exact "last two" wording:')
        lines.append("")
        lines.append(f"> {last_two_quote}")
    else:
        lines.append(
            '**Absent (NO)** for exact wording "last two caller turns".'
        )
        if sentiment_found:
            lines.append("Related sentiment-scope line that *is* in the prompt:")
            lines.append("")
            lines.append(f"> {sentiment_quote}")
    lines.append("")
    rules_preds = PREDS / "gemini_gemini-3.7-flash_few_shot+rules_test_novel_preds.jsonl"
    lines.append("### few_shot+rules (gemini-3.7-flash / test_novel)")
    lines.append("")
    if not last_two_found:
        lines.append(
            "Because exact (b) was absent, **`gemini-3.7-flash` / `few_shot+rules` was run** "
            "with an appended rules block (D8 + last-two-turns sentiment). "
            f"Preds: `{'present' if rules_preds.exists() else 'MISSING'}` "
            f"`{rules_preds.name}`."
        )
        lines.append("")
        lines.append("Extra rules block appended by Phase 1 for this setting:")
        lines.append("")
        lines.append(
            "> Additional labeling rules (must follow):\n"
            "> - D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).\n"
            "> - Sentiment: use only the caller's last two turns "
            "(ignore earlier caller turns and agent turns)."
        )
    else:
        lines.append("Not required (both rules already present with exact wording).")
    lines.append("")
    lines.append(
        "Phase 1 `build_prompt` prepends `system_prompt.txt` to every Gemini call."
    )
    lines.append("")

    # Q8_0
    q8_path = ROOT / "reports" / "runC_q8_0_test_novel_preds.jsonl"
    if q8_path.exists():
        q8_map = {r["id"]: r for r in load_jsonl(q8_path) if "id" in r}
        append_section(
            lines,
            "Q8_0",
            q8_path,
            analyze_preds(gold_rows, stable_by_id, q8_map),
            len(gold_rows),
        )
    else:
        lines.append("## Q8_0")
        lines.append("")
        lines.append(f"**Missing preds:** `{q8_path.as_posix()}`")
        lines.append("")

    for model in GEMINI_MODELS:
        for setting in SETTINGS:
            if setting == "few_shot+rules" and model != "gemini-3.7-flash":
                continue
            pred_path = PREDS / f"gemini_{model}_{setting}_test_novel_preds.jsonl"
            if not pred_path.exists():
                lines.append(f"## {model} / {setting}")
                lines.append("")
                lines.append(f"**Missing preds:** `{pred_path.as_posix()}`")
                lines.append("")
                continue
            pred_map = {r["id"]: r for r in load_jsonl(pred_path) if "id" in r}
            stats = analyze_preds(gold_rows, stable_by_id, pred_map)
            append_section(lines, f"{model} / {setting}", pred_path, stats, len(gold_rows))

    text = "\n".join(lines)
    OUT_MD.write_text(text, encoding="utf-8")
    OUT_LEGACY.write_text(
        text
        + "\n\n---\n\n*Canonical copy:* `reports/pub/intent_errors_test_novel_final.md`\n",
        encoding="utf-8",
    )
    print(f"wrote {OUT_MD}")
    print(f"d8_present={d8_found}")
    print(f"last_two_present={last_two_found}")
    print(f"sentiment_related_present={sentiment_found}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
