#!/usr/bin/env python3
"""Freeze Qwen3.5 chat template (thinking OFF) and write rendered training samples.

Writes:
  train/chat_template.jinja
  train/rendered_samples.txt
  train/seq_length_report.json

Usage:
  python train/freeze_template.py
  python train/freeze_template.py --n 3 --measure-all
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(path: Path, limit: int | None = None) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
            if limit is not None and len(rows) >= limit:
                break
    return rows


def render_example(tokenizer, messages: list[dict], enable_thinking: bool) -> str:
    kwargs = {
        "tokenize": False,
        "add_generation_prompt": False,
    }
    # Prefer enable_thinking kwarg; fall back if older tokenizer ignores it
    try:
        return tokenizer.apply_chat_template(
            messages,
            enable_thinking=enable_thinking,
            **kwargs,
        )
    except TypeError:
        return tokenizer.apply_chat_template(messages, **kwargs)


def contains_nonempty_think(text: str) -> bool:
    """True if <think>...content...</think> has non-whitespace content (no regex)."""
    start_tag = "<think>"
    end_tag = "</think>"
    pos = 0
    while True:
        i = text.find(start_tag, pos)
        if i < 0:
            return False
        j = text.find(end_tag, i + len(start_tag))
        if j < 0:
            return True  # unclosed — treat as bad
        inner = text[i + len(start_tag) : j]
        if inner.strip():
            return True
        pos = j + len(end_tag)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(ROOT / "train" / "default_run_config.json"))
    parser.add_argument("--n", type=int, default=3, help="How many rendered samples to save")
    parser.add_argument("--measure-all", action="store_true", help="Tokenize full train set for length report")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    model_name = cfg["model_name"]
    max_seq = int(cfg["max_seq_length"])
    train_path = ROOT / cfg["data"]["train"]
    out_template = ROOT / cfg["paths"]["chat_template"]
    out_samples = ROOT / cfg["paths"]["rendered_samples"]

    from transformers import AutoTokenizer

    print(f"Loading tokenizer: {model_name}")
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

    # Freeze chat template source if present
    template = getattr(tokenizer, "chat_template", None)
    if not template:
        print("[FAIL] tokenizer has no chat_template", file=sys.stderr)
        return 1
    out_template.parent.mkdir(parents=True, exist_ok=True)
    out_template.write_text(template, encoding="utf-8")
    print(f"Wrote {out_template}")

    rows = load_jsonl(train_path, limit=None if args.measure_all else max(args.n, 8))
    if len(rows) < args.n:
        print(f"[FAIL] need ≥{args.n} train rows", file=sys.stderr)
        return 1

    blocks = []
    over_ids = []
    lengths = []
    for i, row in enumerate(rows):
        messages = row["messages"]
        rendered = render_example(tokenizer, messages, enable_thinking=False)
        ids = tokenizer(rendered, add_special_tokens=False)["input_ids"]
        n_tok = len(ids)
        lengths.append({"id": row.get("id"), "n_tokens": n_tok})
        if n_tok > max_seq:
            over_ids.append(row.get("id"))

        if i < args.n:
            if contains_nonempty_think(rendered):
                print(f"[FAIL] non-empty <think> in example {row.get('id')}", file=sys.stderr)
                return 1
            # Basic structure checks via string find
            for marker in ["<|im_start|>", "<|im_end|>"]:
                if marker not in rendered:
                    print(f"[FAIL] missing {marker} in {row.get('id')}", file=sys.stderr)
                    return 1
            blocks.append(
                f"===== SAMPLE {i+1} id={row.get('id')} tokens={n_tok} =====\n{rendered}\n"
            )

    out_samples.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Wrote {out_samples}")

    report = {
        "model_name": model_name,
        "max_seq_length": max_seq,
        "n_measured": len(lengths),
        "max_tokens": max(x["n_tokens"] for x in lengths) if lengths else 0,
        "mean_tokens": (sum(x["n_tokens"] for x in lengths) / len(lengths)) if lengths else 0,
        "over_max_seq_ids": over_ids,
        "enable_thinking": False,
        "chat_template_path": str(out_template.relative_to(ROOT)).replace("\\", "/"),
        "rendered_samples_path": str(out_samples.relative_to(ROOT)).replace("\\", "/"),
    }
    report_path = ROOT / "train" / "seq_length_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {report_path}")
    print(f"max_tokens={report['max_tokens']} mean={report['mean_tokens']:.1f} over_2048={len(over_ids)}")

    if over_ids:
        print("[FAIL] examples exceed max_seq_length — do not silently truncate:", file=sys.stderr)
        for eid in over_ids[:20]:
            print(f"  {eid}", file=sys.stderr)
        return 1

    print("[OK] template frozen; samples look clean (thinking off)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
