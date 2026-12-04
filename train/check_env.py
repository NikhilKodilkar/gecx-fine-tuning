#!/usr/bin/env python3
"""GECX Run B env gate: abort if Qwen3.5 fast linear-attention path is unavailable.

Usage (from repo root, with train/.venv active):
  python train/check_env.py
  python train/check_env.py --load-model
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _ok(msg: str) -> None:
    print(f"[OK] {msg}")


def _fail(msg: str) -> None:
    print(f"[FAIL] {msg}", file=sys.stderr)


def _warn(msg: str) -> None:
    print(f"[WARN] {msg}")


def check_python() -> bool:
    major, minor = sys.version_info[:2]
    if (major, minor) != (3, 12):
        _fail(f"Python {major}.{minor} — require 3.12 for FLA / causal-conv1d")
        return False
    _ok(f"Python {major}.{minor}")
    return True


def check_cuda() -> bool:
    try:
        import torch
    except ImportError as e:
        _fail(f"torch missing: {e}")
        return False
    if not torch.cuda.is_available():
        _fail("torch.cuda.is_available() is False")
        return False
    name = torch.cuda.get_device_name(0)
    free, total = torch.cuda.mem_get_info(0)
    _ok(f"CUDA device={name} torch={torch.__version__} free_vram_gb={free/1e9:.1f}/{total/1e9:.1f}")
    return True


def try_import(name: str) -> tuple[bool, str]:
    try:
        mod = importlib.import_module(name)
        ver = getattr(mod, "__version__", "unknown")
        return True, str(ver)
    except Exception as e:
        return False, str(e)


def check_stack() -> bool:
    required = [
        "transformers",
        "peft",
        "trl",
        "datasets",
        "unsloth",
    ]
    ok = True
    for name in required:
        good, info = try_import(name)
        if not good:
            _fail(f"{name}: {info}")
            ok = False
        else:
            _ok(f"{name}={info}")

    # transformers must be v5+
    try:
        import transformers

        major = int(str(transformers.__version__).split(".")[0])
        if major < 5:
            _fail(f"transformers {transformers.__version__} < 5 — Qwen3.5 needs v5")
            ok = False
        else:
            _ok(f"transformers major={major}")
    except Exception as e:
        _fail(f"transformers version check: {e}")
        ok = False
    return ok


def check_fast_path() -> bool:
    """Mirror transformers' is_fast_path_available gate for Gated DeltaNet."""
    missing = []

    cc_ok, cc_info = try_import("causal_conv1d")
    if not cc_ok:
        missing.append(f"causal_conv1d ({cc_info})")
    else:
        _ok(f"causal_conv1d={cc_info}")
        # symbols transformers looks for
        try:
            from causal_conv1d import causal_conv1d_fn, causal_conv1d_update  # noqa: F401

            _ok("causal_conv1d_fn / causal_conv1d_update importable")
        except Exception as e:
            missing.append(f"causal_conv1d symbols: {e}")

    fla_names = ["flash_linear_attention", "fla"]
    fla_mod = None
    for name in fla_names:
        good, info = try_import(name)
        if good:
            fla_mod = name
            _ok(f"{name}={info}")
            break
    if fla_mod is None:
        missing.append("flash_linear_attention / fla")

    # GDN kernels (names vary slightly by FLA version)
    kernel_ok = False
    kernel_errors = []
    for path in [
        ("fla.ops.gated_delta_rule", "chunk_gated_delta_rule"),
        ("fla.ops.gated_delta_rule", "fused_recurrent_gated_delta_rule"),
        ("flash_linear_attention", "chunk_gated_delta_rule"),
    ]:
        mod_name, attr = path
        try:
            mod = importlib.import_module(mod_name)
            if hasattr(mod, attr):
                kernel_ok = True
                _ok(f"GDN kernel via {mod_name}.{attr}")
                break
        except Exception as e:
            kernel_errors.append(f"{mod_name}.{attr}: {e}")

    if not kernel_ok:
        # try nested ops import used by recent FLA
        try:
            from fla.ops.gated_delta_rule import chunk  # type: ignore  # noqa: F401

            kernel_ok = True
            _ok("GDN kernel via fla.ops.gated_delta_rule.chunk")
        except Exception as e:
            kernel_errors.append(str(e))

    if not kernel_ok:
        missing.append("chunk_gated_delta_rule / fused_recurrent_gated_delta_rule (" + "; ".join(kernel_errors[:3]) + ")")

    if missing:
        for m in missing:
            _fail(f"fast path missing: {m}")
        _fail("Abort: install flash-linear-attention + causal-conv1d with --no-build-isolation (see setup_venv.ps1)")
        return False

    _ok("fast linear-attention path looks available")
    return True


def check_load_model(model_name: str) -> bool:
    """Optional: load model briefly and scan stderr/warnings for slow-path messages."""
    caught: list[str] = []

    def _showwarning(message, category, filename, lineno, file=None, line=None):
        text = str(message)
        caught.append(text)
        _warn(f"warning: {text}")

    old = warnings.showwarning
    warnings.showwarning = _showwarning
    try:
        import torch
        from transformers import AutoConfig

        cfg = AutoConfig.from_pretrained(model_name, trust_remote_code=True)
        arch = getattr(cfg, "architectures", None) or getattr(cfg, "model_type", None)
        _ok(f"config loaded model={model_name} arch={arch}")

        # Prefer text-only causal LM if available
        model = None
        try:
            from transformers import AutoModelForCausalLM

            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.bfloat16,
                device_map="auto",
                trust_remote_code=True,
            )
            _ok("loaded AutoModelForCausalLM (bf16)")
        except Exception as e:
            _warn(f"AutoModelForCausalLM failed ({e}); trying FastLanguageModel")
            from unsloth import FastLanguageModel

            model, _tok = FastLanguageModel.from_pretrained(
                model_name=model_name,
                max_seq_length=512,
                load_in_4bit=False,
                load_in_16bit=True,
            )
            _ok("loaded via Unsloth FastLanguageModel")

        # Scan caught warnings for known slow-path phrases (string find, no regex)
        bad_phrases = [
            "fast path is not available",
            "falling back to",
            "pure pytorch",
            "torch_chunk_gated_delta_rule",
        ]
        for w in caught:
            low = w.lower()
            for phrase in bad_phrases:
                if phrase in low:
                    _fail(f"slow-path warning detected: {w}")
                    return False

        # Free VRAM
        del model
        torch.cuda.empty_cache()
        return True
    except Exception as e:
        _fail(f"model load failed: {e}")
        return False
    finally:
        warnings.showwarning = old


def main() -> int:
    parser = argparse.ArgumentParser(description="GECX train env check (4090)")
    parser.add_argument("--load-model", action="store_true", help="Also load Qwen3.5-4B briefly")
    parser.add_argument("--model", default="Qwen/Qwen3.5-4B")
    parser.add_argument("--out", default=str(ROOT / "train" / "check_env_report.json"))
    args = parser.parse_args()

    results = {
        "python": check_python(),
        "cuda": check_cuda(),
        "stack": check_stack(),
        "fast_path": check_fast_path(),
    }
    if args.load_model:
        results["load_model"] = check_load_model(args.model)

    all_ok = all(results.values())
    report = {"ok": all_ok, "checks": results}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

    if not all_ok:
        _fail("check_env FAILED — do not start training")
        return 1
    _ok("check_env PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
