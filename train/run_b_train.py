#!/usr/bin/env python3
"""GECX Run B — full bf16 LoRA train (WSL / 4090).

Thinking OFF, DeltaNet+attn+MLP LoRA, assistant-only loss, packing off.
Selects best checkpoint by eval_loss (load_best_model_at_end), then saves adapter.

Usage:
  python train/run_b_train.py --lr 1e-4 --seed 3407 --epochs 3 --run-name lr1e-4_seed3407
"""
from __future__ import annotations

import unsloth  # noqa: F401

import argparse
import hashlib
import json
import subprocess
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
CKPT_ROOT = Path.home() / "gecx-training-checkpoints" / "runB"  # overridden by --ckpt-root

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
    for phrase in [
        "causal_conv1d_fn` is falling back",
        "causal_conv1d is not installed",
        "fast path is not available",
    ]:
        if phrase.lower() in low:
            print(f"[FAIL] slow-path warning: {text}", file=sys.stderr)
            raise RuntimeError(f"fast path off: {text}")
    print(f"[WARN] {category.__name__}: {text}")


def text_tokenizer(processor_or_tokenizer):
    inner = getattr(processor_or_tokenizer, "tokenizer", None)
    return inner if inner is not None else processor_or_tokenizer


def count_tokens(processor_or_tokenizer, text: str) -> int:
    tok = text_tokenizer(processor_or_tokenizer)
    if hasattr(tok, "encode"):
        return len(tok.encode(text, add_special_tokens=False))
    return len(tok(text, add_special_tokens=False)["input_ids"])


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


