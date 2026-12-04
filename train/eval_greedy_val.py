#!/usr/bin/env python3
"""Greedy decode first N val examples with a LoRA adapter; write preds + score.

Usage (WSL):
  source ~/venvs/gecx-qwen/bin/activate
  export HF_HOME=$HOME/ai-model-cache
  cd /mnt/d/projects/gecx-optimizer
  python train/eval_greedy_val.py --n 64
"""
from __future__ import annotations

import unsloth  # noqa: F401

import argparse
import json
import sys
from pathlib import Path

import torch
from unsloth import FastLanguageModel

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


def text_tokenizer(processor_or_tokenizer):
    inner = getattr(processor_or_tokenizer, "tokenizer", None)
    if inner is not None:
        return inner
    return processor_or_tokenizer


def contains_nonempty_think(text: str) -> bool:
    start_tag = "<think>"
    end_tag = "</think>"
    pos = 0
    while True:
        i = text.find(start_tag, pos)
        if i < 0:
            return False
        j = text.find(end_tag, i + len(start_tag))
        if j < 0:
            return True
        if text[i + len(start_tag) : j].strip():
            return True
        pos = j + len(end_tag)


def strip_think(text: str) -> str:
    """Remove leading empty/non-empty think block if present."""
    start_tag = "<think>"
    end_tag = "</think>"
    t = text.lstrip()
    if t.startswith(start_tag):
        j = t.find(end_tag)
        if j >= 0:
            return t[j + len(end_tag) :].lstrip()
    return text.strip()


def parse_json_obj(text: str) -> tuple[dict | None, str | None]:
    cleaned = strip_think(text)
    # Truncate at im_end if model echoed it
    end_mark = "<|im_end|>"
    if end_mark in cleaned:
        cleaned = cleaned.split(end_mark, 1)[0].strip()
    # Find first { ... last }
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end < 0 or end < start:
        return None, "no_json_object"
    try:
        return json.loads(cleaned[start : end + 1]), None
    except json.JSONDecodeError as e:
        return None, f"invalid_json: {e}"


