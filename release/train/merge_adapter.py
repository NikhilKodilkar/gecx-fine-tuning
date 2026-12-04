#!/usr/bin/env python3
"""Merge LoRA adapter into base weights (bf16) for serving."""
from __future__ import annotations

import unsloth  # noqa: F401

import argparse
from pathlib import Path

from unsloth import FastLanguageModel


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="unsloth/Qwen3.5-4B")
    parser.add_argument("--adapter", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    print(f"Loading base {args.model} + adapter {args.adapter}")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
        full_finetuning=False,
    )
    from peft import PeftModel

    model = PeftModel.from_pretrained(model, args.adapter)
    print(f"Merging to {out} (merged_16bit)...")
    try:
        model.save_pretrained_merged(str(out), tokenizer, save_method="merged_16bit")
    except Exception as e:
        print(f"[WARN] save_pretrained_merged failed ({e}); falling back to merge_and_unload")
        model = model.merge_and_unload()
        model.save_pretrained(str(out))
        tokenizer.save_pretrained(str(out))
    print(f"[OK] merged model at {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
