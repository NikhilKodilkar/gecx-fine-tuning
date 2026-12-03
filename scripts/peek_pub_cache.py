#!/usr/bin/env python3
"""Peek Phase 1 cache schema for latency/token fields."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "reports" / "pub" / "cache"
files = list(root.rglob("*.json"))
print("cache files", len(files))
if not files:
    raise SystemExit(1)
sample = files[0]
d = json.loads(sample.read_text(encoding="utf-8"))
print("sample", sample)
print("keys", sorted(d.keys()))
for k in sorted(d.keys()):
    v = d[k]
    if isinstance(v, (int, float, str, bool)) or v is None:
        print(f"  {k}: {v}")
    elif isinstance(v, dict):
        print(f"  {k}: dict keys={sorted(v.keys())[:20]}")
    else:
        print(f"  {k}: {type(v).__name__} len={len(v) if hasattr(v, '__len__') else '?'}")
