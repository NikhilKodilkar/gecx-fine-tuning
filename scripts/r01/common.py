"""Shared helpers for R01 download / normalize / dedupe."""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional
from urllib.request import Request, urlopen

SEED = 4242
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = REPO_ROOT / "data" / "r01"
RAW = DATA_ROOT / "raw"
INTERMEDIATE = DATA_ROOT / "intermediate"
SAMPLES = DATA_ROOT / "samples"
MANIFESTS = DATA_ROOT / "manifests"

USER_AGENT = "gecx-r01-download/1.0 (research fine-tune prep; contact via repo issues)"


def ensure_dirs() -> None:
    for p in (RAW, INTERMEDIATE, SAMPLES, MANIFESTS):
        p.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif ch in (" ", "-", "_", "/"):
            out.append("_")
    s = "".join(out)
    while "__" in s:
        s = s.replace("__", "_")
    return s.strip("_")


def text_hash(text: str) -> str:
    norm = " ".join((text or "").lower().split())
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]


def rating_to_sentiment(rating: Optional[float], scale_max: float = 5.0) -> Optional[str]:
    if rating is None:
        return None
    try:
        r = float(rating)
    except (TypeError, ValueError):
        return None
    mid = scale_max / 2.0
    if r > mid + 0.5:
        return "positive"
    if r < mid - 0.5:
        return "negative"
    return "neutral"


def rating_to_score(rating: Optional[float], scale_max: float = 5.0) -> Optional[float]:
    if rating is None:
        return None
    try:
        r = float(rating)
    except (TypeError, ValueError):
        return None
    # Map [1, scale_max] -> [-1, 1] when scale starts at 1; else linear on [0, scale_max]
    if scale_max <= 0:
        return None
    if r >= 1.0 and scale_max >= 2.0:
        return max(-1.0, min(1.0, (r - 1.0) / (scale_max - 1.0) * 2.0 - 1.0))
    return max(-1.0, min(1.0, (r / scale_max) * 2.0 - 1.0))


def map_absa_category(term_or_cat: str) -> str:
    """Best-effort map toward ReviewAnalysisV1 aspect categories."""
    t = (term_or_cat or "").lower()
    pairs = [
        (("size", "fit", "sizing", "small", "large", "tight", "loose"), "sizing_fit"),
        (("quality", "build", "material", "fabric", "durability", "sturdy"), "build_quality"),
        (("battery", "performance", "speed", "function", "works", "feature", "screen"), "functionality_performance"),
        (("packag", "box", "wrap"), "packaging"),
        (("ship", "deliver", "arriv", "fulfill", "transit"), "shipping_fulfillment"),
        (("price", "value", "expensive", "cheap", "cost"), "value_price"),
        (("service", "staff", "support", "customer", "help", "manager"), "customer_support"),
    ]
    for keys, cat in pairs:
        for k in keys:
            if k in t:
                return cat
    return "other"


def normalize_polarity(p: Optional[str]) -> Optional[str]:
    if p is None:
        return None
    x = str(p).strip().lower()
    if x in ("pos", "positive", "p"):
        return "positive"
    if x in ("neg", "negative", "n"):
        return "negative"
    if x in ("neu", "neutral", "conflict", "mixed", "confl"):
        # SemEval conflict -> mixed for overall; aspect-level keep neutral-ish
        if x in ("conflict", "mixed", "confl"):
            return "mixed"
        return "neutral"
    return None


