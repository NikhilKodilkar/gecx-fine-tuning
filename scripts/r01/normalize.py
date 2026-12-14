#!/usr/bin/env python3
"""Normalize R01 raw downloads into ReviewFTRow JSONL intermediate files."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    INTERMEDIATE,
    RAW,
    ensure_dirs,
    make_row,
    map_absa_category,
    normalize_polarity,
    parse_aste_line,
    rating_to_score,
    rating_to_sentiment,
    read_jsonl,
    text_hash,
    write_jsonl,
    write_sample,
)


def labels_from_aspects(aspects: List[Dict[str, Any]], overall: Optional[str]) -> Dict[str, Any]:
    return {
        "overall_sentiment": overall,
        "sentiment_score": None,
        "aspects": aspects,
        "label_status": "absa_partial",
    }


def labels_polarity(sent: Optional[str], score: Optional[float] = None) -> Dict[str, Any]:
    return {
        "overall_sentiment": sent,
        "sentiment_score": score,
        "aspects": None,
        "label_status": "polarity_only" if sent else "unlabeled",
    }


def norm_02() -> int:
    rows = []
    d = RAW / "02_amazon_2023"
    if not d.exists():
        return 0
    for path in sorted(d.glob("*.jsonl")):
        for i, rec in enumerate(read_jsonl(path)):
            text = (rec.get("text") or "").strip()
            if not text:
                continue
            rating = rec.get("rating")
            sid = f"{rec.get('parent_asin')}:{rec.get('user_id')}:{rec.get('timestamp')}"
            rows.append(
                make_row(
                    dataset_id=2,
                    dataset="amazon_2023",
                    split="sample",
                    domain="product",
                    text=text,
                    rating=float(rating) if rating is not None else None,
                    labels=labels_polarity(
                        rating_to_sentiment(rating),
                        rating_to_score(rating),
                    ),
                    source_ids={
                        "parent_asin": rec.get("parent_asin"),
                        "asin": rec.get("asin"),
                        "user_id": rec.get("user_id"),
                        "timestamp": rec.get("timestamp"),
                        "category": rec.get("category"),
                        "text_hash": text_hash(text),
                    },
                    extra_id=sid,
                )
            )
    write_jsonl(INTERMEDIATE / "02_amazon_2023.jsonl", rows)
    write_sample("02_amazon_2023", rows)
    return len(rows)


def norm_03() -> int:
    path = RAW / "03_womens_clothing" / "reviews.jsonl"
    if not path.exists():
        return 0
    rows = []
    for rec in read_jsonl(path):
        text = (rec.get("review_text") or "").strip()
        if not text:
            continue
        rating = rec.get("rating")
        rows.append(
            make_row(
                dataset_id=3,
                dataset="womens_clothing",
                split=rec.get("split") or "train",
                domain="product",
                text=text,
                rating=float(rating) if rating is not None else None,
                labels=labels_polarity(rating_to_sentiment(rating), rating_to_score(rating)),
                source_ids={
                    "row_index": rec.get("row_index"),
                    "split": rec.get("split"),
                    "class_name": rec.get("class_name"),
                    "text_hash": text_hash(text),
                },
                extra_id=f"{rec.get('split')}:{rec.get('row_index')}",
            )
        )
    write_jsonl(INTERMEDIATE / "03_womens_clothing.jsonl", rows)
    write_sample("03_womens_clothing", rows)
    return len(rows)


def norm_04() -> int:
    path = RAW / "04_google_local" / "alaska_sample.jsonl"
    if not path.exists():
        return 0
    rows = []
    for i, rec in enumerate(read_jsonl(path)):
        text = (rec.get("text") or rec.get("reviewText") or "").strip()
        if not text:
            continue
        rating = rec.get("rating") or rec.get("stars")
        rows.append(
            make_row(
                dataset_id=4,
                dataset="google_local",
                split="sample",
                domain="local",
                text=text,
                rating=float(rating) if rating is not None else None,
                labels=labels_polarity(
                    rating_to_sentiment(rating),
                    rating_to_score(rating),
                ),
                source_ids={
                    "gmap_id": rec.get("gmap_id") or rec.get("gPlusPlaceId"),
                    "user_id": rec.get("user_id") or rec.get("gPlusUserId"),
                    "time": rec.get("time") or rec.get("unixReviewTime"),
                    "text_hash": text_hash(text),
                },
                extra_id=str(i),
            )
        )
    write_jsonl(INTERMEDIATE / "04_google_local.jsonl", rows)
    write_sample("04_google_local", rows)
    return len(rows)


def norm_05() -> int:
    d = RAW / "05_semeval"
    if not d.exists():
        return 0
    rows = []
    for path in sorted(d.glob("*.parsed.jsonl")):
        split = "test" if "test" in path.name else "train"
        for rec in read_jsonl(path):
            text = rec.get("text") or ""
            aspects = rec.get("aspects") or []
            rows.append(
                make_row(
                    dataset_id=5,
                    dataset="semeval_absa",
                    split=split,
                    domain=rec.get("domain") or "mixed",
                    text=text,
                    labels=labels_from_aspects(aspects, rec.get("overall_sentiment")),
                    source_ids={
                        "semeval_id": rec.get("source_id"),
                        "dataset_tag": rec.get("dataset_tag"),
                        "text_hash": text_hash(text),
                    },
                    extra_id=f"{rec.get('dataset_tag')}:{rec.get('source_id')}",
                )
            )
    write_jsonl(INTERMEDIATE / "05_semeval.jsonl", rows)
    write_sample("05_semeval", rows)
    return len(rows)


def norm_06() -> int:
    d = RAW / "06_mams"
    if not d.exists():
        return 0
    rows = []
    for path in sorted(d.glob("*.jsonl")):
        for rec in read_jsonl(path):
            text = rec.get("text") or ""
            rows.append(
                make_row(
                    dataset_id=6,
                    dataset="mams",
                    split=rec.get("split") or "train",
                    domain="restaurant",
                    text=text,
                    labels=labels_from_aspects(rec.get("aspects") or [], rec.get("overall_sentiment")),
                    source_ids={
                        "mams_id": rec.get("source_id"),
                        "kind": rec.get("kind"),
                        "text_hash": text_hash(text),
                    },
                    extra_id=rec.get("source_id"),
                )
            )
    write_jsonl(INTERMEDIATE / "06_mams.jsonl", rows)
    write_sample("06_mams", rows)
    return len(rows)


def norm_07() -> int:
    d = RAW / "07_aste_acos_asqp"
    if not d.exists():
        return 0
    rows = []
    # ASTE parsed jsonl
    for path in sorted(d.glob("aste_*.jsonl")):
        for rec in read_jsonl(path):
            text = rec.get("text") or ""
            rows.append(
                make_row(
                    dataset_id=7,
                    dataset="aste_v2",
                    split=rec.get("split") or "train",
                    domain="laptop" if "lap" in (rec.get("domain") or "") else "restaurant",
                    text=text,
                    labels=labels_from_aspects(rec.get("aspects") or [], rec.get("overall_sentiment")),
                    source_ids={
                        "aste_domain": rec.get("domain"),
                        "text_hash": text_hash(text),
                    },
                    extra_id=rec.get("source_id"),
                )
            )
    # ACOS tsv (NUSTM): text \t aspect_span category polarity opinion_span
    # e.g. "acer wants $ 170 ... .\t0,1 SUPPORT#PRICE 1 -1,-1"
    for path in sorted(d.glob("data_*ACOS*.tsv")):
        split = "train"
        if "dev" in path.name:
            split = "dev"
        elif "test" in path.name:
            split = "test"
        domain = "laptop" if "laptop" in path.name.lower() else "restaurant"
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines()):
            line = line.strip()
            if not line:
                continue
            parts = line.split("\t")
            text = parts[0].strip()
            tokens = text.split()
            aspects = []
            overall = None
            if len(parts) >= 2:
                meta = parts[1].split()
                # aspect_idx category polarity opinion_idx
                if len(meta) >= 3:
                    asp_span = meta[0]
                    cat = meta[1]
                    pol_raw = meta[2]
                    pol_map = {"0": "negative", "1": "neutral", "2": "positive", "-1": None}
                    pol = pol_map.get(pol_raw, normalize_polarity(pol_raw))
                    term = None
                    if asp_span not in ("-1,-1", "NULL"):
                        try:
                            a, b = asp_span.split(",")
                            a_i, b_i = int(a), int(b)
                            term = " ".join(tokens[a_i : b_i + 1])
                        except Exception:
                            term = None
                    aspects.append(
                        {
                            "term": term,
                            "category": map_absa_category(cat),
                            "source_category": cat,
                            "sentiment": pol if pol != "mixed" else "neutral",
                        }
                    )
                    overall = pol if pol and pol != "mixed" else None
            rows.append(
                make_row(
                    dataset_id=7,
                    dataset="acos",
                    split=split,
                    domain=domain,
                    text=text,
                    labels=labels_from_aspects(aspects, overall) if aspects else labels_polarity(None),
                    source_ids={"file": path.name, "line": i, "text_hash": text_hash(text)},
                    extra_id=f"{path.stem}:{i}",
                )
            )
    # ASQP / ABSA-QUAD: text####[['aspect', 'category', 'opinion', 'sentiment'], ...]
    for path in sorted(d.glob("asqp_*")):
        if not path.is_file() or path.suffix == ".jsonl":
            continue
        split = "train"
        if "dev" in path.name:
            split = "dev"
        elif "test" in path.name:
            split = "test"
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines()):
            line = line.strip()
            if not line or "####" not in line:
                continue
            text, rest = line.split("####", 1)
            aspects = []
            overall = None
            try:
                quads = eval(rest, {"__builtins__": {}}, {})
                pols = set()
                for q in quads:
                    # ABSA-QUAD: [aspect, category, sentiment, opinion]
                    term = q[0] if len(q) > 0 else None
                    cat = q[1] if len(q) > 1 else None
                    pol = normalize_polarity(q[2]) if len(q) > 2 else None
                    opinion = q[3] if len(q) > 3 else None
                    if pol == "mixed":
                        pol = "neutral"
                    if pol:
                        pols.add(pol)
                    aspects.append(
                        {
                            "term": term,
                            "opinion": opinion,
                            "sentiment": pol,
                            "category": map_absa_category(cat or term or ""),
                            "source_category": cat,
                        }
                    )
                if len(pols) == 1:
                    overall = next(iter(pols))
                elif pols:
                    overall = "mixed"
            except Exception:
                aspects = [{"raw_quad": rest}]
            rows.append(
                make_row(
                    dataset_id=7,
                    dataset="asqp",
                    split=split,
                    domain="restaurant",
                    text=text.strip(),
                    labels=labels_from_aspects(aspects, overall),
                    source_ids={"file": path.name, "line": i, "text_hash": text_hash(text)},
                    extra_id=f"{path.name}:{i}",
                )
            )
    write_jsonl(INTERMEDIATE / "07_aste_acos_asqp.jsonl", rows)
    write_sample("07_aste_acos_asqp", rows)
    return len(rows)


def norm_08() -> int:
    path = RAW / "08_amazon_2018_polarity" / "amazon_polarity_sample.jsonl"
    if not path.exists():
        return 0
    rows = []
    for i, rec in enumerate(read_jsonl(path)):
        text = (rec.get("content") or "").strip()
        if not text:
            continue
        label = rec.get("label")
        # amazon_polarity: 0 neg, 1 pos
        sent = None
        if label == 0 or label == "0":
            sent = "negative"
        elif label == 1 or label == "1":
            sent = "positive"
        rows.append(
            make_row(
                dataset_id=8,
                dataset="amazon_polarity",
                split="sample",
                domain="product",
                text=text,
                labels=labels_polarity(sent, 1.0 if sent == "positive" else -1.0 if sent == "negative" else None),
                source_ids={"row": i, "title": rec.get("title"), "text_hash": text_hash(text)},
                extra_id=str(i),
            )
        )
    write_jsonl(INTERMEDIATE / "08_amazon_polarity.jsonl", rows)
    write_sample("08_amazon_polarity", rows)
    return len(rows)


def norm_09() -> int:
    path = RAW / "09_app_reviews" / "app_reviews_sample.jsonl"
    if not path.exists():
        return 0
    rows = []
    for i, rec in enumerate(read_jsonl(path)):
        text = (rec.get("_text") or rec.get("review") or rec.get("text") or "").strip()
        if not text:
            continue
        rating = rec.get("star") or rec.get("rating") or rec.get("score")
        try:
            rating_f = float(rating) if rating is not None else None
        except (TypeError, ValueError):
            rating_f = None
        rows.append(
            make_row(
                dataset_id=9,
                dataset="app_reviews",
                split="sample",
                domain="app",
                text=text,
                rating=rating_f,
                labels=labels_polarity(
                    rating_to_sentiment(rating_f) if rating_f is not None else None,
                    rating_to_score(rating_f) if rating_f is not None else None,
                ),
                source_ids={"row": i, "text_hash": text_hash(text)},
                extra_id=str(i),
            )
        )
    write_jsonl(INTERMEDIATE / "09_app_reviews.jsonl", rows)
    write_sample("09_app_reviews", rows)
    return len(rows)


def norm_11() -> int:
    path = RAW / "11_hotel_515k" / "hotel_sample.jsonl"
    if not path.exists():
        return 0
    rows = []
    for i, rec in enumerate(read_jsonl(path)):
        text = (rec.get("review") or "").strip()
        if not text:
            continue
        rows.append(
            make_row(
                dataset_id=11,
                dataset="hotel_515k",
                split="sample",
                domain="hotel",
                text=text,
                labels=labels_polarity(None),  # mirror lacks star / pos-neg split
                source_ids={
                    "hotel_name": rec.get("hotel_name"),
                    "review_date": rec.get("review_date"),
                    "text_hash": text_hash(text),
                },
                extra_id=str(i),
            )
        )
    write_jsonl(INTERMEDIATE / "11_hotel_515k.jsonl", rows)
    write_sample("11_hotel_515k", rows)
    return len(rows)


def norm_12() -> int:
    d = RAW / "12_opener_en"
    if not d.exists():
        return 0
    rows = []
    for split in ("train", "dev", "test"):
        path = d / f"{split}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for rec in data:
            text = (rec.get("text") or "").strip()
            if not text:
                continue
            aspects = []
            pols = set()
            for op in rec.get("opinions") or []:
                pol = normalize_polarity(op.get("Polarity"))
                if pol == "mixed":
                    pol = "neutral"
                if pol:
                    pols.add(pol)
                targets = (op.get("Target") or [[]])[0]
                term = targets[0] if targets else None
                exprs = (op.get("Polar_expression") or [[]])[0]
                opinion = exprs[0] if exprs else None
                aspects.append(
                    {
                        "term": term,
                        "opinion": opinion,
                        "sentiment": pol,
                        "category": map_absa_category(term or ""),
                        "intensity": op.get("Intensity"),
                    }
                )
            overall = None
            if len(pols) == 1:
                overall = next(iter(pols))
            elif pols:
                overall = "mixed"
            rows.append(
                make_row(
                    dataset_id=12,
                    dataset="opener_en",
                    split=split,
                    domain="hotel",
                    text=text,
                    labels=labels_from_aspects(aspects, overall),
                    source_ids={"sent_id": rec.get("sent_id"), "text_hash": text_hash(text)},
                    extra_id=rec.get("sent_id") or text_hash(text),
                )
            )
    write_jsonl(INTERMEDIATE / "12_opener_en.jsonl", rows)
    write_sample("12_opener_en", rows)
    return len(rows)


def norm_13() -> int:
    d = RAW / "13_mabsa_en"
    if not d.exists():
        return 0
    rows = []
    for path in sorted(d.glob("*.txt")):
        name = path.stem  # domain_split
        parts = name.rsplit("_", 1)
        domain = parts[0] if parts else "mixed"
        split = parts[1] if len(parts) > 1 else "train"
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines()):
            line = line.strip()
            if not line or "####" not in line:
                continue
            text, rest = line.split("####", 1)
            aspects = []
            overall = None
            try:
                trips = eval(rest, {"__builtins__": {}}, {})
                pols = set()
                for trip in trips:
                    term, cat, pol = trip[0], trip[1], trip[2]
                    p = normalize_polarity(pol)
                    if p == "mixed":
                        p = "neutral"
                    if p:
                        pols.add(p)
                    aspects.append(
                        {
                            "term": term,
                            "sentiment": p,
                            "category": map_absa_category(cat or term or ""),
                            "source_category": cat,
                        }
                    )
                if len(pols) == 1:
                    overall = next(iter(pols))
                elif pols:
                    overall = "mixed"
            except Exception:
                aspects = [{"raw": rest}]
            rows.append(
                make_row(
                    dataset_id=13,
                    dataset="m_absa_en",
                    split=split,
                    domain=domain,
                    text=text.strip(),
                    labels=labels_from_aspects(aspects, overall),
                    source_ids={"file": path.name, "line": i, "text_hash": text_hash(text)},
                    extra_id=f"{path.name}:{i}",
                )
            )
    write_jsonl(INTERMEDIATE / "13_m_absa_en.jsonl", rows)
    write_sample("13_m_absa_en", rows)
    return len(rows)


def norm_14() -> int:
    path = RAW / "14_steam_ucsd" / "steam_sample.jsonl"
    if not path.exists():
        return 0
    rows = []
    for i, rec in enumerate(read_jsonl(path)):
        text = (rec.get("review") or "").strip()
        if not text:
            continue
        recommend = rec.get("recommend")
        sent = None
        if recommend is True:
            sent = "positive"
        elif recommend is False:
            sent = "negative"
        rows.append(
            make_row(
                dataset_id=14,
                dataset="steam_ucsd",
                split="sample",
                domain="games",
                text=text,
                labels=labels_polarity(sent, 1.0 if sent == "positive" else -1.0 if sent == "negative" else None),
                source_ids={
                    "user_id": rec.get("user_id"),
                    "item_id": rec.get("item_id"),
                    "text_hash": text_hash(text),
                },
                extra_id=f"{rec.get('user_id')}:{rec.get('item_id')}:{i}",
            )
        )
    write_jsonl(INTERMEDIATE / "14_steam_ucsd.jsonl", rows)
    write_sample("14_steam_ucsd", rows)
    return len(rows)


def norm_17() -> int:
    path = RAW / "17_imdb" / "imdb_sample.jsonl"
    if not path.exists():
        return 0
    rows = []
    for i, rec in enumerate(read_jsonl(path)):
        text = (rec.get("text") or "").strip()
        if not text:
            continue
        label = rec.get("label")
        sent = "negative" if label == 0 else "positive" if label == 1 else None
        rows.append(
            make_row(
                dataset_id=17,
                dataset="imdb",
                split="sample",
                domain="movies",
                text=text,
                labels=labels_polarity(sent, -1.0 if sent == "negative" else 1.0 if sent == "positive" else None),
                source_ids={"row": i, "text_hash": text_hash(text)},
                extra_id=str(i),
            )
        )
    write_jsonl(INTERMEDIATE / "17_imdb.jsonl", rows)
    write_sample("17_imdb", rows)
    return len(rows)


def main() -> None:
    ensure_dirs()
    counts = {
        "02": norm_02(),
        "03": norm_03(),
        "04": norm_04(),
        "05": norm_05(),
        "06": norm_06(),
        "07": norm_07(),
        "08": norm_08(),
        "09": norm_09(),
        "11": norm_11(),
        "12": norm_12(),
        "13": norm_13(),
        "14": norm_14(),
        "17": norm_17(),
    }
    summary = {k: v for k, v in counts.items() if v}
    out = INTERMEDIATE / "normalize_counts.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Total intermediate rows: {sum(summary.values())}")


if __name__ == "__main__":
    main()
