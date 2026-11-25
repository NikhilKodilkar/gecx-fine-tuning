# GECX Post-Call Fine-Tuning

Applied post-training study, and a possible enterprise offer: can a small open model do healthcare contact-center post-call analysis at near frontier quality for a fraction of the serving cost?

The hypothesis to test is at least 95% of Gemini's field-level quality at no more than 10% of Gemini's serving cost per call. That number is the target, not a measured result. A second question is how quality moves with the number of fine-tuning examples, and how the model does on call types it never saw in training.

The model reads a synthetic healthcare support-call transcript and returns JSON: `intent`, a short `summary`, `outcome`, `next_step`, `sentiment`, and `disposition_code`. Working labels live in `taxonomy.yaml` (five call families: appointment scheduling, prescription refills, billing, referrals, and insurance). Formal scoring labels stay frozen before the first baseline.

Primary model: Qwen3.5-4B. The exact checkpoint is confirmed at load time. The first fine-tune is standard BF16 LoRA when VRAM allows; 4-bit QLoRA is the fallback to benchmark. Gemma 4 E4B is optional, and only if time, compatibility, and license terms allow. Gemini is the frontier baseline, with model id, pricing, prompts, and settings recorded.

GECX bills post-call analysis (CX Insights) separately from the live agent session. A cheap accurate model is a cost-reduction approach for that work. Synthetic-only scores describe this generator's calls. They are not evidence of real clinical or production validity.

## What "done" looks like

Evaluation cases and the summary / next-step rubric are frozen before any training. The held-out set is about 200 calls, including whole call types absent from training. Iteration uses a separate validation set. The held-out set is scored at planned milestones.

Minimum comparison, on the same cases and schema:

1. Untuned Qwen3.5-4B with a fixed baseline prompt
2. Untuned Qwen3.5-4B with a strong prompt
3. Fine-tuned Qwen3.5-4B
4. Gemini

Metrics: field accuracy and macro F1 for intent, outcome, disposition code, and sentiment; rubric scores for summary and next step; valid-JSON rate; unseen call types; long calls versus short calls; training time and peak VRAM; throughput, p95 latency, and cost per 1,000 calls with stated local-GPU and Gemini price assumptions. A learning curve (for example 100 / 250 / 500 / 1,000 examples) is in scope if time allows.

## Where things stand (2026-11-25)

Two folders. This repo builds the labelled calls. Training runs on the 4090 / Mac MLX in a separate project.

| | State |
| --- | --- |
| This repo | Taxonomy, sampler, generator, noise, validator, audit (v2→v4.1), and SFT export are in place. |
| **Final training set** | `reports/gecx_stable_v4_2.jsonl` — **train + eval**, not train-only. Export: `data/sft/{train,val,test_iid,test_novel}.jsonl`. |
| Quarantine | `reports/gecx_quarantine_v4_2.jsonl` — D10 drops; export guard refuses quarantined rows. |
| Docs | `reports/stable_audit_v4_2.md`, `reports/GECX_FINAL_REVIEW_AND_TRAINING.md`, `reports/nsc_review_v4.md` (79 optional clarity decisions). |
| GPU / MLX | Separate fine-tune env (Unsloth on 4090 or MLX-LM on Mac). Copy `data/sft/` + `system_prompt.txt` + `label_schema.json`. |

### Stable v4.1 split counts (source of truth after D10R)

See `reports/stable_audit_v4_1.md` for the live table. Typical shape after v4.1: ~1.9k stable across `train` / `val` / `test_iid` / `test_novel` / `unassigned_held_out` (held-out not exported).

Next: fine-tune on `data/sft/train.jsonl`, early-stop on `val`, report `test_iid` and `test_novel` separately with `python eval/score.py`.

## How the calls are built

Truth first, transcript second. Code samples the scenario and the correct labels. One open-weight LLM writes a call that must match that scenario. A different-family open-weight LLM checks the transcript. Names, clinics, payers, and clinical details are invented. Real patient data stays out of the set and out of public artifacts.

## Setup

Node.js 20+. API keys live in `.env` (see `.env.example`). The generator reads `FIREWORKS_API_KEY` and `FIREWORKS_BASE_URL`. An optional local OpenAI-compatible server uses `LOCAL_LLM_BASE_URL` and `LOCAL_LLM_API_KEY` when `config.local_option.enabled` is true.

```powershell
npm install
copy .env.example .env
```

## Commands

```powershell
npm test
npm run sample
npm run dry-run
npm run run
npm run qa
```

`npm run dry-run` generates 20 calls and stops. `npm run run` is the full pipeline: sample, generate, validate, split, and QA.
