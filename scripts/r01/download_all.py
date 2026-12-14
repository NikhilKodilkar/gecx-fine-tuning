#!/usr/bin/env python3
"""Download publicly obtainable R01 English review datasets (sampled where huge)."""

from __future__ import annotations

import gzip
import io
import json
import os
import random
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# Allow running as script from repo root
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    RAW,
    SEED,
    USER_AGENT,
    download_text,
    download_url,
    ensure_dirs,
    github_raw,
    parse_aste_line,
    parse_mams_xml,
    parse_semeval_xml,
    slugify,
)

STATUS: Dict[str, Any] = {"datasets": {}, "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def set_status(num: int, **kwargs: Any) -> None:
    key = str(num)
    cur = STATUS["datasets"].get(key, {"dataset_id": num})
    cur.update(kwargs)
    STATUS["datasets"][key] = cur


def save_status() -> None:
    ensure_dirs()
    path = RAW.parent / "manifests" / "download_status.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    STATUS["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    path.write_text(json.dumps(STATUS, indent=2), encoding="utf-8")


def http_get_bytes(url: str, timeout: int = 180) -> bytes:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read()


def stream_gz_lines(url: str, max_keep: int, seed: int = SEED, timeout: int = 600):
    """Stream gzip JSON lines / loose JSON objects; reservoir-sample up to max_keep."""
    req = Request(url, headers={"User-Agent": USER_AGENT})
    rng = random.Random(seed)
    sample: List[str] = []
    seen = 0
    with urlopen(req, timeout=timeout) as resp:
        with gzip.GzipFile(fileobj=resp) as gz:
            buf = io.TextIOWrapper(gz, encoding="utf-8", errors="replace")
            for line in buf:
                line = line.strip()
                if not line:
                    continue
                seen += 1
                if len(sample) < max_keep:
                    sample.append(line)
                else:
                    j = rng.randint(0, seen - 1)
                    if j < max_keep:
                        sample[j] = line
                if seen % 200000 == 0:
                    print(f"  ... streamed {seen} lines, keeping {len(sample)}")
    return seen, sample


# ---------------------------------------------------------------------------
# #1 Merchant exports — blocked
# ---------------------------------------------------------------------------
def dl_01_merchant() -> None:
    set_status(
        1,
        name="merchant_exports",
        status="blocked",
        download_method="N/A — first-party merchant / Judge.me / Yotpo / Bazaarvoice exports",
        local_path=None,
        raw_rows=0,
        retained_rows=0,
        license_or_source="Merchant DPA required",
        source_url=None,
        nikhil_next_step=(
            "Obtain signed data-sharing + DPA with each merchant; export reviews "
            "(Judge.me / Yotpo / Bazaarvoice / store admin) as CSV/JSON into data/r01/raw/01_merchant/."
        ),
    )


# ---------------------------------------------------------------------------
# #2 Amazon Reviews 2023 — stream mid-size categories
# ---------------------------------------------------------------------------
def dl_02_amazon_2023() -> None:
    """Sample English product reviews by streaming smaller category JSONL files from HF."""
    out_dir = RAW / "02_amazon_2023"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Prefer smaller / product-relevant categories (avoid 20GB+ Clothing/Electronics dumps)
    categories = [
        ("All_Beauty", 5000),
        ("Gift_Cards", 2000),
        ("Digital_Music", 3000),
        ("Health_and_Personal_Care", 5000),
        ("Handmade_Products", 5000),
    ]
    total_raw = 0
    total_kept = 0
    paths = []
    try:
        for cat, cap in categories:
            url = (
                "https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/"
                f"resolve/main/raw/review_categories/{cat}.jsonl"
            )
            print(f"[2] Amazon 2023 HTTP-stream {cat} cap={cap}")
            req = Request(url, headers={"User-Agent": USER_AGENT})
            kept = []
            seen = 0
            nonempty = 0
            rng = random.Random(SEED + (sum(ord(c) for c in cat) % 10000))
            with urlopen(req, timeout=600) as resp:
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    seen += 1
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    text = (row.get("text") or "").strip()
                    if len(text) < 20:
                        continue
                    nonempty += 1
                    item = {
                        "rating": row.get("rating"),
                        "title": row.get("title"),
                        "text": text,
                        "asin": row.get("asin"),
                        "parent_asin": row.get("parent_asin"),
                        "user_id": row.get("user_id"),
                        "timestamp": row.get("timestamp"),
                        "category": cat,
                    }
                    if len(kept) < cap:
                        kept.append(item)
                    else:
                        j = rng.randint(0, nonempty - 1)
                        if j < cap:
                            kept[j] = item
                    # Early stop after enough non-empty for diversity (still streams prefix)
                    if nonempty >= cap * 25 and len(kept) >= cap:
                        break
            total_raw += seen
            total_kept += len(kept)
            out = out_dir / f"{cat}.jsonl"
            with out.open("w", encoding="utf-8") as f:
                for item in kept:
                    f.write(json.dumps(item, ensure_ascii=False) + "\n")
            paths.append(str(out))
            print(f"  kept {len(kept)} / streamed {seen} (nonempty={nonempty}) -> {out}")
        set_status(
            2,
            name="amazon_reviews_2023",
            status="sampled",
            download_method="HF raw JSONL HTTP stream (no dataset script) McAuley-Lab/Amazon-Reviews-2023",
            local_path=str(out_dir),
            raw_rows=total_raw,
            retained_rows=total_kept,
            license_or_source="UCSD McAuley Lab Amazon Reviews 2023 (lawyer-cleared 2026-12-14)",
            source_url="https://amazon-reviews-2023.github.io/",
            sampling_note=(
                f"Categories {[c for c, _ in categories]}; caps {dict(categories)}; "
                f"seed={SEED}; early-stop after ~25x cap non-empty lines per category"
            ),
            files=paths,
        )
    except Exception as e:
        set_status(
            2,
            name="amazon_reviews_2023",
            status="blocked",
            error=str(e),
            download_method="HF raw JSONL HTTP stream",
            source_url="https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023",
        )


# ---------------------------------------------------------------------------
# #3 Women's clothing — HF mirror of Kaggle
# ---------------------------------------------------------------------------
def dl_03_clothing() -> None:
    from datasets import load_dataset

    out_dir = RAW / "03_womens_clothing"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        ds = load_dataset("saattrupdan/womens-clothing-ecommerce-reviews")
        n = 0
        out = out_dir / "reviews.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for split, split_ds in ds.items():
                for i, row in enumerate(split_ds):
                    text = (row.get("review_text") or "").strip()
                    if not text:
                        continue
                    rec = dict(row)
                    rec["split"] = split
                    rec["row_index"] = i
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    n += 1
        set_status(
            3,
            name="womens_clothing_ecommerce",
            status="downloaded",
            download_method="HF saattrupdan/womens-clothing-ecommerce-reviews (Kaggle mirror)",
            local_path=str(out),
            raw_rows=n,
            retained_rows=n,
            license_or_source="Kaggle nicapotato/womens-ecommerce-clothing-reviews; uploader claims CC0",
            source_url="https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews",
            hf_id="saattrupdan/womens-clothing-ecommerce-reviews",
        )
    except Exception as e:
        set_status(3, name="womens_clothing_ecommerce", status="blocked", error=str(e),
                   nikhil_next_step="Set Kaggle API credentials or HF token and re-run.")


# ---------------------------------------------------------------------------
# #4 Google Local — Alaska shard (~37MB) then sample
# ---------------------------------------------------------------------------
def dl_04_google_local() -> None:
    out_dir = RAW / "04_google_local"
    out_dir.mkdir(parents=True, exist_ok=True)
    url = "https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/review-Alaska_10.json.gz"
    dest = out_dir / "review-Alaska_10.json.gz"
    cap = 10000
    try:
        print(f"[4] Downloading Google Local Alaska shard ({url})")
        download_url(url, dest, timeout=600)
        # File is JSON array or JSONL-ish gzip — McAuley often uses one JSON object per line
        kept = []
        seen = 0
        rng = random.Random(SEED)
        with gzip.open(dest, "rt", encoding="utf-8", errors="replace") as f:
            first = f.read(1)
            f.seek(0)
            if first == "[":
                data = json.load(f)
                for row in data:
                    seen += 1
                    text = (row.get("text") or row.get("reviewText") or "").strip()
                    if len(text) < 20:
                        continue
                    if len(kept) < cap:
                        kept.append(row)
                    else:
                        j = rng.randint(0, seen - 1)
                        if j < cap:
                            kept[j] = row
            else:
                f.seek(0)
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    seen += 1
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        # loose python dict
                        try:
                            row = eval(line, {"__builtins__": {}}, {})
                        except Exception:
                            continue
                    text = (row.get("text") or row.get("reviewText") or "").strip()
                    if len(text) < 20:
                        continue
                    if len(kept) < cap:
                        kept.append(row)
                    else:
                        j = rng.randint(0, seen - 1)
                        if j < cap:
                            kept[j] = row
        out = out_dir / "alaska_sample.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for row in kept:
                f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        set_status(
            4,
            name="google_local_2021",
            status="sampled",
            download_method="UCSD Google Local 2021 state shard review-Alaska_10.json.gz + reservoir sample",
            local_path=str(out),
            raw_rows=seen,
            retained_rows=len(kept),
            license_or_source="UCSD McAuley Lab Google Local 2021",
            source_url="https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/",
            sampling_note=f"Alaska shard; cap={cap}; seed={SEED}",
            shard_gz=str(dest),
        )
    except Exception as e:
        set_status(4, name="google_local_2021", status="blocked", error=str(e), source_url=url)


# ---------------------------------------------------------------------------
# #5 SemEval ABSA English
# ---------------------------------------------------------------------------
SEMEVAL_FILES = [
    # 2014
    ("2014_laptop_train", "SemEval 2014 Task 4/Laptops_Train.xml", "laptop"),
    ("2014_rest_train", "SemEval 2014 Task 4/Restaurants_Train.xml", "restaurant"),
    ("2014_laptop_test", "SemEval 2014 Task 4/ABSA_TestData_PhaseB/Laptops_Test_Data_phaseB.xml", "laptop"),
    ("2014_rest_test", "SemEval 2014 Task 4/ABSA_TestData_PhaseB/Restaurants_Test_Data_phaseB.xml", "restaurant"),
    # 2015
    ("2015_laptop_train", "SemEval 2015 Task 12/ABSA15_LaptopsTrain/ABSA-15_Laptops_Train_Data.xml", "laptop"),
    ("2015_rest_train", "SemEval 2015 Task 12/ABSA15_RestaurantsTrain/ABSA-15_Restaurants_Train_Final.xml", "restaurant"),
    ("2015_laptop_test", "SemEval 2015 Task 12/Gold Annotation/ABSA15_Laptops_Test.xml", "laptop"),
    ("2015_rest_test", "SemEval 2015 Task 12/Gold Annotation/ABSA15_Restaurants_Test.xml", "restaurant"),
    ("2015_hotel_test", "SemEval 2015 Task 12/Gold Annotation/ABSA15_Hotels_Test.xml", "hotel"),
    # 2016
    ("2016_laptop_train", "SemEval 2016 Task 5/Laptop Training/ABSA16_Laptops_Train_SB1_v2.xml", "laptop"),
    ("2016_rest_train", "SemEval 2016 Task 5/Restaurant Training/ABSA16_Restaurants_Train_SB1_v2.xml", "restaurant"),
]


def dl_05_semeval() -> None:
    out_dir = RAW / "05_semeval"
    out_dir.mkdir(parents=True, exist_ok=True)
    repo = "kmayutrisna/SemEval-Dataset"
    branch = "main"
    total = 0
    files_ok = []
    try:
        for tag, rel, domain in SEMEVAL_FILES:
            # URL-encode spaces
            from urllib.parse import quote
            path_enc = "/".join(quote(p, safe="") for p in rel.split("/"))
            url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path_enc}"
            dest = out_dir / f"{tag}.xml"
            print(f"[5] SemEval {tag}")
            try:
                download_url(url, dest)
            except Exception as e:
                print(f"  FAIL {tag}: {e}")
                continue
            rows = parse_semeval_xml(dest.read_bytes(), tag)
            meta = out_dir / f"{tag}.parsed.jsonl"
            with meta.open("w", encoding="utf-8") as f:
                for r in rows:
                    r["domain"] = domain
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            total += len(rows)
            files_ok.append(tag)
        set_status(
            5,
            name="semeval_absa_en",
            status="downloaded" if files_ok else "blocked",
            download_method=f"GitHub mirror {repo}",
            local_path=str(out_dir),
            raw_rows=total,
            retained_rows=total,
            license_or_source="SemEval / META-SHARE research collection",
            source_url="https://alt.qcri.org/semeval2014/task4/",
            files=files_ok,
        )
    except Exception as e:
        set_status(5, name="semeval_absa_en", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #6 MAMS
# ---------------------------------------------------------------------------
def dl_06_mams() -> None:
    out_dir = RAW / "06_mams"
    out_dir.mkdir(parents=True, exist_ok=True)
    base = "https://raw.githubusercontent.com/siat-nlp/MAMS-for-ABSA/master/data"
    total = 0
    try:
        for kind in ("ATSA", "ACSA"):
            for split in ("train", "val", "test"):
                url = f"{base}/MAMS-{kind}/raw/{split}.xml"
                dest = out_dir / f"{kind}_{split}.xml"
                print(f"[6] MAMS {kind} {split}")
                download_url(url, dest)
                rows = parse_mams_xml(dest.read_text(encoding="utf-8"), split)
                out = out_dir / f"{kind}_{split}.jsonl"
                with out.open("w", encoding="utf-8") as f:
                    for r in rows:
                        r["kind"] = kind
                        f.write(json.dumps(r, ensure_ascii=False) + "\n")
                total += len(rows)
        set_status(
            6,
            name="mams",
            status="downloaded",
            download_method="GitHub siat-nlp/MAMS-for-ABSA raw XML",
            local_path=str(out_dir),
            raw_rows=total,
            retained_rows=total,
            license_or_source="Apache-2.0 repo; text from Citysearch",
            source_url="https://github.com/siat-nlp/MAMS-for-ABSA",
        )
    except Exception as e:
        set_status(6, name="mams", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #7 ASTE-Data-V2 + ACOS (+ ASQP rest15/16 if present)
# ---------------------------------------------------------------------------
def dl_07_aste_acos() -> None:
    out_dir = RAW / "07_aste_acos_asqp"
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    try:
        # ASTE-Data-V2
        domains = ["14lap", "14res", "15res", "16res"]
        splits = ["train_triplets.txt", "dev_triplets.txt", "test_triplets.txt"]
        for dom in domains:
            for split_file in splits:
                url = github_raw(
                    "xuuuluuu/SemEval-Triplet-data",
                    f"ASTE-Data-V2-EMNLP2020/{dom}/{split_file}",
                    branch="master",
                )
                dest = out_dir / f"aste_{dom}_{split_file}"
                print(f"[7] ASTE {dom} {split_file}")
                download_url(url, dest)
                rows = []
                for line in dest.read_text(encoding="utf-8", errors="replace").splitlines():
                    parsed = parse_aste_line(line)
                    if parsed:
                        parsed["domain"] = dom
                        parsed["split"] = split_file.split("_")[0]
                        rows.append(parsed)
                out = out_dir / f"aste_{dom}_{split_file}.jsonl"
                with out.open("w", encoding="utf-8") as f:
                    for r in rows:
                        f.write(json.dumps(r, ensure_ascii=False) + "\n")
                total += len(rows)

        # ACOS
        acos_files = [
            "data/Laptop-ACOS/laptop_quad_train.tsv",
            "data/Laptop-ACOS/laptop_quad_dev.tsv",
            "data/Laptop-ACOS/laptop_quad_test.tsv",
            "data/Restaurant-ACOS/rest16_quad_train.tsv",
            "data/Restaurant-ACOS/rest16_quad_dev.tsv",
            "data/Restaurant-ACOS/rest16_quad_test.tsv",
        ]
        for rel in acos_files:
            url = github_raw("NUSTM/ACOS", rel, branch="main")
            name = rel.replace("/", "_")
            dest = out_dir / name
            print(f"[7] ACOS {rel}")
            download_url(url, dest)
            n = sum(1 for line in dest.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())
            total += n

        # ASQP / ABSA-QUAD rest15/16 (default branch is master)
        for dom in ("rest15", "rest16"):
            for split in ("train.txt", "dev.txt", "test.txt"):
                url = github_raw("IsakZhang/ABSA-QUAD", f"data/{dom}/{split}", branch="master")
                dest = out_dir / f"asqp_{dom}_{split}"
                try:
                    download_url(url, dest)
                    n = sum(1 for line in dest.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())
                    total += n
                    print(f"[7] ASQP {dom} {split}: {n}")
                except Exception as e:
                    print(f"[7] ASQP skip {dom}/{split}: {e}")

        set_status(
            7,
            name="aste_acos_asqp",
            status="downloaded",
            download_method="GitHub xuuuluuu/SemEval-Triplet-data + NUSTM/ACOS + IsakZhang/ABSA-QUAD",
            local_path=str(out_dir),
            raw_rows=total,
            retained_rows=total,
            license_or_source="Inherits SemEval / Amazon terms; research redistributions",
            source_url="https://github.com/xuuuluuu/SemEval-Triplet-data",
        )
    except Exception as e:
        set_status(7, name="aste_acos_asqp", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #8 Amazon 2018 / polarity — use HF amazon_polarity sample (avoid 233M dump)
# ---------------------------------------------------------------------------
def dl_08_amazon_polarity() -> None:
    from datasets import load_dataset

    out_dir = RAW / "08_amazon_2018_polarity"
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = 15000
    try:
        print(f"[8] amazon_polarity sample cap={cap}")
        ds = load_dataset("fancyzhx/amazon_polarity", split="train", streaming=True)
        kept = []
        seen = 0
        rng = random.Random(SEED)
        for row in ds:
            seen += 1
            text = (row.get("content") or "").strip()
            if len(text) < 20:
                continue
            item = {"title": row.get("title"), "content": text, "label": row.get("label")}
            if len(kept) < cap:
                kept.append(item)
            else:
                j = rng.randint(0, seen - 1)
                if j < cap:
                    kept[j] = item
            if seen >= cap * 30:
                break
        out = out_dir / "amazon_polarity_sample.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for item in kept:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        set_status(
            8,
            name="amazon_2018_polarity_sample",
            status="sampled",
            download_method="HF fancyzhx/amazon_polarity streaming sample (proxy for 2018/SNAP; no 233M dump)",
            local_path=str(out),
            raw_rows=seen,
            retained_rows=len(kept),
            license_or_source="Amazon polarity (Zhang et al.); overlaps Amazon product review lineage",
            source_url="https://huggingface.co/datasets/fancyzhx/amazon_polarity",
            sampling_note=f"cap={cap}; seed={SEED}; full 2018 corpus not materialized",
            residual_overlap="High textual overlap risk with #2 Amazon 2023; dedupe by text_hash",
        )
    except Exception as e:
        set_status(8, name="amazon_2018_polarity_sample", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #9 App reviews
# ---------------------------------------------------------------------------
def dl_09_app_reviews() -> None:
    from datasets import load_dataset

    out_dir = RAW / "09_app_reviews"
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = 12000
    try:
        print(f"[9] sealuzh/app_reviews cap={cap}")
        ds = load_dataset("sealuzh/app_reviews", split="train", streaming=True)
        kept = []
        seen = 0
        rng = random.Random(SEED)
        for row in ds:
            seen += 1
            text = (row.get("review") or row.get("text") or "").strip()
            if len(text) < 10:
                # try other fields
                text = " ".join(str(row.get(k) or "") for k in row.keys()).strip()
            # Prefer proper review field
            if "review" in row and row["review"]:
                text = str(row["review"]).strip()
            elif "text" in row and row["text"]:
                text = str(row["text"]).strip()
            else:
                # dump first string-like
                for v in row.values():
                    if isinstance(v, str) and len(v) > 20:
                        text = v.strip()
                        break
            if len(text) < 20:
                continue
            item = dict(row)
            item["_text"] = text
            if len(kept) < cap:
                kept.append(item)
            else:
                j = rng.randint(0, seen - 1)
                if j < cap:
                    kept[j] = item
            if seen >= cap * 40:
                break
        out = out_dir / "app_reviews_sample.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for item in kept:
                f.write(json.dumps(item, ensure_ascii=False, default=str) + "\n")
        set_status(
            9,
            name="app_reviews",
            status="sampled",
            download_method="HF sealuzh/app_reviews streaming",
            local_path=str(out),
            raw_rows=seen,
            retained_rows=len(kept),
            license_or_source="sealuzh/app_reviews (license unknown on HF card)",
            source_url="https://huggingface.co/datasets/sealuzh/app_reviews",
            sampling_note=f"cap={cap}; seed={SEED}",
        )
    except Exception as e:
        set_status(9, name="app_reviews", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #10 Google Play Developer API — blocked
# ---------------------------------------------------------------------------
def dl_10_play_api() -> None:
    set_status(
        10,
        name="google_play_developer_api",
        status="blocked",
        download_method="N/A — first-party Google Play Developer API",
        local_path=None,
        raw_rows=0,
        retained_rows=0,
        license_or_source="Google Play Developer API terms",
        source_url="https://developers.google.com/android-publisher/api-ref/rest/v3/reviews",
        nikhil_next_step=(
            "Enable Google Play Developer API on the Cloud project linked to the Play Console; "
            "create a service account with 'View app information and download bulk reports' "
            "(or Reviews read); download OAuth/service-account JSON; place path in .env as "
            "GOOGLE_PLAY_SERVICE_ACCOUNT_JSON; list package names to pull; re-run a Play-reviews "
            "fetcher into data/r01/raw/10_play_api/."
        ),
    )


# ---------------------------------------------------------------------------
# #11 515k Hotel Reviews
# ---------------------------------------------------------------------------
def dl_11_hotels() -> None:
    from datasets import load_dataset

    out_dir = RAW / "11_hotel_515k"
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = 20000
    try:
        print(f"[11] 515k hotel reviews sample cap={cap}")
        ds = load_dataset("Ez4Real/515K_Hotel_Reviews", split="train", streaming=True)
        kept = []
        seen = 0
        rng = random.Random(SEED)
        for row in ds:
            seen += 1
            text = (row.get("review") or "").strip()
            if len(text) < 20:
                continue
            if len(kept) < cap:
                kept.append(dict(row))
            else:
                j = rng.randint(0, seen - 1)
                if j < cap:
                    kept[j] = dict(row)
            if seen >= cap * 25:
                break
        out = out_dir / "hotel_sample.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for item in kept:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        set_status(
            11,
            name="hotel_515k_europe",
            status="sampled",
            download_method="HF Ez4Real/515K_Hotel_Reviews (Kaggle Booking.com mirror)",
            local_path=str(out),
            raw_rows=seen,
            retained_rows=len(kept),
            license_or_source="Kaggle 515K Hotel Reviews; claimed CC0; Booking.com provenance",
            source_url="https://www.kaggle.com/datasets/jiashenliu/515k-hotel-reviews-data-in-europe",
            sampling_note=f"cap={cap}; seed={SEED}",
        )
    except Exception as e:
        set_status(11, name="hotel_515k_europe", status="blocked", error=str(e),
                   nikhil_next_step="Provide Kaggle credentials if HF mirror fails.")


# ---------------------------------------------------------------------------
# #12 OpeNER English
# ---------------------------------------------------------------------------
def dl_12_opener() -> None:
    out_dir = RAW / "12_opener_en"
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    try:
        for split in ("train", "dev", "test"):
            url = github_raw(
                "jerbarnes/semeval22_structured_sentiment",
                f"data/opener_en/{split}.json",
                branch="master",
            )
            dest = out_dir / f"{split}.json"
            print(f"[12] OpeNER {split}")
            download_url(url, dest)
            data = json.loads(dest.read_text(encoding="utf-8"))
            total += len(data)
        set_status(
            12,
            name="opener_en",
            status="downloaded",
            download_method="GitHub jerbarnes/semeval22_structured_sentiment data/opener_en",
            local_path=str(out_dir),
            raw_rows=total,
            retained_rows=total,
            license_or_source="OpeNER project / SemEval-2022 Task 10 redistribution",
            source_url="https://github.com/jerbarnes/semeval22_structured_sentiment",
        )
    except Exception as e:
        set_status(12, name="opener_en", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #13 M-ABSA English
# ---------------------------------------------------------------------------
def dl_13_mabsa() -> None:
    out_dir = RAW / "13_mabsa_en"
    out_dir.mkdir(parents=True, exist_ok=True)
    domains = ["coursera", "hotel", "laptop", "restaurant", "phone", "sight", "food"]
    total = 0
    try:
        for dom in domains:
            for split in ("train", "dev", "test"):
                # HF resolve URL
                url = f"https://huggingface.co/datasets/Multilingual-NLP/M-ABSA/resolve/main/{dom}/en/{split}.txt"
                dest = out_dir / f"{dom}_{split}.txt"
                print(f"[13] M-ABSA {dom} {split}")
                try:
                    download_url(url, dest, timeout=120)
                except Exception as e:
                    print(f"  skip: {e}")
                    continue
                n = sum(1 for line in dest.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())
                total += n
        set_status(
            13,
            name="m_absa_en",
            status="downloaded",
            download_method="HF Multilingual-NLP/M-ABSA English domain files",
            local_path=str(out_dir),
            raw_rows=total,
            retained_rows=total,
            license_or_source="Tagged Apache-2.0 on HF; likely built from existing ABSA sets",
            source_url="https://huggingface.co/datasets/Multilingual-NLP/M-ABSA",
            residual_overlap="High SemEval/MAMS overlap risk — dedupe by text_hash",
        )
    except Exception as e:
        set_status(13, name="m_absa_en", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #14 Steam UCSD — Australian user reviews (small) + optional stream sample
# ---------------------------------------------------------------------------
def dl_14_steam() -> None:
    out_dir = RAW / "14_steam_ucsd"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Prefer small australian_user_reviews (nested reviews) ~6.6MB
    url = "https://mcauleylab.ucsd.edu/public_datasets/data/steam/australian_user_reviews.json.gz"
    dest = out_dir / "australian_user_reviews.json.gz"
    cap = 5000
    try:
        print(f"[14] Steam australian_user_reviews")
        download_url(url, dest, timeout=300)
        kept = []
        seen = 0
        rng = random.Random(SEED)
        with gzip.open(dest, "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    try:
                        obj = eval(line, {"__builtins__": {}}, {})
                    except Exception:
                        continue
                for rev in obj.get("reviews") or []:
                    text = (rev.get("review") or "").strip()
                    if len(text) < 20:
                        continue
                    seen += 1
                    item = {
                        "user_id": obj.get("user_id"),
                        "item_id": rev.get("item_id"),
                        "recommend": rev.get("recommend"),
                        "review": text,
                        "posted": rev.get("posted"),
                    }
                    if len(kept) < cap:
                        kept.append(item)
                    else:
                        j = rng.randint(0, seen - 1)
                        if j < cap:
                            kept[j] = item
        out = out_dir / "steam_sample.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for item in kept:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        set_status(
            14,
            name="steam_ucsd",
            status="sampled",
            download_method="UCSD australian_user_reviews.json.gz (games domain sample; not full 7.8M)",
            local_path=str(out),
            raw_rows=seen,
            retained_rows=len(kept),
            license_or_source="UCSD McAuley Steam reviews",
            source_url="https://mcauleylab.ucsd.edu/public_datasets/data/steam/",
            sampling_note=f"cap={cap}; seed={SEED}; full steam_reviews.json.gz (~1.2GB) not downloaded",
        )
    except Exception as e:
        set_status(14, name="steam_ucsd", status="blocked", error=str(e))


# ---------------------------------------------------------------------------
# #15 Brand24 — gated
# ---------------------------------------------------------------------------
def dl_15_brand24() -> None:
    set_status(
        15,
        name="brand24_mms",
        status="blocked",
        download_method="HF Brand24/mms (gated — accept terms + auth)",
        local_path=None,
        raw_rows=0,
        retained_rows=0,
        license_or_source="Brand24 MMS library; per-subset licenses vary",
        source_url="https://huggingface.co/datasets/Brand24/mms",
        nikhil_next_step=(
            "Create/login Hugging Face account; open https://huggingface.co/datasets/Brand24/mms ; "
            "Agree and request access; create a read token; set HF_TOKEN in the environment "
            "(Cursor Cloud Agents Secrets or local .env); re-run scripts/r01/download_all.py "
            "— English review-like subsets only should be filtered after download."
        ),
    )


# ---------------------------------------------------------------------------
# #16 Steam Web API — blocked
# ---------------------------------------------------------------------------
def dl_16_steam_api() -> None:
    set_status(
        16,
        name="steam_web_api_live",
        status="blocked",
        download_method="N/A — live Steam Web API (bulk harvest likely barred)",
        local_path=None,
        raw_rows=0,
        retained_rows=0,
        license_or_source="Steam Web API terms",
        source_url="https://steamcommunity.com/dev",
        nikhil_next_step=(
            "If live freshness is required: register a Steam Web API key at "
            "https://steamcommunity.com/dev/apikey ; store as STEAM_WEB_API_KEY in .env; "
            "confirm acceptable use for the intended pull size; prefer #14 UCSD dump for "
            "offline fine-tune prep instead of bulk live harvesting."
        ),
    )


# ---------------------------------------------------------------------------
# #17 IMDB — low priority sample
# ---------------------------------------------------------------------------
def dl_17_imdb() -> None:
    from datasets import load_dataset

    out_dir = RAW / "17_imdb"
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = 5000
    try:
        print(f"[17] IMDB sample cap={cap} (low priority)")
        ds = load_dataset("stanfordnlp/imdb", split="train", streaming=True)
        kept = []
        seen = 0
        rng = random.Random(SEED)
        for row in ds:
            seen += 1
            text = (row.get("text") or "").strip()
            if len(text) < 20:
                continue
            item = {"text": text, "label": row.get("label")}
            if len(kept) < cap:
                kept.append(item)
            else:
                j = rng.randint(0, seen - 1)
                if j < cap:
                    kept[j] = item
            if seen >= cap * 20:
                break
        out = out_dir / "imdb_sample.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for item in kept:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        set_status(
            17,
            name="imdb_maas",
            status="sampled",
            download_method="HF stanfordnlp/imdb streaming sample",
            local_path=str(out),
            raw_rows=seen,
            retained_rows=len(kept),
            license_or_source="Maas et al. 2011 IMDB Large Movie Review",
            source_url="https://huggingface.co/datasets/stanfordnlp/imdb",
            sampling_note=f"LOW PRIORITY movies; cap={cap}; seed={SEED}",
        )
    except Exception as e:
        set_status(17, name="imdb_maas", status="blocked", error=str(e))


def main() -> None:
    ensure_dirs()
    steps = [
        dl_01_merchant,
        dl_02_amazon_2023,
        dl_03_clothing,
        dl_04_google_local,
        dl_05_semeval,
        dl_06_mams,
        dl_07_aste_acos,
        dl_08_amazon_polarity,
        dl_09_app_reviews,
        dl_10_play_api,
        dl_11_hotels,
        dl_12_opener,
        dl_13_mabsa,
        dl_14_steam,
        dl_15_brand24,
        dl_16_steam_api,
        dl_17_imdb,
    ]
    for fn in steps:
        name = fn.__name__
        print(f"\n=== {name} ===")
        try:
            fn()
        except Exception as e:
            print(f"UNCAUGHT {name}: {e}")
            STATUS.setdefault("errors", []).append({"step": name, "error": str(e)})
        save_status()
    print("\nDone. Status -> data/r01/manifests/download_status.json")


if __name__ == "__main__":
    main()
