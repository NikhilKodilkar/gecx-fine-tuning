#!/usr/bin/env python3
"""Greedy decode test_iid with a GGUF via llama-cpp-python; write preds + score."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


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
    start_tag = "<think>"
    end_tag = "</think>"
    t = text.lstrip()
    if t.startswith(start_tag):
        j = t.find(end_tag)
        if j >= 0:
            return t[j + len(end_tag) :].lstrip()
    return text.strip()


def parse_json_obj(text: str):
    cleaned = strip_think(text)
    end_mark = "<|im_end|>"
    if end_mark in cleaned:
        cleaned = cleaned.split(end_mark, 1)[0].strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end < 0 or end < start:
        return None, "no_json_object"
    try:
        return json.loads(cleaned[start : end + 1]), None
    except json.JSONDecodeError as e:
        return None, f"invalid_json: {e}"


def build_prompt_from_messages(messages: list[dict], chat_template: str | None) -> str:
    """Minimal Qwen-style render if we cannot use HF tokenizer; prefer frozen template via HF."""
    # Use transformers tokenizer from a nearby HF dir if available; else hand-roll im_start format.
    parts = []
    for m in messages:
        role = m.get("role")
        if role not in ("system", "user"):
            continue
        parts.append(f"<|im_start|>{role}\n{m.get('content','')}<|im_end|>")
    parts.append("<|im_start|>assistant\n")
    # Empty think block as training template does with enable_thinking=False
    parts.append("<think>\n\n</think>\n\n")
    return "".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gguf", required=True)
    parser.add_argument("--gold", default=str(ROOT / "data" / "sft" / "test_iid.jsonl"))
    parser.add_argument("--n", type=int, default=0, help="0=all")
    parser.add_argument("--pred-out", required=True)
    parser.add_argument("--score-out", required=True)
    parser.add_argument("--summary-out", required=True)
    parser.add_argument("--max-new-tokens", type=int, default=400)
    parser.add_argument("--n-gpu-layers", type=int, default=-1)
    parser.add_argument("--chat-template", default=str(ROOT / "train" / "chat_template.jinja"))
    parser.add_argument(
        "--hf-tokenizer",
        default=str(
            Path.home()
            / "gecx-training-checkpoints"
            / "runB"
            / "final_lr2e-4_seed4242"
            / "merged_bf16"
        ),
        help="HF tokenizer dir for apply_chat_template",
    )
    args = parser.parse_args()

    from llama_cpp import Llama

    gguf = Path(args.gguf)
    if not gguf.exists():
        print(f"[FAIL] missing gguf: {gguf}", file=sys.stderr)
        return 1

    rows = load_jsonl(Path(args.gold))
    if args.n > 0:
        rows = rows[: args.n]
    print(f"GGUF={gguf} n={len(rows)}")

    # Prefer official chat template rendering
    use_hf = False
    tokenizer = None
    try:
        from transformers import AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained(args.hf_tokenizer, trust_remote_code=True)
        tmpl_path = Path(args.chat_template)
        if tmpl_path.exists():
            tokenizer.chat_template = tmpl_path.read_text(encoding="utf-8")
        use_hf = True
        print("Using HF tokenizer chat template")
    except Exception as e:
        print(f"[WARN] HF tokenizer unavailable ({e}); using hand-rolled prompt")

    llm = Llama(
        model_path=str(gguf),
        n_ctx=2048,
        n_gpu_layers=args.n_gpu_layers,
        logits_all=False,
        verbose=False,
    )

    pred_path = Path(args.pred_out)
    pred_path.parent.mkdir(parents=True, exist_ok=True)
    think_leak_ids = []
    invalid_ids = []

    with pred_path.open("w", encoding="utf-8") as out_f:
        for i, row in enumerate(rows):
            eid = row.get("id", f"row-{i}")
            msgs = [m for m in row["messages"] if m.get("role") in ("system", "user")]
            if use_hf:
                try:
                    prompt = tokenizer.apply_chat_template(
                        msgs,
                        tokenize=False,
                        add_generation_prompt=True,
                        enable_thinking=False,
                    )
                except TypeError:
                    prompt = tokenizer.apply_chat_template(
                        msgs, tokenize=False, add_generation_prompt=True
                    )
            else:
                prompt = build_prompt_from_messages(msgs, None)

            out = llm(
                prompt,
                max_tokens=args.max_new_tokens,
                temperature=0.0,
                top_p=1.0,
                stop=["<|im_end|>"],
                echo=False,
            )
            raw = out["choices"][0]["text"]
            think_leak = contains_nonempty_think(raw)
            if think_leak:
                think_leak_ids.append(eid)
            pred_obj, err = parse_json_obj(raw)
            if pred_obj is None or think_leak:
                invalid_ids.append(eid)
                record = {
                    "id": eid,
                    "prediction": pred_obj,
                    "error": "think_leak" if think_leak else err,
                    "raw": raw[:2000],
                }
            else:
                record = {"id": eid, "prediction": pred_obj}
            out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
            if (i + 1) % 16 == 0 or i == 0:
                print(f"[{i+1}/{len(rows)}] {eid} err={record.get('error')}")

    gold_trim = pred_path.with_name(Path(args.score_out).stem + "_gold.jsonl")
    with gold_trim.open("w", encoding="utf-8") as g:
        for row in rows:
            g.write(json.dumps(row, ensure_ascii=False) + "\n")

    cmd = [
        sys.executable,
        str(ROOT / "eval" / "score.py"),
        "--gold",
        str(gold_trim),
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
    rc = subprocess.run(cmd, check=False)
    summary = {
        "n": len(rows),
        "gguf": str(gguf),
        "think_leak_count": len(think_leak_ids),
        "invalid_count": len(invalid_ids),
        "valid_json_rate": (len(rows) - len(invalid_ids)) / len(rows) if rows else 0.0,
        "score_exit": rc.returncode,
        "pred_path": str(pred_path),
        "score_path": args.score_out,
    }
    Path(args.summary_out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if rc.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
