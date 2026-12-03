**What:** Phase 2 cost & latency — Q8_0 on RTX 4090 (llama.cpp) + Gemini API from Phase 1 caches.  
**Headline:** see table (cost per 1k calls). Prices checked 2026-11-28.  
**Caveat:** Second frontier provider skipped; concurrency uses one llama.cpp context (serialized decode under a lock).

# Cost and latency — Phase 2

**Date:** 2026-11-29

## Q8_0 on owned RTX 4090 (llama.cpp)

- GGUF: `/home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf`
- Split: `test_iid` n=184 × 3 runs
- Batch-1 latency median / p95: **0.980 s** / **1.129 s**
- TTFT median: **0.062 s**; tok/s median: **141.6**
- Peak VRAM: **11871 MiB**
- Power samples: mean=271.0 W, max=290.4 W (n=744)

### Throughput (concurrency)

| Concurrency | calls/min | wall s | note |
|---|---:|---:|---|
| 8 | 60.52 | 63.5 | serialized decode via lock (single llama.cpp context) |
| 16 | 60.25 | 63.7 | serialized decode via lock (single llama.cpp context) |
| 32 | 59.58 | 64.4 | serialized decode via lock (single llama.cpp context) |

### Cost per 1,000 calls (Q8_0)

| Mode | $/1k calls | Assumptions |
|---|---:|---|
| Owned GPU (power + amort.) | **0.0612** | power≈271 W × 0.987 s/call; electricity $0.14/kWh; GPU $1600 / 36 mo / 240 h/mo (=$0.1852/h); elec $0.0104 + amort $0.0508 |
| Rented RTX 4090 | **0.0932** | $0.34/h · https://www.runpod.io/pricing (Community Cloud RTX 4090) · checked 2026-11-28; 0.2741 GPU-h / 1k calls |

## Frontier API (Gemini Phase 1 caches)

