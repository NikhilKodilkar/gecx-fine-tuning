#!/usr/bin/env python3
"""Peek gecx_stable_1782.jsonl schema vs v4.2 train IDs."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
stable = root / "reports" / "gecx_stable_1782.jsonl"
train = root / "data" / "sft" / "train.jsonl"

def load_ids(path):
    ids = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            ids.append(json.loads(line).get("id"))
    return ids

train_ids = set(load_ids(train))
print("v4 train count", len(train_ids))

with stable.open(encoding="utf-8") as f:
    first = json.loads(f.readline())
print("stable keys", sorted(first.keys()))
for k in ("id", "next_step", "sentiment", "summary", "labels", "scenario", "transcript"):
    if k in first:
        v = first[k]
        if isinstance(v, dict):
            print(k, "dict", sorted(v.keys())[:30])
        elif isinstance(v, str):
            print(k, "str", v[:120])
        else:
            print(k, type(v).__name__)

stable_ids = []
with stable.open(encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        stable_ids.append(json.loads(line).get("id"))
print("stable count", len(stable_ids))
inter = train_ids.intersection(stable_ids)
print("intersection with train", len(inter))
print("train missing from stable", len(train_ids - set(stable_ids)))
