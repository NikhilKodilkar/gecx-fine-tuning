#!/usr/bin/env python3
"""Write aggregate manifests + copy counts into data/r01/manifests/."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import INTERMEDIATE, MANIFESTS, RAW, ensure_dirs, read_jsonl  # noqa: E402

R01_NAMES = {
    1: "merchant_exports",
    2: "amazon_reviews_2023",
    3: "womens_clothing_ecommerce",
    4: "google_local_2021",
    5: "semeval_absa_en",
    6: "mams",
    7: "aste_acos_asqp",
    8: "amazon_2018_polarity_sample",
    9: "app_reviews",
    10: "google_play_developer_api",
    11: "hotel_515k_europe",
    12: "opener_en",
    13: "m_absa_en",
    14: "steam_ucsd",
    15: "brand24_mms",
    16: "steam_web_api_live",
    17: "imdb_maas",
}


def main() -> None:
    ensure_dirs()
    download_status_path = MANIFESTS / "download_status.json"
    download_status = {}
    if download_status_path.exists():
        download_status = json.loads(download_status_path.read_text(encoding="utf-8"))

    intermediate_counts = {}
    for path in sorted(INTERMEDIATE.glob("*.jsonl")):
        if path.name == "r01_finetune_ready.jsonl":
            continue
        n = sum(1 for _ in read_jsonl(path))
        intermediate_counts[path.name] = n

    ready_path = INTERMEDIATE / "r01_finetune_ready.jsonl"
    ready_n = sum(1 for _ in read_jsonl(ready_path)) if ready_path.exists() else 0

    labeled = 0
    unlabeled = 0
    polarity = 0
    absa = 0
    if ready_path.exists():
        for row in read_jsonl(ready_path):
            labels = row.get("labels") or {}
            status = labels.get("label_status")
            if status == "unlabeled" or labels.get("overall_sentiment") is None and not labels.get("aspects"):
                unlabeled += 1
            elif status == "absa_partial":
                absa += 1
                labeled += 1
            elif status == "polarity_only":
                polarity += 1
                labeled += 1
            else:
                labeled += 1

    dedupe = {}
    dedupe_path = MANIFESTS / "dedupe_report.json"
    if dedupe_path.exists():
        dedupe = json.loads(dedupe_path.read_text(encoding="utf-8"))

    inventory = []
    for i in range(1, 18):
        ds = (download_status.get("datasets") or {}).get(str(i), {})
        inventory.append(
            {
                "dataset_id": i,
                "name": ds.get("name") or R01_NAMES[i],
                "status": ds.get("status", "unknown"),
                "download_method": ds.get("download_method"),
                "local_path": ds.get("local_path"),
                "raw_rows": ds.get("raw_rows"),
                "retained_rows": ds.get("retained_rows"),
                "license_or_source": ds.get("license_or_source"),
                "source_url": ds.get("source_url"),
                "nikhil_next_step": ds.get("nikhil_next_step"),
                "sampling_note": ds.get("sampling_note"),
                "error": ds.get("error"),
            }
        )

    aggregate = {
        "download_status": download_status,
        "intermediate_counts": intermediate_counts,
        "finetune_ready_rows": ready_n,
        "finetune_ready_breakdown": {
            "labeled_total": labeled,
            "absa_partial": absa,
            "polarity_only": polarity,
            "unlabeled": unlabeled,
        },
        "dedupe": {
            "total_in": dedupe.get("total_in"),
            "total_out": dedupe.get("total_out"),
            "dropped": dedupe.get("dropped"),
            "residual_risk": dedupe.get("residual_risk"),
        },
        "inventory": inventory,
    }
    out = MANIFESTS / "r01_aggregate_manifest.json"
    out.write_text(json.dumps(aggregate, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    print(f"Fine-tune ready rows: {ready_n}")


if __name__ == "__main__":
    main()
