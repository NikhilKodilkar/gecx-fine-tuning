# GECX Post-Call Fine-Tuning

Fine-tune a small open model so it can do healthcare contact-center post-call work, and show that it reaches at least 95% of a frontier model's accuracy at one-tenth the cost per call or less.

The model reads a patient–clinic call transcript and returns JSON: intent, a short summary, outcome, next step, sentiment, and disposition code. The primary model is Qwen3.5 4B (QLoRA). Gemma 4 E4B is an optional second model on the same data, prompts, test set, and scoring. Gemini is the frontier baseline.

This is a cost-reduction offer for GECX post-call analysis (CX Insights), which is billed separately from the live agent session. The same work is the sabbatical proof that a small open model can carry that job.

## What "done" looks like

A frozen held-out test set of about 200 calls, scored before any training, including whole call types the model never saw. Then a published comparison of:

1. Base Qwen3.5 4B
2. Qwen3.5 4B with a strong prompt and no training
3. Qwen3.5 4B fine-tuned
4. Gemini

Measured on field accuracy (intent, outcome, disposition code, sentiment), summary and next-step quality, valid JSON rate, held-out call types, long calls versus short calls, training time and peak memory, serving cost per 1,000 calls, and p95 latency.

## How this repo gets there

Truth first, transcript second. Code samples the scenario and the correct labels. One open-weight LLM writes a call that must match that scenario. A different-family open-weight LLM checks the transcript against the scenario. Labels stay known because they were chosen before the transcript existed.

The training set is about 2,000 synthetic calls across appointment scheduling, prescription refills, billing, referrals, and insurance. Names, clinics, payers, and clinical details are invented. Real patient data stays out of the set.

| Stage | What it produces |
| --- | --- |
| This repo now | Taxonomy, sampler, generator, validator, and the labelled calls |
| After the set is frozen | Train / validation / held-out split, then a 50-record manual sign-off |
| Baselines | Untuned Qwen3.5 4B and Gemini on the frozen test set |
| Fine-tune | QLoRA on the Mac or the 4090, then a second pass after reading the failures |
| Write-up | Final benchmark against the 95% / one-tenth-cost headline |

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
