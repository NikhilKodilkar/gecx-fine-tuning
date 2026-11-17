# BUILD.md - Synthetic Healthcare Call Dataset Generator (GECX Post-Call Project)

Owner: Nikhil | Executor: Cursor | Version: 1.0 | Date: 2026-11-13

## Goal

Generate 2,000 labelled, synthetic patient <-> clinic call transcripts for fine-tuning a small open model (Qwen3.5 4B) on post-call work: intent, summary, outcome, next step, sentiment and disposition code.

Core rule: truth first, transcript second.
1. Code samples the scenario and expected labels.
2. One LLM writes a conversation that must match that scenario.
3. A different LLM checks the transcript against the scenario without seeing the labels first.

## Non-goals

- No audio. Text only.
- No real patient data, clinic names, or people.
- No fine-tuning in this build.
- No Claude or Gemini outputs in the generated training data.

## Implementation

Node.js + TypeScript under gen/. Vitest under tests/. Config in config.yaml and .env.
React/Vite review UI (optional, later) stays separate from the generator.

## Commands

npm install
npm test
npm run sample
npm run dry-run
npm run run
npm run qa

## Execution order

1. taxonomy.yaml + schema + tests
2. Scenario sampler
3. Prompts + generator + summarizer -> dry-run 20 -> stop for review
4. Noise injector + tests
5. Validator
6. Full run -> dedupe/split -> QA report
7. Stop for 50-record manual review