def build_prompt(tokenizer, messages: list[dict]) -> str:
    prompt_msgs = [m for m in messages if m.get("role") in ("system", "user")]
    try:
        return tokenizer.apply_chat_template(
            prompt_msgs,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        return tokenizer.apply_chat_template(
            prompt_msgs,
            tokenize=False,
            add_generation_prompt=True,
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="unsloth/Qwen3.5-4B")
    parser.add_argument(
        "--adapter",
        default=str(Path.home() / "gecx-training-checkpoints" / "first-test" / "adapter"),
    )
    parser.add_argument(
        "--no-adapter",
        action="store_true",
        help="Run 0 baseline: untuned base model (ignore --adapter)",
    )
    parser.add_argument("--val", default=str(ROOT / "data" / "sft" / "val.jsonl"))
    parser.add_argument("--chat-template", default=str(ROOT / "train" / "chat_template.jinja"))
    parser.add_argument("--n", type=int, default=64, help="0 = all rows in --val")
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--max-new-tokens", type=int, default=400)
    parser.add_argument(
        "--pred-out",
        default=str(ROOT / "reports" / "first_test_val64_preds.jsonl"),
    )
    parser.add_argument(
        "--score-out",
        default=str(ROOT / "reports" / "first_test_val64_score.json"),
    )
    parser.add_argument(
        "--summary-out",
        default=str(ROOT / "reports" / "first_test_val64_summary.json"),
    )
    args = parser.parse_args()

    adapter = Path(args.adapter)
    if not args.no_adapter and not adapter.exists():
        print(f"[FAIL] adapter missing: {adapter}", file=sys.stderr)
        return 1

    limit = None if args.n == 0 else args.n
    rows = load_jsonl(Path(args.val), limit=limit)
    print(f"Evaluating n={len(rows)} from {args.val}")
    print(f"Adapter: {'NONE (Run 0 baseline)' if args.no_adapter else adapter}")

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
        full_finetuning=False,
    )
    if not args.no_adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, str(adapter))
    FastLanguageModel.for_inference(model)

    template_path = Path(args.chat_template)
    if template_path.exists():
        tmpl = template_path.read_text(encoding="utf-8")
        tokenizer.chat_template = tmpl
        inner = text_tokenizer(tokenizer)
        if inner is not tokenizer:
            inner.chat_template = tmpl
        print(f"Frozen template: {template_path}")

    tok = text_tokenizer(tokenizer)
    # EOS
    eos_id = None
    for candidate in ["<|im_end|>", tok.eos_token]:
        if candidate is None:
            continue
        tid = tok.convert_tokens_to_ids(candidate) if candidate != tok.eos_token else tok.eos_token_id
        if tid is not None and tid != tok.unk_token_id:
            eos_id = tid
            print(f"EOS token={candidate!r} id={eos_id}")
            break

    pred_path = Path(args.pred_out)
    pred_path.parent.mkdir(parents=True, exist_ok=True)

    think_leak_ids = []
    invalid_ids = []
    preds = []

    model.eval()
    with pred_path.open("w", encoding="utf-8") as out_f:
        for i, row in enumerate(rows):
            eid = row.get("id", f"row-{i}")
            prompt = build_prompt(tokenizer, row["messages"])
            inputs = tok(prompt, return_tensors="pt", add_special_tokens=False)
            inputs = {k: v.to(model.device) for k, v in inputs.items()}
            gen_kwargs = dict(
                max_new_tokens=args.max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                use_cache=True,
            )
            if eos_id is not None:
                gen_kwargs["eos_token_id"] = eos_id

            with torch.inference_mode():
                out_ids = model.generate(**inputs, **gen_kwargs)

            prompt_len = inputs["input_ids"].shape[1]
            new_ids = out_ids[0, prompt_len:]
            raw = tok.decode(new_ids, skip_special_tokens=False)
            # Also a clean decode without specials for JSON attempt
            raw_nospecial = tok.decode(new_ids, skip_special_tokens=True)

            think_leak = contains_nonempty_think(raw) or contains_nonempty_think(raw_nospecial)
            if think_leak:
                think_leak_ids.append(eid)

            pred_obj, err = parse_json_obj(raw_nospecial)
            if pred_obj is None:
                pred_obj, err = parse_json_obj(raw)
            if pred_obj is None or think_leak:
                invalid_ids.append(eid)
                record = {
                    "id": eid,
                    "prediction": pred_obj,
                    "error": "think_leak" if think_leak else err,
                    "raw": raw_nospecial[:2000],
                }
            else:
                record = {"id": eid, "prediction": pred_obj}

            preds.append(record)
            out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
            out_f.flush()
            if (i + 1) % 8 == 0 or i == 0:
                print(f"[{i+1}/{len(rows)}] {eid} err={record.get('error')}")

    print(f"Wrote preds: {pred_path}")
    print(f"think_leak={len(think_leak_ids)} invalid_or_leak={len(invalid_ids)}")

    # Score via eval/score.py helpers
    sys.path.insert(0, str(ROOT / "eval"))
    # Run score.py as subprocess for the official report shape
    import subprocess

    cmd = [
        sys.executable,
        str(ROOT / "eval" / "score.py"),
        "--gold",
        args.val,
        "--pred",
        str(pred_path),
        "--stable",
        str(ROOT / "reports" / "gecx_stable_v4_2.jsonl"),
        "--train-sft",
        str(ROOT / "data" / "sft" / "train.jsonl"),
        "--split-name",
        Path(args.score_out).stem,
        "--out",
        args.score_out,
    ]
    # score.py scores all gold rows in --gold; we need only the evaluated rows.
    gold_trim = Path(args.pred_out).with_name(Path(args.score_out).stem + "_gold.jsonl")
    with gold_trim.open("w", encoding="utf-8") as g:
        for row in rows:
            g.write(json.dumps(row, ensure_ascii=False) + "\n")
    cmd[cmd.index("--gold") + 1] = str(gold_trim)

    print("Running score.py...")
    rc = subprocess.run(cmd, check=False)
    summary = {
        "n": len(rows),
        "adapter": None if args.no_adapter else str(adapter),
        "baseline_untuned": bool(args.no_adapter),
        "model": args.model,
        "pred_path": str(pred_path),
        "score_path": args.score_out,
        "think_leak_ids": think_leak_ids,
        "invalid_ids": invalid_ids,
        "think_leak_count": len(think_leak_ids),
        "invalid_count": len(invalid_ids),
        "valid_json_rate": (len(rows) - len(invalid_ids)) / len(rows) if rows else 0.0,
        "score_exit": rc.returncode,
    }
    Path(args.summary_out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if rc.returncode != 0:
        print("[WARN] score.py exited non-zero", file=sys.stderr)
    return 0 if rc.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
