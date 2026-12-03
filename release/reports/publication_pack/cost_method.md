# Q8_0 inference cost method (per 1,000 calls)

**Date:** 2026-11-29  
**Purpose:** Document every input behind the Phase 2 headline **$0.061 owned / $0.093 rented** per 1,000 Q8_0 calls. Arithmetic only from existing JSON; no re-bench.

**Primary sources**

| Artifact | Path |
|---|---|
| Bench results | `reports/pub/bench_q8_llamacpp.json` |
| Cost write-up | `reports/pub/cost_latency.md` |
| Fig 1 points | `reports/pub/fig1_cost_f1.json` |
| Cost script (formula) | `scripts/write_cost_latency_md.py` |
| Latency bench script | `scripts/bench_q8_llamacpp.py` |
| Paper table T4 | `reports/pub/PAPER_TABLES.md` |

---

## 1. Inputs and sources

### Hourly rates

| Rate | Value | Source |
|---|---:|---|
| Owned (amortised GPU only) | **$0.1852 / h** | `GPU_MSRP_USD / (AMORT_MONTHS × HOURS_PER_MONTH)` in `scripts/write_cost_latency_md.py` |
| Rented RTX 4090 | **$0.34 / h** | RunPod Community Cloud RTX 4090 · https://www.runpod.io/pricing · checked **2026-11-28** (`RENTED_USD_PER_HOUR`, `RENTED_SOURCE` in same script; also `cost_latency.md`) |

Owned **effective** hourly cost during a call is amortisation + electricity (see below). Rented hourly is the RunPod line item only (no separate electricity term).

### What the owned rate includes

| Component | Value | Source / assumption |
|---|---:|---|
| GPU purchase price | **$1,600** | `GPU_MSRP_USD = 1600.0` in `write_cost_latency_md.py` |
| Lifetime | **36 months** | `AMORT_MONTHS = 36` |
| Utilisation (baseline) | **240 h / month** | `HOURS_PER_MONTH = 30 * 8` → 8 h/day useful inference |
| Amortisation $/h | **$0.185185… / h** | `1600 / (36 × 240) = 0.185185…` |
| Mean GPU power draw | **270.977 W** (reported ≈271 W) | `power_w_samples.mean` in `bench_q8_llamacpp.json` (n=744 samples via `nvidia-smi` during bench) |
| Electricity | **$0.14 / kWh** | `ELECTRICITY_USD_PER_KWH = 0.14` — stated US residential-ish assumption in script |
| Peak VRAM (context) | 11871 MiB | bench JSON; not used in $/1k |
| Hardware | One RTX 4090 (24564 MiB) | `env.json` / bench `memory_total_mib` |

Owned cost **does** include: electricity for inference power × time, plus straight-line GPU amortisation at the utilisation above.  
Owned cost **does not** include: cooling/PSU overhead beyond measured GPU power, rack, networking, storage, or software licences.

### Per-call time used

| Quantity | Seconds | Source |
|---|---:|---|
| **Time used in original $/1k** | **0.986808 s/call** | `mean_total_wall_s_per_run / n_examples` = `181.57265268799975 / 184` (`write_cost_latency_md.py` lines 209–211) |
| Mean latency (all timed batch-1 calls) | **0.986808 s/call** | Equal-weight mean of three run means in bench JSON (same value as wall mean / n; sequential batch-1) |
| Median latency (headline latency column) | **0.980308 s/call** | `batch1.latency_median_s` — median of the three per-run medians; used for **latency display**, not original $/1k |

**Coverage of timed calls:** bench split is **`test_iid` only**, `n_examples=184`, **3 sequential batch-1 runs** → **552 timed calls**. `test_novel` (205) was **not** in this latency bench. Ideal full-test mean over 389 (184+205) is **not available** from existing JSON; mean below is over all timed batch-1 calls (552).

---

## 2. Original formula

From `scripts/write_cost_latency_md.py` (Q8 block):

```
sec_per_call   = mean_total_wall_s_per_run / n_examples
kwh_per_call   = (power_w / 1000) × (sec_per_call / 3600)
elec_per_1k    = kwh_per_call × 1000 × 0.14
hours_per_1k   = (sec_per_call × 1000) / 3600
amort_per_1k   = hours_per_1k × (1600 / (36 × 240))
owned_per_1k   = elec_per_1k + amort_per_1k
rented_per_1k  = hours_per_1k × 0.34
```

### Median vs mean — what the original $/1k used

**Original $/1k used MEAN wall time per call**, not median latency.

