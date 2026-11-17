# GECX Optimizer - Post-Call Synthetic Dataset

Node.js + TypeScript pipeline that builds 2,000 labelled synthetic patient-clinic call transcripts for fine-tuning a small open model on post-call work.

Truth first, transcript second: scenarios and labels are sampled in code; an LLM writes the call; a different-family LLM validates it.

## Stack

- Generator pipeline: Node 20+, TypeScript, Vitest
- LLM access: Fireworks (open-weight models only for training data) via `.env`
- Optional later: React + Vite review UI (separate from `gen/`) for the 50-record manual sign-off

## Setup

```powershell
cd D:\projects\gecx-optimizer
npm install
copy .env.example .env
# Fill FIREWORKS_API_KEY and FIREWORKS_BASE_URL
```

## Commands

```powershell
npm test
npm run sample
npm run dry-run
npm run run
npm run qa
```

## Current milestone

Steps 1-2 done (taxonomy, tests, sampler). Step 3 next: set Fireworks keys in `.env`, run `npm run dry-run`, then stop for Nikhil review before a full paid run.