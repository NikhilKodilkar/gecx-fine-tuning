#!/usr/bin/env python3
"""Run C: export winner adapter to GGUF q8_0 and q4_k_m via Unsloth."""
from __future__ import annotations

import unsloth  # noqa: F401

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from unsloth import FastLanguageModel

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--adapter",
        default=str(Path.home() / "gecx-training-checkpoints" / "runB" / "final_lr2e-4_seed4242" / "adapter"),
    )
    parser.add_argument(
        "--out-dir",
        default=str(Path.home() / "gecx-training-checkpoints" / "runC"),
    )
    parser.add_argument("--max-seq-length", type=int, default=2048)
    parser.add_argument(
        "--methods",
        default="q8_0,q4_k_m",
        help="Comma-separated Unsloth quantization_method values",
    )
    args = parser.parse_args()

    out_root = Path(args.out_dir)
    out_root.mkdir(parents=True, exist_ok=True)
    methods = [m.strip() for m in args.methods.split(",") if m.strip()]

    print(f"Loading adapter folder via FastLanguageModel: {args.adapter}")
    # Unsloth wants the adapter directory as model_name when exporting LoRA→GGUF
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.adapter,
        max_seq_length=args.max_seq_length,
        load_in_4bit=False,
        load_in_16bit=True,
    )
    FastLanguageModel.for_inference(model)

    report = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "adapter": args.adapter,
        "exports": [],
    }

    for method in methods:
        dest = out_root / f"gguf_{method}"
        dest.mkdir(parents=True, exist_ok=True)
        print(f"=== Exporting {method} -> {dest} ===")
        try:
            model.save_pretrained_gguf(str(dest), tokenizer, quantization_method=method)
            # Unsloth may write to <dest>_gguf/ instead of <dest>/
            search_roots = [dest, Path(str(dest) + "_gguf"), out_root]
            ggufs = []
            for root in search_roots:
                if root.exists():
                    for p in sorted(root.rglob("*.gguf")):
                        # Prefer text weights over mmproj
                        name = p.name.lower()
                        if "mmproj" in name:
                            continue
                        if p not in ggufs:
                            ggufs.append(p)
            report["exports"].append(
                {
                    "method": method,
                    "dir": str(dest),
                    "gguf_files": [str(p) for p in ggufs],
                    "ok": bool(ggufs),
                    "error": None if ggufs else "no .gguf found after export",
                }
            )
            print(f"[OK] {method}: {[p.name for p in ggufs]}" if ggufs else f"[FAIL] {method}: no gguf")
        except Exception as e:
            report["exports"].append({"method": method, "dir": str(dest), "ok": False, "error": str(e)})
            print(f"[FAIL] {method}: {e}")

    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    out_json = ROOT / "reports" / "runC_exports.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out_json}")
    return 0 if all(x.get("ok") for x in report["exports"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
