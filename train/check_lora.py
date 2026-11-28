#!/usr/bin/env python3
"""Verify LoRA adapters cover every language layer and none of the vision tower.

Usage:
  python train/check_lora.py
  python train/check_lora.py --config train/default_run_config.json
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_config(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def module_leaf_name(full_name: str) -> str:
    if "." in full_name:
        return full_name.rsplit(".", 1)[-1]
    return full_name


def is_vision_module(name: str) -> bool:
    low = name.lower()
    vision_markers = ["vision", "visual", "vit", "image_encoder", "multi_modal_projector"]
    for m in vision_markers:
        if m in low:
            return True
    return False


def layer_index(name: str) -> int | None:
    # Find "...layers.<N>..." without regex
    parts = name.split(".")
    for i, p in enumerate(parts):
        if p == "layers" and i + 1 < len(parts):
            nxt = parts[i + 1]
            if nxt.isdigit():
                return int(nxt)
    return None


def collect_linear_names(model) -> list[str]:
    names = []
    for name, module in model.named_modules():
        cls = module.__class__.__name__
        if "Linear" in cls and hasattr(module, "weight"):
            names.append(name)
    return names


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(ROOT / "train" / "default_run_config.json"))
    parser.add_argument("--out", default=str(ROOT / "train" / "check_lora_report.json"))
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    model_name = cfg["model_name"]
    lora_cfg = cfg["lora"]
    target_modules = list(lora_cfg["target_modules"])

    import torch
    from unsloth import FastLanguageModel

    print(f"Loading {model_name} (bf16, no 4-bit)...")
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=int(cfg["max_seq_length"]),
        load_in_4bit=False,
        load_in_16bit=True,
        full_finetuning=False,
    )

    # Discover which requested targets actually exist
    linear_names = collect_linear_names(model)
    present_leaves = set(module_leaf_name(n) for n in linear_names)
    matched_targets = [t for t in target_modules if t in present_leaves]
    missing_targets = [t for t in target_modules if t not in present_leaves]
    print(f"Requested targets present: {matched_targets}")
    if missing_targets:
        print(f"[WARN] targets not found on this build (will skip): {missing_targets}")
        # Also try fused names
        fused_hints = [n for n in sorted(present_leaves) if n.startswith("in_proj")]
        print(f"  available in_proj* leaves: {fused_hints}")

    if not matched_targets:
        print("[FAIL] no LoRA target modules matched the loaded model", file=sys.stderr)
        return 1

    model = FastLanguageModel.get_peft_model(
        model,
        r=int(lora_cfg["r"]),
        target_modules=matched_targets,
        lora_alpha=int(lora_cfg["lora_alpha"]),
        lora_dropout=float(lora_cfg["lora_dropout"]),
        bias=lora_cfg.get("bias", "none"),
        use_gradient_checkpointing=lora_cfg.get("use_gradient_checkpointing", "unsloth"),
        random_state=int(cfg["train"]["seed"]),
        max_seq_length=int(cfg["max_seq_length"]),
    )

    # Collect adapters
    adapter_modules = []
    for name, module in model.named_modules():
        cls = module.__class__.__name__
        if "lora" in cls.lower() or hasattr(module, "lora_A") or hasattr(module, "lora_B"):
            adapter_modules.append(name)

    # Also use peft's peft_config target map if available
    peft_targets = []
    if hasattr(model, "peft_config"):
        for _k, conf in model.peft_config.items():
            tm = getattr(conf, "target_modules", None)
            if tm:
                peft_targets = sorted(list(tm)) if not isinstance(tm, str) else [tm]

    by_layer: dict[int, list[str]] = defaultdict(list)
    vision_hits = []
    for name in adapter_modules:
        if is_vision_module(name):
            vision_hits.append(name)
        idx = layer_index(name)
        if idx is not None:
            by_layer[idx].append(name)

    # Language layer coverage: every layers.N that has Linear children should get ≥1 adapter
    lang_layer_ids = set()
    for name in linear_names:
        if is_vision_module(name):
            continue
        idx = layer_index(name)
        if idx is not None:
            lang_layer_ids.add(idx)

    uncovered = sorted(i for i in lang_layer_ids if i not in by_layer)
    ok = True
    if vision_hits:
        print("[FAIL] LoRA found on vision modules:", file=sys.stderr)
        for n in vision_hits[:20]:
            print(f"  {n}", file=sys.stderr)
        ok = False
    if uncovered:
        print(f"[FAIL] language layers with no adapter: {uncovered}", file=sys.stderr)
        ok = False

    print(f"Adapter modules: {len(adapter_modules)}")
    print(f"Language layers covered: {len(by_layer)} / {len(lang_layer_ids)}")
    for idx in sorted(by_layer.keys())[:5]:
        print(f"  layer {idx}: {len(by_layer[idx])} adapters (e.g. {by_layer[idx][0]})")
    if len(by_layer) > 5:
        print(f"  ... ({len(by_layer) - 5} more layers)")

    report = {
        "ok": ok,
        "model_name": model_name,
        "matched_targets": matched_targets,
        "missing_targets": missing_targets,
        "peft_targets": peft_targets,
        "n_adapter_modules": len(adapter_modules),
        "n_language_layers": len(lang_layer_ids),
        "n_covered_layers": len(by_layer),
        "uncovered_layers": uncovered,
        "vision_adapter_hits": vision_hits,
        "adapters_by_layer": {str(k): v for k, v in sorted(by_layer.items())},
    }
    out = Path(args.out)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out}")

    # Free VRAM
    del model
    torch.cuda.empty_cache()

    if not ok:
        print("[FAIL] check_lora FAILED", file=sys.stderr)
        return 1
    print("[OK] check_lora PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
