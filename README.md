# 165× Cheaper, Same Accuracy: Fine-Tuning Qwen3.5-4B for Private Post-Call Analysis

Synthetic data generation, label-auditing pipeline, LoRA training scripts, and evaluation harness for the paper "165× Cheaper, Same Accuracy: A Small Self-Hosted Model for Private Post-Call Analysis" (Nikhil Kodilkar, December 2026).

## Key Results

A fine-tuned Qwen3.5-4B model running locally on a single RTX 4090 GPU matches Google Gemini models on structured healthcare contact-centre post-call extraction while keeping all transcript data on-premises:

| Metric | Fine-Tuned Qwen3.5-4B (`Q8_0`) | Gemini Flash-Lite | Gemini Flash | Gemini Pro |
| --- | --- | --- | --- | --- |
| Familiar Calls (`test_iid`, n=184) | Matches all three Gemini models on `outcome`, `next_step`, `intent`, and `disposition_code` (after Holm correction) | Baseline | Baseline | Baseline |
| New Call Types (`test_novel`, n=205) | Matches Flash-Lite; outperforms Flash on 1 setting (+10 pts) | Baseline | Baseline | Not evaluated |
| Parseable JSON Rate | 100% (389 / 389) | 97.8%–100% | 64.9%–100% | 100% |
| Cost per 1,000 Calls | $0.093 (rented GPU) / $0.061 (owned GPU) | $0.92 | $1.89 | $15.49 |
| Median Latency / Call | 0.98 s | 0.78 s | 2.50 s | 7.90 s |

Data quality over model scale: Auditing and fixing noisy synthetic labels (v1 → v4.2) raised `next_step` accuracy on familiar calls from 48.0% to 92.0% (see ablation) using the exact same base model and hyperparameters.

Zero-shot schema generalization: On held-out prior-authorisation calls (`test_novel`), the model achieved 95% accuracy (56/59) on `submit_prior_auth`, a next-step label never seen in training.

## Repository Structure

### Dataset (v4.2)

All transcripts, patient names, clinicians, clinics, and payers are 100% synthetic; no real patient or contact-centre data was used.

- Total accepted calls (v4.2): 1,941 clean calls (+ 384 quarantined calls excluded from training/eval).
- Splits used in the paper (1,883 calls):
  - `data/sft/train.jsonl` — 1,302 calls
  - `data/sft/val.jsonl` — 192 calls
  - `data/sft/test_iid.jsonl` — 184 calls (familiar call families)
  - `data/sft/test_novel.jsonl` — 205 calls (held-out prior-authorisation calls, including 59 `submit_prior_auth` targets)

Each transcript is mapped to an 8-field JSON record: `intent`, `secondary_intents`, `outcome`, `next_step`, `next_step_clear`, `sentiment`, `disposition_code`, and `summary`.

## Quickstart

### 1. Synthetic Data & Audit Pipeline (Node.js 20+)

Run tests, generate a 20-call dry run, or execute the full generation + QA pipeline:

```powershell
npm install
Copy-Item .env.example .env
npm test
npm run sample
npm run dry-run
npm run run
npm run qa
```

### 2. Fine-Tuning Qwen3.5-4B (Python / Unsloth)

The model uses BF16 LoRA (`r=16`, `alpha=32`, 32.5M trainable parameters / 0.71% of the 4.57B model) targeting both attention and Gated DeltaNet layers (`q/k/v/o_proj`, `in_proj_qkv`, `in_proj_z`, `in_proj_a`, `in_proj_b`, `out_proj`, `gate/up/down_proj`):

```powershell
python train/train_unsloth.py --config train/default_run_config.json
python train/run_b_train.py --lr 1e-4 --seed 3407 --epochs 3 --run-name lr1e-4_seed3407
```

### 3. Evaluation

Score predictions and run paired bootstrap / exact McNemar significance tests with Holm correction:

```powershell
python eval/score.py --gold data/sft/test_iid.jsonl --pred predictions.jsonl --stable reports/gecx_stable_v4_2.jsonl --train-sft data/sft/train.jsonl
python eval/paired_bootstrap.py --gold data/sft/test_iid.jsonl --pred-a reports/runB_winner_test_iid_preds.jsonl --pred-b reports/run0_baseline_test_iid_preds.jsonl --field next_step --metric accuracy
python scripts/significance_q8_vs_gemini.py
```

## Citation

If you use the code, dataset, or fine-tuned weights, please cite:

```bibtex
% BibTeX not provided
```

## License

- Code & Model Weights (Qwen3.5-4B LoRA adapter and merged `Q8_0` GGUF): Apache-2.0
- Synthetic Dataset (`data/sft/` and `reports/`): CC BY 4.0
