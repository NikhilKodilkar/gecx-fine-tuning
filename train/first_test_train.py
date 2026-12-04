#!/usr/bin/env python3
"""First real GECX test train on the 4090 (WSL).

Uses v4.2 SFT chat JSONL, thinking OFF, bf16 LoRA covering full-attn + DeltaNet + MLP,
assistant-only loss, packing off. Default: 150 steps (~pipeline test, not final Run B).

Usage (WSL):
  source ~/venvs/gecx-qwen/bin/activate
  export HF_HOME=$HOME/ai-model-cache
  cd /mnt/d/projects/gecx-optimizer
  python train/verify_fast_path.py
  python train/first_test_train.py --max-steps 150
"""
from __future__ import annotations

# Unsloth must be imported before transformers / trl / peft
import unsloth  # noqa: F401

import argparse
import hashlib
import json
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import torch
from datasets import Dataset
from unsloth import FastLanguageModel
from unsloth.chat_templates import train_on_responses_only
from trl import SFTConfig, SFTTrainer

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = Path.home() / "gecx-training-checkpoints" / "first-test"

LORA_TARGETS = [
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "in_proj_qkv",
    "in_proj_z",
    "in_proj_a",
    "in_proj_b",
    "out_proj",
    "gate_proj",
    "up_proj",
    "down_proj",
]


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def abort_on_slow_path_warning(message, category, filename, lineno, file=None, line=None):
    text = str(message)
    low = text.lower()
    bad = [
        "causal_conv1d_fn` is falling back",
        "causal_conv1d is not installed",
        "fast path is not available",
    ]
    for phrase in bad:
        if phrase.lower() in low:
            print(f"[FAIL] slow-path warning: {text}", file=sys.stderr)
            raise RuntimeError(f"fast path off: {text}")
    print(f"[WARN] {category.__name__}: {text}")


def text_tokenizer(processor_or_tokenizer):
    """Qwen3.5 Unsloth may return a multimodal Processor; __call__ tries to load images."""
    inner = getattr(processor_or_tokenizer, "tokenizer", None)
    if inner is not None:
        return inner
    return processor_or_tokenizer


def count_tokens(processor_or_tokenizer, text: str) -> int:
    tok = text_tokenizer(processor_or_tokenizer)
    # Prefer encode — never processor.__call__(text), which treats text as an image source.
    if hasattr(tok, "encode"):
        return len(tok.encode(text, add_special_tokens=False))
    ids = tok(text, add_special_tokens=False)["input_ids"]
    return len(ids)