Prices from [https://ai.google.dev/gemini-api/docs/pricing](https://ai.google.dev/gemini-api/docs/pricing) checked **2026-11-28**.

| Model | $/1M in | $/1M out | Notes |
|---|---:|---:|---|
| `gemini-3.5-flash-lite` | 0.3 | 2.5 | Paid tier Standard; output includes thinking tokens |
| `gemini-3.7-flash` | 0.75 | 3.75 | Priced as gemini-3.8-flash (3.7 auto-routes); promo thru 2026-12-31 |
| `gemini-3.1-pro-preview` | 2.0 | 12.0 | Pro preview; thinkingBudget=128; output includes thinking tokens |

### test_iid token / latency / cost

| Model | setting | n | prompt tok | out tok (bill) | med lat ms | p95 lat ms | $/1k |
|---|---|---:|---:|---:|---:|---:|---:|
| `gemini-3.5-flash-lite` | zero_shot | 180 | 347603 | 24226 | 776.0 | 950.4 | 0.9158 |
| `gemini-3.5-flash-lite` | few_shot | 184 | 928039 | 29523 | 834.5 | 978.7 | 1.9142 |
| `gemini-3.5-flash-lite` | structured | 184 | 355063 | 26432 | 872.5 | 972.7 | 0.9380 |
| `gemini-3.5-flash-lite` | zero_shot_thinking_default | 184 | 355063 | 24949 | 762.5 | 917.5 | 0.9179 |
| `gemini-3.7-flash` | zero_shot | 184 | 355063 | 21507 | 2535.0 | 3257.1 | 1.8856 |
| `gemini-3.7-flash` | few_shot | 184 | 928039 | 25938 | 2689.0 | 3265.1 | 4.3114 |
| `gemini-3.7-flash` | structured | 184 | 355063 | 21367 | 2704.5 | 3860.8 | 1.8827 |
| `gemini-3.7-flash` | zero_shot_thinking_default | 148 | 281035 | 77805 | 6639.5 | 11151.1 | 3.3956 |
| `gemini-3.1-pro-preview` | zero_shot | 184 | 355615 | 178195 | 7946.2 | 10704.8 | 15.4868 |

### Pro test_novel

`gemini-3.1-pro-preview` / zero_shot_d8fix / test_novel: **complete (205/205 OK, run 2026-12-01)**. Cost and latency for this split are not tabulated here; the cost tables above cover test_iid only. Quota history and resume log: `gemini_pro_tier_status.md`.

Partial cache note (not used in tables): n_files=65, n_ok≈59.

## Combined table (test_iid)

| Model / setting | next_step F1 | outcome F1 | med lat | p95 lat | $/1k |
|---|---:|---:|---:|---:|---:|
| Q8_0 owned 4090 | 0.7907 | 0.9780 | 980 ms | 1129 ms | 0.0612 |
| Q8_0 rented 4090 | 0.7907 | 0.9780 | 980 ms | 1129 ms | 0.0932 |
| bf16 winner (quality ref) | 0.7859 | 0.9780 | — | — | — |
| gemini-3.5-flash-lite/zero_shot | 0.7191 | 0.9507 | 776 ms | — | 0.9158 |
| gemini-3.5-flash-lite/few_shot | 0.6979 | 0.9554 | 834 ms | — | 1.9142 |
| gemini-3.5-flash-lite/structured | 0.7074 | 0.9468 | 872 ms | — | 0.9380 |
| gemini-3.5-flash-lite/zero_shot_thinking_default | 0.7199 | 0.9498 | 762 ms | — | 0.9179 |
| gemini-3.7-flash/zero_shot | 0.7096 | 0.8480 | 2535 ms | — | 1.8856 |
| gemini-3.7-flash/few_shot | 0.6512 | 0.9528 | 2689 ms | — | 4.3114 |
| gemini-3.7-flash/structured | 0.7229 | 0.9584 | 2704 ms | — | 1.8827 |
| gemini-3.7-flash/zero_shot_thinking_default | 0.7430 | 0.9266 | 6640 ms | — | 3.3956 |
| gemini-3.1-pro-preview/zero_shot | 0.7857 | 0.9441 | 7946 ms | — | 15.4868 |

## Figure 1 data — next_step macro-F1 vs cost per 1k (log x)

```mermaid
%%{init: {'themeVariables': {'xyChart': {'plotColorPalette': '#1f77b4'}}}}%%
xychart-beta
  title "Fig 1: next_step macro-F1 vs $/1k calls"
```

| Point | next_step macro-F1 | $/1k |
|---|---:|---:|
| Q8_0 owned | 0.7907 | 0.0612 |
| Q8_0 rented | 0.7907 | 0.0932 |
| gemini-3.5-flash-lite/zero_shot | 0.7191 | 0.9158 |
| gemini-3.5-flash-lite/zero_shot_thinking_default | 0.7199 | 0.9179 |
| gemini-3.5-flash-lite/structured | 0.7074 | 0.9380 |
| gemini-3.7-flash/structured | 0.7229 | 1.8827 |
| gemini-3.7-flash/zero_shot | 0.7096 | 1.8856 |
| gemini-3.5-flash-lite/few_shot | 0.6979 | 1.9142 |
| gemini-3.7-flash/zero_shot_thinking_default | 0.7430 | 3.3956 |
| gemini-3.7-flash/few_shot | 0.6512 | 4.3114 |
| gemini-3.1-pro-preview/zero_shot | 0.7857 | 15.4868 |

*Plot tip:* x = log10($/1k), y = next_step macro-F1. Q8_0 owned sits far left; thinking_default flagship sits right (tokens + latency).

Machine-readable Fig 1 points: `reports\pub\fig1_cost_f1.json`.

## Sources

- Gemini pricing: https://ai.google.dev/gemini-api/docs/pricing (checked 2026-11-28)
- RunPod RTX 4090 Community: https://www.runpod.io/pricing (Community Cloud RTX 4090) (checked 2026-11-28)
- Bench JSON: `reports\pub\bench_q8_llamacpp.json`
