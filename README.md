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

## Where things stand (2026-11-17)

Two folders. This repo builds the labelled calls. Training runs on the 4090 in a separate WSL project.

| | State |
| --- | --- |
| This repo | Taxonomy, sampler, generator, noise, validator, and tests are in place. Scenarios are sampled in code; one open-weight model writes the call; a different-family model checks it. |
| Data | The first 1,000 accepted calls are being generated (`npm run` equivalent: `npx tsx gen/run_all.ts --target 1000 --skip-split`). Generation is still running. The full plan is about 2,000 calls. Train, validation, and held-out counts are set after that run finishes. The test set is not frozen. |
| GPU environment | Verified on Windows 11, Ubuntu 24.04.4 LTS under WSL2, project `D:\projects\gecx-qwen-setup` (`/mnt/d/projects/gecx-qwen-setup`). venv `~/venvs/gecx-qwen`, Python 3.12.3. RTX 4090 24 GiB. PyTorch 2.14.1+cu132 with CUDA available. Triton 3.8.0, GPU target `arch=89`. `import unsloth` succeeds. |
| Still open on the GPU box | Qwen weights have not been confirmed downloaded. A forward pass and a training step have not been run. xFormers cannot load with this PyTorch build and falls back to PyTorch attention; that warning is recorded and left alone unless inference or training actually fails. |
| Not started | Untuned smoke test, frozen evaluation, Gemini baseline, fine-tune, learning curve, write-up. |

Next, in order: one untuned Qwen3.5-4B BF16 inference smoke test on a short synthetic call (GPU load, six JSON fields, peak VRAM), then freeze the evaluation set once the 1,000-call batch is in, then a small LoRA pilot (about 50–100 examples) before any full train.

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