- Script: `sec_per_call = mean_total_wall_s_per_run / n_examples`
- That equals the mean of per-call latencies under sequential batch-1 (sum of latencies ≈ total wall)
- Reported **median** latency (0.980 s) appears in latency columns / Fig 1 `latency_median_ms` only

### Recompute: median-based vs mean-based $/1k

Power = `270.97741935483873` W. Amort = `$0.185185…/h`. Rent = `$0.34/h`.

| Basis | s/call | GPU-h / 1k | Elec $/1k | Amort $/1k | **Owned $/1k** | **Rented $/1k** |
|---|---:|---:|---:|---:|---:|---:|
| **Mean** (original; all timed batch-1) | 0.986808 | 0.274113 | 0.010399 | 0.050762 | **0.061161** | **0.093199** |
| Median (`batch1.latency_median_s`) | 0.980308 | 0.272308 | 0.010330 | 0.050427 | **0.060758** | **0.092585** |

**Paper / Fig 1 headlines (rounded):** owned **$0.061**, rented **$0.093** — from the **mean** row (`fig1_cost_f1.json`: 0.0611607… / 0.0931985…; `cost_latency.md`: 0.0612 / 0.0932).

Median-based values still round to **$0.061 / $0.093**. **Headline numbers do not change** → **`PAPER_TABLES.md` not updated.**

---

## 3. Sequential batch size 1 on one RTX 4090 via llama.cpp

**Confirmed.**

- Backend: `llama-cpp-python / llama.cpp CUDA` (`bench_q8_llamacpp.json` → `backend`)
- Script: `scripts/bench_q8_llamacpp.py` — batch-1 loop calls `one_call(llm, prompt, …, lock=None)` **one prompt at a time** (no parallel batch decode for the cost timing path)
- Hardware: single GPU, `memory_total_mib: 24564` (RTX 4090); see `reports/pub/publication_pack/env.json`
- GGUF: `Qwen3.5-4B.Q8_0.gguf`; `n_ctx=2048`; `max_new_tokens=400`
- Concurrency stress tests (8/16/32) use a **lock** around decode (“serialized decode via lock (single llama.cpp context)”) and are **not** used for $/1k; cost uses batch-1 wall/mean only
- Bench timestamp: `2026-11-28T20:59:39`

---

## 4. Sensitivity

### Owned — GPU utilisation (amortisation only; electricity unchanged)

Utilisation = fraction of calendar month (30 × 24 = **720 h**) the GPU is assumed busy for amortisation. Baseline paper assumption is **240 h/mo ≈ 33.3%**, not 100%.

Mean s/call = 0.986808; power and electricity as above.

| Utilisation | Hours / month | Amort $/h | Owned $/1k |
|---|---:|---:|---:|
| **25%** | 180 | 0.246914 | **0.0781** |
| **50%** | 360 | 0.123457 | **0.0442** |
| **100%** | 720 | 0.061728 | **0.0273** |
| Baseline (paper) | 240 (~33%) | 0.185185 | **0.0612** |

### Rented — hourly price placeholders

Mean GPU-h / 1k = **0.274113**. Mark **to verify** against current https://www.runpod.io/pricing (Community Cloud RTX 4090).

| Assumed rent $/h | Rented $/1k | Note |
|---:|---:|---|
| **$0.34** | **0.0932** | Paper baseline; checked 2026-11-28 |
| **$0.69** | **0.1891** | Placeholder — **verify** vs current RunPod price page |

---

## 5. Explicit exclusions

These figures are **inference serving cost only** for Q8_0 batch-1 calls. They **exclude**:

- Training / fine-tuning GPU time and cloud spend  
- Evaluation / scoring / significance compute  
- Transcription (ASR) cost  
- Engineering time, MLOps, monitoring, and storage  
- Data labelling / human review  
- Prompt construction host CPU (negligible vs GPU wall in this bench)  
- Gemini / other API spend (separate rows in `cost_latency.md`)

---

## 6. PAPER_TABLES / Fig 1 status

| Item | Action |
|---|---|
| T4 headlines $0.061 owned / $0.093 rented | **Unchanged** (mean recompute matches prior headlines) |
| `fig1_cost_f1.json` | **Unchanged** |
| `cost_latency.md` | **Unchanged** (already mean-based) |
| This file | Methodology + median vs mean table for transparency |

If a future edit switches the headline formula to median latency, update T4 and Fig 1 to owned **$0.061** / rented **$0.093** still at 3-decimal headline rounding, but record unrounded **0.0608 / 0.0926** and note the formula change.