def render_messages(tokenizer, messages: list[dict]) -> str:
    try:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=False,
        )
    except TypeError:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False,
        )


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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="unsloth/Qwen3.5-4B")
    parser.add_argument("--train", default=str(ROOT / "data" / "sft" / "train.jsonl"))
    parser.add_argument("--val", default=str(ROOT / "data" / "sft" / "val.jsonl"))
    parser.add_argument("--chat-template", default=str(ROOT / "train" / "chat_template.jinja"))
    parser.add_argument("--output", default=str(DEFAULT_OUT))
    parser.add_argument("--max-steps", type=int, default=150)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--seed", type=int, default=3407)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    args = parser.parse_args()

    # Install warning gate before model load
    warnings.showwarning = abort_on_slow_path_warning

    train_path = Path(args.train)
    val_path = Path(args.val)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    if not torch.cuda.is_available():
        print("[FAIL] CUDA not available", file=sys.stderr)
        return 1
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"torch={torch.__version__}")

    # Preflight imports (same as verify_fast_path)
    import causal_conv1d  # noqa: F401
    from causal_conv1d import causal_conv1d_fn, causal_conv1d_update  # noqa: F401
    from fla.ops.gated_delta_rule import chunk_gated_delta_rule  # noqa: F401

    print("Fast-path imports OK")

    print(f"Loading {args.model} (bf16, no 4-bit)...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
        full_finetuning=False,
    )

    template_path = Path(args.chat_template)
    if template_path.exists():
        # Set on both processor and inner tokenizer when present
        template_text = template_path.read_text(encoding="utf-8")
        tokenizer.chat_template = template_text
        inner = text_tokenizer(tokenizer)
        if inner is not tokenizer:
            inner.chat_template = template_text
        print(f"Frozen template: {template_path}")
        print(f"tokenizer type={type(tokenizer).__name__} inner={type(inner).__name__}")

    # Discover which LoRA leaves exist
    present = set()
    for name, module in model.named_modules():
        if "Linear" in module.__class__.__name__:
            present.add(name.rsplit(".", 1)[-1])
    targets = [t for t in LORA_TARGETS if t in present]
    print(f"LoRA targets matched ({len(targets)}): {targets}")
    missing = [t for t in LORA_TARGETS if t not in present]
    if missing:
        print(f"[WARN] targets not on this build: {missing}")
    if not targets:
        print("[FAIL] no LoRA targets", file=sys.stderr)
        return 1

    print("Attaching LoRA (vision off)...")
    peft_kwargs = dict(
        r=args.lora_r,
        target_modules=targets,
        lora_alpha=args.lora_alpha,
        lora_dropout=0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=args.seed,
        max_seq_length=args.max_seq_length,
    )
    # Newer Unsloth: keep vision frozen
    try:
        model = FastLanguageModel.get_peft_model(
            model,
            finetune_vision_layers=False,
            finetune_language_layers=True,
            finetune_attention_modules=True,
            finetune_mlp_modules=True,
            **peft_kwargs,
        )
    except TypeError:
        model = FastLanguageModel.get_peft_model(model, **peft_kwargs)

    train_rows = load_jsonl(train_path)
    val_rows = load_jsonl(val_path)
    print(f"Train rows: {len(train_rows)}  Val rows: {len(val_rows)}")

    # Render + sanity on first 3
    rendered = []
    over = []
    max_seen = 0
    for i, row in enumerate(train_rows):
        text = render_messages(tokenizer, row["messages"])
        if i < 3:
            if contains_nonempty_think(text):
                print(f"[FAIL] non-empty <think> in {row.get('id')}", file=sys.stderr)
                return 1
            rendered.append(text)
        n_tok = count_tokens(tokenizer, text)
        if n_tok > max_seen:
            max_seen = n_tok
        if n_tok > args.max_seq_length:
            over.append(row.get("id"))
    print(f"seq_length max_seen={max_seen} over_limit={len(over)}")
    if over:
        print(f"[FAIL] {len(over)} examples exceed max_seq_length — refuse to truncate", file=sys.stderr)
        print("IDs:", over[:20], file=sys.stderr)
        return 1
    (out / "rendered_samples_check.txt").write_text("\n\n=====\n\n".join(rendered), encoding="utf-8")

    def to_text_dataset(rows: list[dict]) -> Dataset:
        texts = []
        ids = []
        for row in rows:
            texts.append(render_messages(tokenizer, row["messages"]))
            ids.append(row.get("id"))
        return Dataset.from_dict({"text": texts, "id": ids})

    train_ds = to_text_dataset(train_rows)
    val_ds = to_text_dataset(val_rows).select(range(min(64, len(val_rows))))

    run_meta = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "max_steps": args.max_steps,
        "lr": args.lr,
        "seed": args.seed,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "grad_accum": args.grad_accum,
        "max_seq_length": args.max_seq_length,
        "targets": targets,
        "data_hashes": {
            "train": file_sha256(train_path),
            "val": file_sha256(val_path),
        },
        "torch": torch.__version__,
        "cuda_device": torch.cuda.get_device_name(0),
    }
    (out / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")

    sft = SFTConfig(
        output_dir=str(out),
        max_length=args.max_seq_length,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_ratio=0.03,
        max_steps=args.max_steps,
        logging_steps=1,
        save_strategy="steps",
        save_steps=50,
        eval_strategy="steps",
        eval_steps=50,
        per_device_eval_batch_size=1,
        optim="adamw_8bit",
        bf16=True,
        seed=args.seed,
        report_to="none",
        packing=False,
        dataset_num_proc=1,
        dataset_text_field="text",
    )

    trainer = SFTTrainer(
        model=model,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        processing_class=tokenizer,
        args=sft,
    )
    trainer = train_on_responses_only(
        trainer,
        instruction_part="<|im_start|>user",
        response_part="<|im_start|>assistant",
    )
    print("Enabled train_on_responses_only")

    # Mask audit
    try:
        batch = trainer.data_collator([trainer.train_dataset[0]])
        labels = batch["labels"][0].tolist()
        ids = batch["input_ids"][0].tolist()
        unmasked = [ids[i] for i, lab in enumerate(labels) if lab != -100]
        decoded = tokenizer.decode(unmasked)
        print("--- loss mask audit (unmasked) ---")
        print(decoded[:400])
        print("--- end ---")
        if "{" not in decoded:
            print("[WARN] unmasked decode has no JSON brace")
    except Exception as e:
        print(f"[WARN] mask audit skipped: {e}")

    print(f"Starting first-test training for {args.max_steps} steps...")
    print("Note: first steps are slow (kernel compile / warm-up). Do not kill early.")
    result = trainer.train()
    print(result)

    adapter = out / "adapter"
    model.save_pretrained(str(adapter))
    tokenizer.save_pretrained(str(adapter))
    if template_path.exists():
        (adapter / "chat_template.jinja").write_text(
            template_path.read_text(encoding="utf-8"), encoding="utf-8"
        )

    run_meta["finished_at"] = datetime.now(timezone.utc).isoformat()
    run_meta["train_loss"] = float(result.training_loss) if result.training_loss is not None else None
    run_meta["peak_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1024**3, 2)
    run_meta["adapter"] = str(adapter)
    (out / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")

    print(f"[OK] adapter: {adapter}")
    print(f"Final loss: {run_meta['train_loss']}")
    print(f"Peak VRAM: {run_meta['peak_vram_gb']} GB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
