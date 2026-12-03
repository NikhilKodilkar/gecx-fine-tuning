#!/usr/bin/env python3
"""Single-call probe for gemini-3.1-pro-preview zero_shot_d8fix test_novel (no retries)."""
from __future__ import annotations

import functools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "eval"))
import phase1_gemini_eval as p  # noqa: E402

MODEL = "gemini-3.1-pro-preview"
SETTING = "zero_shot_d8fix"
SPLIT = "test_novel"

key = p.api_key()
print("key masked: ****" + key[-4:])
system = (ROOT / "data" / "sft" / "system_prompt_d8fix.txt").read_text(encoding="utf-8")
schema = json.loads((ROOT / "data" / "sft" / "label_schema.json").read_text(encoding="utf-8"))
rows = p.load_jsonl(ROOT / "data" / "sft" / f"{SPLIT}.jsonl")

target = None
for ex in rows:
    cp = p.cache_path(MODEL, SETTING, SPLIT, ex["id"])
    if cp.exists():
        c = json.loads(cp.read_text(encoding="utf-8"))
        if not p.is_retryable_error(c.get("error")):
            continue
    target = ex
    break
print("probe id:", target["id"])

# single attempt, no retries
p.gemini_generate = functools.partial(p.gemini_generate, max_retries=1)
res = p.eval_one_example(
    key, MODEL, SETTING, SPLIT, target, system, schema, None, False, 128, 2048
)
print("probe result:", json.dumps({k: (str(v)[:300] if k == "error" else v) for k, v in res.items() if k != "prediction"}))
print("prediction present:", res.get("prediction") is not None)