def write_jsonl(path: Path, rows: Iterable[Dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    return n


def read_jsonl(path: Path) -> Iterator[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def write_sample(slug: str, rows: List[Dict[str, Any]], n: int = 20) -> None:
    SAMPLES.mkdir(parents=True, exist_ok=True)
    write_jsonl(SAMPLES / f"{slug}.sample.jsonl", rows[:n])


def download_url(url: str, dest: Path, timeout: int = 120) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    dest.write_bytes(data)
    return dest


def download_text(url: str, timeout: int = 60) -> str:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def github_raw(owner_repo: str, path: str, branch: str = "master") -> str:
    # Encode path segments but keep slashes
    parts = path.split("/")
    enc = "/".join(parts)
    return f"https://raw.githubusercontent.com/{owner_repo}/{branch}/{enc}"


def reservoir_sample(iterable: Iterable[Any], k: int, seed: int = SEED) -> List[Any]:
    rng = random.Random(seed)
    sample: List[Any] = []
    for i, item in enumerate(iterable):
        if i < k:
            sample.append(item)
        else:
            j = rng.randint(0, i)
            if j < k:
                sample[j] = item
    return sample


def parse_semeval_xml(xml_bytes: bytes, dataset_tag: str) -> List[Dict[str, Any]]:
    """Parse SemEval ABSA XML (2014-style sentences or 2015/16 reviews)."""
    root = ET.fromstring(xml_bytes)
    rows: List[Dict[str, Any]] = []

    # 2014: <sentences><sentence id=...>
    for sent in root.findall(".//sentence"):
        sid = sent.attrib.get("id") or sent.attrib.get("sentenceId") or ""
        text_el = sent.find("text")
        text = (text_el.text or "").strip() if text_el is not None else ""
        if not text:
            continue
        aspects = []
        at = sent.find("aspectTerms")
        if at is not None:
            for term in at.findall("aspectTerm"):
                pol = normalize_polarity(term.attrib.get("polarity"))
                aspects.append(
                    {
                        "term": term.attrib.get("term"),
                        "sentiment": pol if pol != "mixed" else "neutral",
                        "category": map_absa_category(term.attrib.get("term") or ""),
                    }
                )
        ac = sent.find("aspectCategories")
        if ac is not None:
            for cat in ac.findall("aspectCategory"):
                pol = normalize_polarity(cat.attrib.get("polarity"))
                cname = cat.attrib.get("category") or ""
                aspects.append(
                    {
                        "term": cname,
                        "sentiment": pol if pol != "mixed" else "neutral",
                        "category": map_absa_category(cname),
                    }
                )
        overall = None
        if aspects:
            pols = {a["sentiment"] for a in aspects if a.get("sentiment")}
            if len(pols) == 1:
                overall = next(iter(pols))
            elif pols:
                overall = "mixed"
        rows.append(
            {
                "source_id": sid or text_hash(text),
                "text": text,
                "aspects": aspects,
                "overall_sentiment": overall,
                "dataset_tag": dataset_tag,
            }
        )

    # 2015/16: <Review rid=...><sentences><sentence>
    if not rows:
        for rev in root.findall(".//Review"):
            rid = rev.attrib.get("rid") or ""
            for sent in rev.findall(".//sentence"):
                sid = sent.attrib.get("id") or ""
                text_el = sent.find("text")
                text = (text_el.text or "").strip() if text_el is not None else ""
                if not text:
                    continue
                aspects = []
                opinions = sent.find("Opinions")
                if opinions is not None:
                    for op in opinions.findall("Opinion"):
                        target = op.attrib.get("target") or op.attrib.get("category") or ""
                        pol = normalize_polarity(op.attrib.get("polarity"))
                        aspects.append(
                            {
                                "term": target if target != "NULL" else op.attrib.get("category"),
                                "sentiment": pol if pol != "mixed" else "neutral",
                                "category": map_absa_category(op.attrib.get("category") or target),
                            }
                        )
                overall = None
                if aspects:
                    pols = {a["sentiment"] for a in aspects if a.get("sentiment")}
                    if len(pols) == 1:
                        overall = next(iter(pols))
                    elif pols:
                        overall = "mixed"
                rows.append(
                    {
                        "source_id": sid or f"{rid}:{text_hash(text)}",
                        "text": text,
                        "aspects": aspects,
                        "overall_sentiment": overall,
                        "dataset_tag": dataset_tag,
                    }
                )
    return rows


def parse_mams_xml(xml_text: str, split: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_text)
    rows = []
    for i, sent in enumerate(root.findall("sentence")):
        text_el = sent.find("text")
        text = (text_el.text or "").strip() if text_el is not None else ""
        if not text:
            continue
        aspects = []
        at = sent.find("aspectTerms")
        if at is not None:
            for term in at.findall("aspectTerm"):
                pol = normalize_polarity(term.attrib.get("polarity"))
                aspects.append(
                    {
                        "term": term.attrib.get("term"),
                        "sentiment": pol if pol != "mixed" else "neutral",
                        "category": map_absa_category(term.attrib.get("term") or ""),
                    }
                )
        overall = None
        if aspects:
            pols = {a["sentiment"] for a in aspects if a.get("sentiment")}
            if len(pols) == 1:
                overall = next(iter(pols))
            elif pols:
                overall = "mixed"
        rows.append(
            {
                "source_id": f"mams-{split}-{i}",
                "text": text,
                "aspects": aspects,
                "overall_sentiment": overall,
                "split": split,
            }
        )
    return rows


def parse_aste_line(line: str) -> Optional[Dict[str, Any]]:
    line = line.strip()
    if not line or "####" not in line:
        return None
    text, rest = line.split("####", 1)
    text = text.strip()
    aspects = []
    # Format: [([1], [4], 'POS'), ...]
    try:
        triplets = eval(rest, {"__builtins__": {}}, {})
    except Exception:
        triplets = []
    tokens = text.split()
    for trip in triplets:
        try:
            asp_idx, op_idx, pol = trip
            term = " ".join(tokens[i] for i in asp_idx) if asp_idx else None
            opinion = " ".join(tokens[i] for i in op_idx) if op_idx else None
            sentiment = normalize_polarity(pol)
            aspects.append(
                {
                    "term": term,
                    "opinion": opinion,
                    "sentiment": sentiment if sentiment != "mixed" else "neutral",
                    "category": map_absa_category(term or ""),
                }
            )
        except Exception:
            continue
    overall = None
    if aspects:
        pols = {a["sentiment"] for a in aspects if a.get("sentiment")}
        if len(pols) == 1:
            overall = next(iter(pols))
        elif pols:
            overall = "mixed"
    return {
        "text": text,
        "aspects": aspects,
        "overall_sentiment": overall,
        "source_id": text_hash(text),
    }


# Aspect category heuristic mapping used by normalize
ASPECT_CAT_ENUM = [
    "sizing_fit",
    "build_quality",
    "functionality_performance",
    "packaging",
    "shipping_fulfillment",
    "value_price",
    "customer_support",
    "other",
]


def make_row(
    *,
    dataset_id: int,
    dataset: str,
    split: str,
    domain: str,
    text: str,
    rating: Optional[float] = None,
    labels: Optional[Dict[str, Any]] = None,
    source_ids: Optional[Dict[str, Any]] = None,
    extra_id: Optional[str] = None,
) -> Dict[str, Any]:
    text = (text or "").strip()
    sid = extra_id or text_hash(text)
    return {
        "id": f"{dataset}:{sid}",
        "dataset_id": dataset_id,
        "dataset": dataset,
        "split": split,
        "domain": domain,
        "text": text,
        "rating": rating,
        "labels": labels,
        "source_ids": source_ids or {"text_hash": text_hash(text)},
        "lang": "en",
    }
