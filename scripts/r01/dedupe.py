#!/usr/bin/env python3
"""Deduplicate R01 intermediate JSONL at document / sentence id and text_hash level."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import INTERMEDIATE, MANIFESTS, ensure_dirs, read_jsonl, write_jsonl  # noqa: E402

# Prefer keeping earlier / higher-quality sources when text hashes collide.
PREFERENCE = [
    "05_semeval.jsonl",
    "06_mams.jsonl",
    "07_aste_acos_asqp.jsonl",
    "12_opener_en.jsonl",
    "13_m_absa_en.jsonl",
    "03_womens_clothing.jsonl",
    "02_amazon_2023.jsonl",
    "08_amazon_polarity.jsonl",
    "09_app_reviews.jsonl",
    "11_hotel_515k.jsonl",
    "04_google_local.jsonl",
    "14_steam_ucsd.jsonl",
    "17_imdb.jsonl",
]

ABSA_FAMILY = {"semeval_absa", "mams", "aste_v2", "acos", "asqp", "m_absa_en", "opener_en"}
AMAZON_FAMILY = {"amazon_2023", "amazon_polarity"}


def source_key(row: Dict[str, Any]) -> Tuple[str, ...]:
    sid = row.get("source_ids") or {}
    keys: List[str] = []
    for k in (
        "semeval_id",
        "mams_id",
        "sent_id",
        "parent_asin",
        "user_id",
        "timestamp",
        "item_id",
    ):
        if sid.get(k) is not None:
            keys.append(f"{k}={sid.get(k)}")
    if keys:
        return (row.get("dataset") or "",) + tuple(keys)
    return (row.get("dataset") or "", row.get("id") or "")


def main() -> None:
    ensure_dirs()
    seen_hash: Set[str] = set()
    seen_ids: Set[Tuple[str, ...]] = set()
    kept_rows: List[Dict[str, Any]] = []
    dropped = {
        "text_hash": 0,
        "source_id": 0,
        "absa_family_text": 0,
        "amazon_family_text": 0,
    }
    per_file_in: Dict[str, int] = {}
    per_file_out: Dict[str, int] = {}

    absa_hashes: Set[str] = set()
    amazon_hashes: Set[str] = set()

    files = [f for f in PREFERENCE if (INTERMEDIATE / f).exists()]
    # Also pick up any other intermediate jsonl
    for p in sorted(INTERMEDIATE.glob("*.jsonl")):
        if p.name not in files and p.name != "r01_finetune_ready.jsonl":
            files.append(p.name)

    for fname in files:
        path = INTERMEDIATE / fname
        n_in = 0
        n_out = 0
        for row in read_jsonl(path):
            n_in += 1
            sid = row.get("source_ids") or {}
            th = sid.get("text_hash") or ""
            sk = source_key(row)
            ds = row.get("dataset") or ""

            if sk in seen_ids and len(sk) > 1:
                dropped["source_id"] += 1
                continue

            # Within ABSA family, drop later exact text duplicates
            if ds in ABSA_FAMILY and th and th in absa_hashes:
                dropped["absa_family_text"] += 1
                continue

            # Amazon year / polarity overlaps
            if ds in AMAZON_FAMILY and th and th in amazon_hashes:
                dropped["amazon_family_text"] += 1
                continue

            # Global exact text hash (cross-corpus)
            if th and th in seen_hash:
                dropped["text_hash"] += 1
                continue

            if th:
                seen_hash.add(th)
                if ds in ABSA_FAMILY:
                    absa_hashes.add(th)
                if ds in AMAZON_FAMILY:
                    amazon_hashes.add(th)
            seen_ids.add(sk)
            kept_rows.append(row)
            n_out += 1
        per_file_in[fname] = n_in
        per_file_out[fname] = n_out
        print(f"{fname}: {n_in} -> {n_out}")

    out_path = INTERMEDIATE / "r01_finetune_ready.jsonl"
    write_jsonl(out_path, kept_rows)

    report = {
        "input_files": per_file_in,
        "output_files": per_file_out,
        "total_in": sum(per_file_in.values()),
        "total_out": len(kept_rows),
        "dropped": dropped,
        "output_path": str(out_path),
        "residual_risk": [
            "Paraphrase / near-duplicate reviews not detected (exact text_hash only).",
            "M-ABSA may contain translated or lightly edited SemEval sentences that survive hashing.",
            "Amazon 2023 vs older SNAP/2018 duplicates beyond the polarity sample are not exhaustively checked.",
            "Hotel 515k HF mirror may concatenate pos/neg fields; content overlap with OpeNER/SemEval hotels possible.",
            "Brand24 (#15) not downloaded — would introduce further cross-source duplicates when gated access is granted.",
        ],
        "preference_order": PREFERENCE,
    }
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / "dedupe_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"total_in": report["total_in"], "total_out": report["total_out"], "dropped": dropped}, indent=2))


if __name__ == "__main__":
    main()
