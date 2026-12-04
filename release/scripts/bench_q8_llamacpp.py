#!/usr/bin/env python3
"""Phase 2: latency/throughput/VRAM bench for Q8_0 GGUF via llama-cpp-python.

Measures on test_iid:
  - batch-1: 3 full runs → median/p95 latency, TTFT, tok/s
  - throughput at concurrency 8/16/32 (thread pool over one loaded model)
  - peak VRAM via nvidia-smi
"""
from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(path: Path, limit: int = 0) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
            if limit and len(rows) >= limit:
                break
    return rows


def percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def nvidia_mem_mib() -> dict:
    try:
        out = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=memory.used,memory.total,utilization.gpu,power.draw",
                "--format=csv,noheader,nounits",
            ],
            text=True,
        ).strip()
        used, total, util, power = [x.strip() for x in out.split(",")]
        return {
            "memory_used_mib": float(used),
            "memory_total_mib": float(total),
            "gpu_util_pct": float(util),
            "power_w": float(power),
        }
    except Exception as e:
        return {"error": str(e)}


def build_prompt(tokenizer, messages: list[dict], chat_template: Path) -> str:
    msgs = [m for m in messages if m.get("role") in ("system", "user")]
    if tokenizer is not None:
        try:
            return tokenizer.apply_chat_template(
                msgs,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=False,
            )
        except TypeError:
            return tokenizer.apply_chat_template(
                msgs, tokenize=False, add_generation_prompt=True
            )
    parts = []
    for m in msgs:
        parts.append(f"<|im_start|>{m['role']}\n{m.get('content','')}<|im_end|>")
    parts.append("<|im_start|>assistant\n<think>\n\n</think>\n\n")
    return "".join(parts)


def one_call(llm, prompt: str, max_new_tokens: int, lock: threading.Lock | None):
    def _run():
        t0 = time.perf_counter()
        first_token_t = None
        n_tokens = 0
        text_parts = []
        stream = llm(
            prompt,
            max_tokens=max_new_tokens,
            temperature=0.0,
            top_p=1.0,
            stream=True,
        )
        for chunk in stream:
            choice = chunk["choices"][0]
            piece = choice.get("text") or ""
            if piece:
                if first_token_t is None:
                    first_token_t = time.perf_counter()
                text_parts.append(piece)
                n_tokens += 1
        t1 = time.perf_counter()
        ttft = (first_token_t - t0) if first_token_t else (t1 - t0)
        latency = t1 - t0
        gen_s = max(1e-9, latency - ttft) if n_tokens > 1 else max(1e-9, latency)
        tok_s = (n_tokens / gen_s) if n_tokens else 0.0
        return {
            "latency_s": latency,
            "ttft_s": ttft,
            "n_tokens": n_tokens,
            "tok_s": tok_s,
            "text": "".join(text_parts),
        }

    if lock is None:
        return _run()
    with lock:
        return _run()


