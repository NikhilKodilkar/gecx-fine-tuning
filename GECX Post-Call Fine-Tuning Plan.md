# GECX Post-Call Fine-Tuning Plan

## Goal

Fine-tune a small open model (Qwen3.5 4B, with Gemma 4 E4B as an optional second model) to do contact-center post-call work for healthcare calls. Show it matches a frontier model (Gemini) on accuracy at a fraction of the cost per call. This builds hands-on credibility for the sabbatical and doubles as a Miratech offer.

## The task

Input: a call transcript. Output (JSON): intent, short summary, call outcome (resolved, escalated, callback needed), next step, customer sentiment and disposition code.

## Data

- Synthetic healthcare calls only, with no real patient data. Covers appointment scheduling, prescription refills, billing questions, referrals and insurance.
- Generate about 2,000 transcripts with known correct labels. Check the terms of whichever model generates them.
- Freeze a held-out test set of about 200 calls before any training. Hold out some whole call types to test generalization.

## Models to compare

1. Base Qwen3.5 4B with no training
2. Qwen3.5 4B, strongly prompted
3. Qwen3.5 4B fine-tuned (QLoRA on the Mac or the 4090); Gemma 4 E4B optional
4. Gemini as the frontier baseline
5. Optional: a hosted decision model (Strands Decider or Decision-1) for intent only

## Test plan: Qwen3.5 4B (Gemma 4 E4B optional)

The core result needs only Qwen3.5 4B: base model vs fine-tuned model vs Gemini. Add Gemma later only if time allows, to show the method works on more than one model. If you do, run it on the same data, prompts, test set and scoring.

|  | Qwen3.5 4B | Gemma 4 E4B |
| --- | --- | --- |
| Why test it | Top-ranked 4B model, 256K context, Apache 2.0 license | Google model, which fits the GECX story; good at function calling |
| Size | About 3.3–4 GB at 4-bit | About 6.6–9.5 GB, heavier than its 4B compute suggests |
| Mac (M3 Pro, 18 GB) | QLoRA, comfortable | QLoRA, tight; keep examples to about 2k tokens |
| 4090 | QLoRA with full-length transcripts | QLoRA with full-length transcripts |
| Check first | MLX support for the newest version | MLX support and license terms |

What to measure for each model, both before and after fine-tuning:

1. Accuracy per field: intent, outcome, disposition code, sentiment
2. Summary and next-step quality, scored against a rubric
3. Valid JSON rate
4. Accuracy on held-out call types the model never saw in training
5. Accuracy on long calls versus short calls
6. Training time and peak memory on the Mac and on the 4090
7. Serving cost per 1,000 calls and p95 latency
8. Gap to Gemini on all of the above

Optional: LFM3 1.7B as an ultra-cheap third point.

## Metrics

- Intent and outcome accuracy, measured per field
- Summary quality against a rubric
- Valid JSON rate
- Cost per 1,000 calls and latency

## Timeline

- Now to Christmas: pick the call types, build the eval script, set up the 4090, generate data
- Sabbatical weeks 1 to 2: baselines
- Weeks 3 to 4: fine-tune, read the failures, fix the data, repeat
- Weeks 5 to 6: final benchmark, write-up, public repo and post

## Target headline

The small model reaches at least 95% of frontier accuracy at 1/10th the cost per call or less.

## Business angle

GECX bills post-call analysis (CX Insights) separately from the agent session. A cheap, accurate post-call model is a cost-reduction offer for Miratech clients. Confirm current rates with Google contacts.