def library_versions() -> dict:
    out = {}
    try:
        import importlib.metadata as md

        for name in [
            "torch",
            "transformers",
            "unsloth",
            "unsloth_zoo",
            "peft",
            "trl",
            "datasets",
            "flash-linear-attention",
            "causal-conv1d",
        ]:
            try:
                out[name] = md.version(name)
            except Exception:
                pass
    except Exception as e:
        out["error"] = str(e)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="unsloth/Qwen3.5-4B")
    parser.add_argument("--train", default=str(ROOT / "data" / "sft" / "train.jsonl"))
    parser.add_argument("--val", default=str(ROOT / "data" / "sft" / "val.jsonl"))
    parser.add_argument("--chat-template", default=str(ROOT / "train" / "chat_template.jinja"))
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--seed", type=int, default=3407)
    parser.add_argument("--epochs", type=float, default=3.0)
    parser.add_argument("--max-steps", type=int, default=None, help="Overrides epochs if set")
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument("--eval-steps", type=int, default=50)
    parser.add_argument("--save-steps", type=int, default=50)
    parser.add_argument("--warmup-ratio", type=float, default=0.03)
    parser.add_argument(
        "--ckpt-root",
        default=None,
        help="Checkpoint root directory (default: ~/gecx-training-checkpoints/runB)",
    )
    args = parser.parse_args()

    warnings.showwarning = abort_on_slow_path_warning

    ckpt_root = Path(args.ckpt_root) if args.ckpt_root else CKPT_ROOT
    out = ckpt_root / args.run_name
    out.mkdir(parents=True, exist_ok=True)

    if not torch.cuda.is_available():
        print("[FAIL] CUDA not available", file=sys.stderr)
        return 1

    # Fast-path gate
    import causal_conv1d  # noqa: F401
    from causal_conv1d import causal_conv1d_fn, causal_conv1d_update  # noqa: F401
    from fla.ops.gated_delta_rule import chunk_gated_delta_rule  # noqa: F401

    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"Run: {args.run_name} lr={args.lr} seed={args.seed} epochs={args.epochs}")

    train_path = Path(args.train)
    val_path = Path(args.val)

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
        full_finetuning=False,
    )

    template_path = Path(args.chat_template)
    if template_path.exists():
        tmpl = template_path.read_text(encoding="utf-8")
        tokenizer.chat_template = tmpl
        inner = text_tokenizer(tokenizer)
        if inner is not tokenizer:
            inner.chat_template = tmpl

    # Model revision best-effort
    model_rev = None
    try:
        cfg = getattr(model, "config", None)
        model_rev = getattr(cfg, "_commit_hash", None) or getattr(cfg, "name_or_path", None)
    except Exception:
        pass

    present = set()
    for name, module in model.named_modules():
        if "Linear" in module.__class__.__name__:
            present.add(name.rsplit(".", 1)[-1])
    targets = [t for t in LORA_TARGETS if t in present]
    print(f"LoRA targets ({len(targets)}): {targets}")
    if not targets:
        return 1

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

    over = []
    for row in train_rows:
        text = render_messages(tokenizer, row["messages"])
        if contains_nonempty_think(text):
            print(f"[FAIL] nonempty think in {row.get('id')}", file=sys.stderr)
            return 1
        if count_tokens(tokenizer, text) > args.max_seq_length:
            over.append(row.get("id"))
    if over:
        print(f"[FAIL] over-length IDs: {over[:20]}", file=sys.stderr)
        return 1

    def to_ds(rows: list[dict]) -> Dataset:
        return Dataset.from_dict(
            {
                "text": [render_messages(tokenizer, r["messages"]) for r in rows],
                "id": [r.get("id") for r in rows],
            }
        )

    train_ds = to_ds(train_rows)
    # Full val for loss; greedy score later uses fixed 64 subset
    val_ds = to_ds(val_rows)

    steps_per_epoch = max(1, (len(train_rows) + args.grad_accum - 1) // args.grad_accum)
    total_steps = int(args.max_steps) if args.max_steps else int(args.epochs * steps_per_epoch)
    warmup_steps = max(1, int(total_steps * args.warmup_ratio))

    run_meta = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "run_name": args.run_name,
        "model": args.model,
        "model_revision": model_rev,
        "lr": args.lr,
        "seed": args.seed,
        "epochs": args.epochs,
        "max_steps": args.max_steps,
        "planned_total_steps": total_steps,
        "warmup_steps": warmup_steps,
        "grad_accum": args.grad_accum,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "targets": targets,
        "max_seq_length": args.max_seq_length,
        "packing": False,
        "enable_thinking": False,
        "train_on_responses_only": True,
        "data_hashes": {
            "train": file_sha256(train_path),
            "val": file_sha256(val_path),
        },
        "library_versions": library_versions(),
        "torch": torch.__version__,
        "cuda_device": torch.cuda.get_device_name(0),
        "python": sys.version,
    }
    (out / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")

    sft = SFTConfig(
        output_dir=str(out),
        max_length=args.max_seq_length,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_steps=warmup_steps,
        num_train_epochs=args.epochs if args.max_steps is None else 1.0,
        max_steps=args.max_steps if args.max_steps is not None else -1,
        logging_steps=1,
        eval_strategy="steps",
        eval_steps=args.eval_steps,
        save_strategy="steps",
        save_steps=args.save_steps,
        save_total_limit=4,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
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

    # Mask audit once
    try:
        batch = trainer.data_collator([trainer.train_dataset[0]])
        labels = batch["labels"][0].tolist()
        ids = batch["input_ids"][0].tolist()
        unmasked = [ids[i] for i, lab in enumerate(labels) if lab != -100]
        decoded = text_tokenizer(tokenizer).decode(unmasked)
        print("--- loss mask audit ---")
        print(decoded[:350])
        print("--- end ---")
    except Exception as e:
        print(f"[WARN] mask audit: {e}")

    print("Starting Run B training (first steps slow — kernel warm-up)...")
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
    run_meta["metrics"] = getattr(result, "metrics", None)
    (out / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")

    # Persist trainer state best checkpoint pointer if present
    best = getattr(trainer.state, "best_model_checkpoint", None)
    run_meta["best_model_checkpoint"] = best
    (out / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")

    print(f"[OK] adapter={adapter}")
    print(f"train_loss={run_meta['train_loss']} peak_vram={run_meta['peak_vram_gb']}GB best={best}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
