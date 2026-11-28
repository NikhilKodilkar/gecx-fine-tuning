#!/usr/bin/env python3
"""GECX Run B — bf16 LoRA fine-tune of Qwen3.5-4B with Unsloth (RTX 4090).

Prereqs (must pass first):
  python train/check_env.py
  python train/freeze_template.py --measure-all
  python train/check_lora.py

Smoke test (~100–200 steps):
  python train/train_unsloth.py --smoke

Full run:
  python train/train_unsloth.py --config train/default_run_config.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_config(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def pip_freeze_subset() -> dict[str, str]:
    names = [
        "torch",
        "transformers",
        "unsloth",
        "unsloth_zoo",
        "peft",
        "trl",
        "datasets",
        "flash-linear-attention",
        "causal-conv1d",
        "accelerate",
    ]
    out: dict[str, str] = {}
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=False,
        )
        lines = proc.stdout.splitlines()
        wanted = {n.lower(): n for n in names}
        for line in lines:
            line = line.strip()
            if "==" not in line:
                continue
            pkg, ver = line.split("==", 1)
            key = pkg.lower().replace("_", "-")
            for w in list(wanted.keys()):
                wkey = w.lower().replace("_", "-")
                if key == wkey:
                    out[wanted[w]] = ver
    except Exception as e:
        out["error"] = str(e)
    return out


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def verify_response_mask(tokenizer, example_text: str, labels, instruction_part: str, response_part: str) -> None:
    """Print a short mask audit: only assistant JSON region should be unmasked."""
    # labels is list[int] with -100 for ignored
    ids = tokenizer(example_text, add_special_tokens=False)["input_ids"]
    if len(ids) != len(labels):
        print(f"[WARN] mask length mismatch ids={len(ids)} labels={len(labels)}")
        return
    unmasked = [i for i, lab in enumerate(labels) if lab != -100]
    if not unmasked:
        raise RuntimeError("ALL tokens masked — train_on_responses_only misconfigured")
    # Decode unmasked span
    span_ids = [ids[i] for i in unmasked]
    decoded = tokenizer.decode(span_ids)
    print("--- loss mask audit (unmasked decode) ---")
    print(decoded[:500])
    print("--- end mask audit ---")
    if instruction_part in decoded and response_part not in example_text[example_text.find(response_part) :]:
        print("[WARN] instruction markers appeared in unmasked decode — double-check masking")
    # Expect JSON-ish content
    if "{" not in decoded:
        print("[WARN] unmasked decode has no '{' — unexpected for GECX labels")


def main() -> int:
    parser = argparse.ArgumentParser(description="GECX Unsloth LoRA trainer (4090)")
    parser.add_argument("--config", default=str(ROOT / "train" / "default_run_config.json"))
    parser.add_argument("--smoke", action="store_true", help="Short pipeline test (100 steps)")
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--skip-env-check", action="store_true")
    parser.add_argument("--verify-mask", action="store_true", default=True)
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    if not args.skip_env_check:
        rc = subprocess.run([sys.executable, str(ROOT / "train" / "check_env.py")], check=False)
        if rc.returncode != 0:
            print("[FAIL] check_env.py failed — aborting", file=sys.stderr)
            return 1

    train_path = ROOT / cfg["data"]["train"]
    val_path = ROOT / cfg["data"]["val"]
    for p in [train_path, val_path]:
        if not p.exists():
            print(f"[FAIL] missing data: {p}", file=sys.stderr)
            return 1

    output_dir = Path(args.output_dir) if args.output_dir else ROOT / cfg["paths"]["output_dir"]
    if args.smoke:
        output_dir = ROOT / "train" / "outputs" / "smoke"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Record run config + data hashes up front
    run_meta = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "smoke": bool(args.smoke),
        "config": cfg,
        "data_hashes": {
            "train": file_sha256(train_path),
            "val": file_sha256(val_path),
        },
        "library_versions": pip_freeze_subset(),
        "python": sys.version,
    }
    (output_dir / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")

    import torch
    from datasets import Dataset
    from unsloth import FastLanguageModel
    from unsloth.chat_templates import train_on_responses_only
    from trl import SFTConfig, SFTTrainer

    model_name = cfg["model_name"]
    max_seq = int(cfg["max_seq_length"])
    lora = cfg["lora"]
    train_cfg = cfg["train"]

    print(f"Loading {model_name} bf16 LoRA (4-bit forbidden for Qwen3.5)...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=max_seq,
        load_in_4bit=False,
        load_in_16bit=True,
        full_finetuning=False,
    )

    # Record revision if available
    rev = getattr(getattr(model, "config", None), "_name_or_path", model_name)
    run_meta["model_loaded_as"] = rev
    try:
        from huggingface_hub import hf_hub_download

        # best-effort: read commit from snapshot
        run_meta["model_name"] = model_name
    except Exception:
        pass

    # Discover present target modules (names can vary)
    present = set()
    for name, module in model.named_modules():
        leaf = name.rsplit(".", 1)[-1]
        if "Linear" in module.__class__.__name__:
            present.add(leaf)
    targets = [t for t in lora["target_modules"] if t in present]
    if not targets:
        print(f"[FAIL] no LoRA targets matched; present sample={sorted(list(present))[:40]}", file=sys.stderr)
        return 1
    print(f"LoRA targets ({len(targets)}): {targets}")

    model = FastLanguageModel.get_peft_model(
        model,
        r=int(lora["r"]),
        target_modules=targets,
        lora_alpha=int(lora["lora_alpha"]),
        lora_dropout=float(lora["lora_dropout"]),
        bias=lora.get("bias", "none"),
        use_gradient_checkpointing=lora.get("use_gradient_checkpointing", "unsloth"),
        random_state=int(train_cfg["seed"]),
        max_seq_length=max_seq,
    )

    # Apply frozen template if we saved one
    template_path = ROOT / cfg["paths"]["chat_template"]
    if template_path.exists():
        tokenizer.chat_template = template_path.read_text(encoding="utf-8")
        print(f"Using frozen chat template from {template_path}")

    def formatting_prompts_func(examples):
        # examples["messages"] is a list of message lists when batched
        texts = []
        messages_col = examples["messages"]
        for messages in messages_col:
            try:
                text = tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=False,
                    enable_thinking=False,
                )
            except TypeError:
                text = tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=False,
                )
            texts.append(text)
        return {"text": texts}

    train_rows = load_jsonl(train_path)
    val_rows = load_jsonl(val_path)
    train_ds = Dataset.from_list(train_rows).map(
        formatting_prompts_func,
        batched=True,
        remove_columns=[c for c in train_rows[0].keys() if c != "messages"],
    )
    # Keep id for debugging if present
    val_ds = Dataset.from_list(val_rows).map(
        formatting_prompts_func,
        batched=True,
    )

    max_steps = args.max_steps
    if args.smoke and max_steps is None:
        max_steps = 100
    if max_steps is None:
        max_steps = train_cfg.get("max_steps")

    sft_args = dict(
        output_dir=str(output_dir),
        per_device_train_batch_size=int(train_cfg["per_device_train_batch_size"]),
        gradient_accumulation_steps=int(train_cfg["gradient_accumulation_steps"]),
        learning_rate=float(train_cfg["learning_rate"]),
        lr_scheduler_type=train_cfg["lr_scheduler_type"],
        warmup_ratio=float(train_cfg["warmup_ratio"]),
        logging_steps=int(train_cfg["logging_steps"]),
        optim=train_cfg["optim"],
        seed=int(train_cfg["seed"]),
        bf16=True,
        fp16=False,
        max_seq_length=max_seq,
        dataset_text_field="text",
        packing=False,
        report_to="none",
        save_strategy="steps",
        save_steps=int(train_cfg["save_steps"]),
        eval_strategy="steps",
        eval_steps=int(train_cfg["eval_steps"]),
        per_device_eval_batch_size=1,
    )
    if max_steps:
        sft_args["max_steps"] = int(max_steps)
        sft_args["num_train_epochs"] = 1
    else:
        sft_args["num_train_epochs"] = float(train_cfg["num_train_epochs"])

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_ds,
        eval_dataset=val_ds.select(range(min(64, len(val_ds)))),
        args=SFTConfig(**sft_args),
    )

    if train_cfg.get("train_on_responses_only", True):
        trainer = train_on_responses_only(
            trainer,
            instruction_part=train_cfg["instruction_part"],
            response_part=train_cfg["response_part"],
        )
        print("Enabled train_on_responses_only")

    # Optional: inspect one mask
    if args.verify_mask:
        try:
            sample_text = train_ds[0]["text"]
            # Build a batch the collator would see
            batch = trainer.data_collator([trainer.train_dataset[0]])
            labels = batch["labels"][0].tolist()
            verify_response_mask(
                tokenizer,
                sample_text,
                labels,
                train_cfg["instruction_part"],
                train_cfg["response_part"],
            )
        except Exception as e:
            print(f"[WARN] mask verification skipped: {e}")

    print("Starting training...")
    stats = trainer.train()
    print(stats)

    adapter_dir = output_dir / "adapter"
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    # Also save frozen template beside adapter
    if template_path.exists():
        (adapter_dir / "chat_template.jinja").write_text(
            template_path.read_text(encoding="utf-8"), encoding="utf-8"
        )

    run_meta["finished_at"] = datetime.now(timezone.utc).isoformat()
    run_meta["train_loss"] = getattr(stats, "training_loss", None)
    run_meta["adapter_dir"] = str(adapter_dir).replace("\\", "/")
    (output_dir / "run_config.json").write_text(json.dumps(run_meta, indent=2), encoding="utf-8")
    print(f"[OK] adapter saved to {adapter_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