def summarize_latencies(rows: list[dict]) -> dict:
    lats = sorted(r["latency_s"] for r in rows)
    ttfts = sorted(r["ttft_s"] for r in rows)
    toks = [r["tok_s"] for r in rows if r["n_tokens"] > 0]
    return {
        "n": len(rows),
        "latency_median_s": statistics.median(lats) if lats else None,
        "latency_p95_s": percentile(lats, 95) if lats else None,
        "latency_mean_s": statistics.mean(lats) if lats else None,
        "ttft_median_s": statistics.median(ttfts) if ttfts else None,
        "ttft_p95_s": percentile(ttfts, 95) if ttfts else None,
        "tok_s_median": statistics.median(toks) if toks else None,
        "tok_s_mean": statistics.mean(toks) if toks else None,
        "total_wall_s": sum(lats),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--gguf",
        default=str(
            Path.home()
            / "gecx-training-checkpoints"
            / "runC"
            / "gguf_q8_0_gguf"
            / "Qwen3.5-4B.Q8_0.gguf"
        ),
    )
    parser.add_argument("--gold", default=str(ROOT / "data" / "sft" / "test_iid.jsonl"))
    parser.add_argument("--n", type=int, default=0, help="0=all test_iid")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--max-new-tokens", type=int, default=400)
    parser.add_argument("--n-gpu-layers", type=int, default=-1)
    parser.add_argument("--n-ctx", type=int, default=2048)
    parser.add_argument(
        "--out",
        default=str(ROOT / "reports" / "pub" / "bench_q8_llamacpp.json"),
    )
    parser.add_argument(
        "--hf-tokenizer",
        default=str(
            Path.home()
            / "gecx-training-checkpoints"
            / "runB"
            / "final_lr2e-4_seed4242"
            / "merged_bf16"
        ),
    )
    parser.add_argument("--skip-concurrency", action="store_true")
    parser.add_argument("--concurrency", default="8,16,32")
    args = parser.parse_args()

    from llama_cpp import Llama

    rows = load_jsonl(Path(args.gold), args.n)
    print(f"loading GGUF {args.gguf} n={len(rows)}")

    tokenizer = None
    try:
        from transformers import AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained(args.hf_tokenizer, trust_remote_code=True)
        tmpl = ROOT / "train" / "chat_template.jinja"
        if tmpl.exists():
            tokenizer.chat_template = tmpl.read_text(encoding="utf-8")
        print("HF tokenizer ready")
    except Exception as e:
        print(f"[WARN] tokenizer: {e}")

    mem_before = nvidia_mem_mib()
    llm = Llama(
        model_path=args.gguf,
        n_ctx=args.n_ctx,
        n_gpu_layers=args.n_gpu_layers,
        logits_all=False,
        verbose=False,
        n_batch=512,
        n_threads=8,
    )
    mem_after_load = nvidia_mem_mib()

    prompts = [
        build_prompt(tokenizer, r["messages"], ROOT / "train" / "chat_template.jinja")
        for r in rows
    ]

    peak_mem = mem_after_load.get("memory_used_mib", 0.0)
    power_samples = []

    batch1_runs = []
    for run_i in range(args.runs):
        print(f"=== batch-1 run {run_i+1}/{args.runs} ===")
        run_rows = []
        for i, prompt in enumerate(prompts):
            r = one_call(llm, prompt, args.max_new_tokens, lock=None)
            run_rows.append(r)
            snap = nvidia_mem_mib()
            if "memory_used_mib" in snap:
                peak_mem = max(peak_mem, snap["memory_used_mib"])
            if "power_w" in snap:
                power_samples.append(snap["power_w"])
            if (i + 1) % 20 == 0 or i == 0:
                print(
                    f"  [{i+1}/{len(prompts)}] lat={r['latency_s']:.3f}s "
                    f"ttft={r['ttft_s']:.3f}s tok/s={r['tok_s']:.1f}"
                )
        summary = summarize_latencies(run_rows)
        batch1_runs.append(summary)
        print("  summary", summary)

    # Aggregate across 3 runs: median of per-run medians / mean of p95
    lat_meds = [r["latency_median_s"] for r in batch1_runs]
    lat_p95s = [r["latency_p95_s"] for r in batch1_runs]
    ttft_meds = [r["ttft_median_s"] for r in batch1_runs]
    toks = [r["tok_s_median"] for r in batch1_runs]
    batch1_agg = {
        "runs": batch1_runs,
        "latency_median_s": statistics.median(lat_meds),
        "latency_p95_s": statistics.median(lat_p95s),
        "ttft_median_s": statistics.median(ttft_meds),
        "tok_s_median": statistics.median(toks),
        "mean_total_wall_s_per_run": statistics.mean(r["total_wall_s"] for r in batch1_runs),
    }

    concurrency_results = {}
    if not args.skip_concurrency:
        # llama-cpp-python is generally not safe for true parallel decode on one
        # context; we still measure queueing throughput with a lock (serialized
        # GPU decode) AND try unlocked for contended estimate. Primary metric:
        # calls/min with a lock (honest single-model serving throughput under
        # concurrent request arrival) using a thread pool that submits all at once.
        lock = threading.Lock()
        # Use a subset for concurrency to keep wall time reasonable: first 64
        conc_prompts = prompts[: min(64, len(prompts))]
        for c_str in args.concurrency.split(","):
            c = int(c_str.strip())
            print(f"=== concurrency {c} (n={len(conc_prompts)}, locked GPU) ===")
            t0 = time.perf_counter()
            results = []
            with ThreadPoolExecutor(max_workers=c) as ex:
                futs = [
                    ex.submit(one_call, llm, p, args.max_new_tokens, lock)
                    for p in conc_prompts
                ]
                for fut in as_completed(futs):
                    results.append(fut.result())
                    snap = nvidia_mem_mib()
                    if "memory_used_mib" in snap:
                        peak_mem = max(peak_mem, snap["memory_used_mib"])
                    if "power_w" in snap:
                        power_samples.append(snap["power_w"])
            wall = time.perf_counter() - t0
            cpm = len(results) / wall * 60.0
            concurrency_results[str(c)] = {
                "n": len(results),
                "wall_s": wall,
                "calls_per_min": cpm,
                "latency": summarize_latencies(results),
                "note": "serialized decode via lock (single llama.cpp context)",
            }
            print(f"  calls/min={cpm:.2f} wall={wall:.1f}s")

    out = {
        "model": "Q8_0 GGUF",
        "gguf": args.gguf,
        "split": "test_iid",
        "n_examples": len(rows),
        "max_new_tokens": args.max_new_tokens,
        "n_ctx": args.n_ctx,
        "backend": "llama-cpp-python / llama.cpp CUDA",
        "mem_before_load": mem_before,
        "mem_after_load": mem_after_load,
        "peak_vram_mib": peak_mem,
        "power_w_samples": {
            "n": len(power_samples),
            "mean": statistics.mean(power_samples) if power_samples else None,
            "max": max(power_samples) if power_samples else None,
            "median": statistics.median(power_samples) if power_samples else None,
        },
        "batch1": batch1_agg,
        "concurrency": concurrency_results,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
