#!/usr/bin/env python3
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "reports" / "pub" / "cache" / "gemini-3.5-flash-lite" / "test_iid"
files = sorted(root.glob("*.json"))
print("n", len(files))
d = json.loads(files[0].read_text(encoding="utf-8"))
print("file", files[0].name)
print("keys", sorted(d.keys()))
for k, v in d.items():
    if isinstance(v, dict):
        print(k, "->", sorted(v.keys()))
        for kk, vv in v.items():
            if isinstance(vv, (int, float, str, bool)) or vv is None:
                print(" ", kk, vv)
            elif isinstance(vv, dict):
                print(" ", kk, "dict", sorted(vv.keys())[:15])
            else:
                print(" ", kk, type(vv).__name__)
    elif isinstance(v, (int, float, str, bool)) or v is None:
        print(k, v)
    else:
        print(k, type(v).__name__)
