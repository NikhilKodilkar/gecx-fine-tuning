#!/usr/bin/env python3
"""Rerun gemini-3.7-flash few_shot on the 86 prior-auth test_novel calls with corrected D8.

No training. Uses a dedicated cache setting: few_shot_d8fix.
Does not mutate data/sft/system_prompt.txt (corrected D8 applied in-memory only).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "eval"))

from phase1_gemini_eval import (  # noqa: E402
    FEWSHOT,
    PUB,
    api_key,
    run_setting,
)
from score import load_jsonl  # noqa: E402

OLD_D8 = (
    "- D8: Prior authorization for a medication → intent insurance "
    "(sub_intent preauth_status)."
)
NEW_D8 = (
    "- D8: If the caller's primary ask is a medication refill and prior auth is "
    "only a blocker discovered during that refill workflow → intent "
    "prescription_refill (sub_intent prior_auth_needed). If the caller's "
    "primary ask is to check or pursue prior-authorization status → intent "
    "insurance (sub_intent preauth_status)."
)

IDS_PATH = ROOT / "reports" / "pub" / "publication_pack" / "prior_auth_ids_86.txt"
STABLE = ROOT / "reports" / "gecx_stable_v4_2.jsonl"
OUT_PREDS = (
    PUB
    / "preds"
    / "gemini_gemini-3.7-flash_few_shot_d8fix_test_novel_prior_auth86_preds.jsonl"
)
OUT_SUMMARY = (
    ROOT
    / "reports"
    / "pub"
    / "publication_pack"
    / "prior_auth_d8fix_few_shot_summary.json"
)


def gold_intent(row: dict) -> str | None:
    for m in row.get("messages") or []:
        if m.get("role") == "assistant":
            try:
                return str(json.loads(m["content"]).get("intent"))
            except Exception:
                return None
    return None


def pred_intent(row: dict) -> str:
    if row.get("error") and not row.get("prediction"):
        return "__ERROR__"
    p = row.get("prediction")
    if isinstance(p, dict) and p.get("intent") is not None:
        return str(p["intent"])
    return "__UNKNOWN__"


def apply_corrected_d8(system: str) -> str:
    if OLD_D8 not in system:
        raise SystemExit("Could not find OLD_D8 line in system prompt; aborting")
    return system.replace(OLD_D8, NEW_D8, 1)


def load_ids(path: Path) -> list[str]:
    ids: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s:
            ids.append(s)
    return ids


def main() -> None:
    key = api_key()
    system = apply_corrected_d8(
        (ROOT / "data" / "sft" / "system_prompt.txt").read_text(encoding="utf-8")
    )
    schema = json.loads(
        (ROOT / "data" / "sft" / "label_schema.json").read_text(encoding="utf-8")
    )
    few_meta = json.loads(FEWSHOT.read_text(encoding="utf-8"))
    train = {r["id"]: r for r in load_jsonl(ROOT / "data" / "sft" / "train.jsonl")}
    fewshots = [train[i] for i in few_meta["fewshot_ids"].values() if i in train]

    id_set = set(load_ids(IDS_PATH))
    all_rows = load_jsonl(ROOT / "data" / "sft" / "test_novel.jsonl")
    rows = [r for r in all_rows if r["id"] in id_set]
    if len(rows) != 86:
        raise SystemExit(f"Expected 86 rows, got {len(rows)}")

    model = "gemini-3.7-flash"
    setting = "few_shot_d8fix"
    print(f"Running {model} {setting} on {len(rows)} prior-auth novel calls", flush=True)
    print(f"Corrected D8:\n{NEW_D8}", flush=True)

    preds = run_setting(
        key,
        model,
        setting,
        "test_novel",
        rows,
        system,
        schema,
        fewshots,
        use_structured=False,
        thinking_budget=0,
        max_output_tokens=2048,
        workers=4,
    )

    OUT_PREDS.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PREDS.open("w", encoding="utf-8") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"wrote {OUT_PREDS}", flush=True)

    # baseline few_shot (old D8) on same 86
    baseline_path = (
        PUB / "preds" / "gemini_gemini-3.7-flash_few_shot_test_novel_preds.jsonl"
    )
    baseline = {r["id"]: r for r in load_jsonl(baseline_path)}

    before_ok = 0
    after_ok = 0
    before_err = 0
    after_err = 0
    conf_before: dict[str, int] = {}
    conf_after: dict[str, int] = {}
    details = []
    for ex, prow in zip(rows, preds):
        gid = gold_intent(ex)
        b = pred_intent(baseline.get(ex["id"]) or {})
        a = pred_intent(prow)
        if b == gid:
            before_ok += 1
        else:
            before_err += 1
            k = f"{gid}->{b}"
            conf_before[k] = conf_before.get(k, 0) + 1
        if a == gid:
            after_ok += 1
        else:
            after_err += 1
            k = f"{gid}->{a}"
            conf_after[k] = conf_after.get(k, 0) + 1
        details.append(
            {
                "id": ex["id"],
                "gold": gid,
                "before_few_shot": b,
                "after_d8fix": a,
                "before_correct": b == gid,
                "after_correct": a == gid,
            }
        )

    summary = {
        "n": 86,
        "model": model,
        "setting_after": setting,
        "corrected_d8": NEW_D8,
        "before": {
            "source": str(baseline_path),
            "intent_correct": before_ok,
            "intent_accuracy": round(before_ok / 86, 4),
            "errors": conf_before,
        },
        "after": {
            "source": str(OUT_PREDS),
            "intent_correct": after_ok,
            "intent_accuracy": round(after_ok / 86, 4),
            "errors": conf_after,
            "api_errors": sum(
                1 for d in details if d["after_d8fix"] == "__ERROR__"
            ),
        },
        "details": details,
    }
    OUT_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"wrote {OUT_SUMMARY}", flush=True)
    print(
        f"BEFORE intent acc {before_ok}/86 ({summary['before']['intent_accuracy']})",
        flush=True,
    )
    print(
        f"AFTER  intent acc {after_ok}/86 ({summary['after']['intent_accuracy']})",
        flush=True,
    )


if __name__ == "__main__":
    main()
