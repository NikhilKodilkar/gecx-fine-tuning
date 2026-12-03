**What:** Phase 3 — three seeds (3407, 4242, 7777) with winner config (lr 2e-4, 3 epochs).  
**Headline:** test_iid next_step acc 0.9203±0.0191; test_iid outcome acc 0.9674±0.0054.  
**Caveat:** Seed **4242 was selected on val-64**; quote the **3-seed mean**, not 4242 alone.

# Seeds and confidence intervals — Phase 3

## Setup

| Item | Value |
|---|---|
| Config | lr `2e-4`, 3 epochs, same LoRA as Run B winner |
| Seeds | 3407, 4242, 7777 |
| Selection | 4242 chosen on val-64 combo (outcome+next_step macro-F1) |
| Quote | **3-seed mean ± std** on held-out tests |

## test_iid

| Field | seed3407 acc / F1 | seed4242 acc / F1 | seed7777 acc / F1 | mean±std acc | mean±std F1 |
|---|---|---|---|---|---|
| intent | 1.0000 / 1.0000 | 0.9946 / 0.9937 | 1.0000 / 1.0000 | 0.9982±0.0031 | 0.9979±0.0036 |
| outcome | 0.9728 / 0.9824 | 0.9674 / 0.9780 | 0.9620 / 0.9559 | 0.9674±0.0054 | 0.9721±0.0142 |
| next_step | 0.9185 / 0.7732 | 0.9022 / 0.7859 | 0.9402 / 0.8175 | 0.9203±0.0191 | 0.7922±0.0228 |
| sentiment | 0.7500 / 0.7681 | 0.7500 / 0.7618 | 0.7500 / 0.7674 | 0.7500±0.0000 | 0.7658±0.0035 |

### Shipped seed 4242 bootstrap 95% (for reference) — test_iid

| Field | accuracy CI | macro-F1 CI |
|---|---|---|
| intent | [0.9837, 1.0000] | [0.9790, 1.0000] |
| outcome | [0.9402, 0.9891] | [0.9584, 0.9942] |
| next_step | [0.8587, 0.9402] | [0.7119, 0.8853] |
| sentiment | [0.6793, 0.8098] | [0.6990, 0.8181] |

## test_novel

| Field | seed3407 acc / F1 | seed4242 acc / F1 | seed7777 acc / F1 | mean±std acc | mean±std F1 |
|---|---|---|---|---|---|
| intent | 0.9317 / 0.9343 | 0.9610 / 0.9627 | 0.9707 / 0.9720 | 0.9545±0.0203 | 0.9563±0.0196 |
| outcome | 0.9756 / 0.9797 | 0.9805 / 0.9851 | 0.9854 / 0.9883 | 0.9805±0.0049 | 0.9844±0.0043 |
| next_step | 0.8732 / 0.6814 | 0.9220 / 0.7545 | 0.8927 / 0.7811 | 0.8960±0.0246 | 0.7390±0.0516 |
| sentiment | 0.7756 / 0.7698 | 0.8000 / 0.7992 | 0.7902 / 0.7872 | 0.7886±0.0123 | 0.7854±0.0148 |

### Shipped seed 4242 bootstrap 95% (for reference) — test_novel

| Field | accuracy CI | macro-F1 CI |
|---|---|---|
| intent | [0.9317, 0.9854] | [0.9368, 0.9848] |
| outcome | [0.9610, 0.9951] | [0.9686, 0.9969] |
| next_step | [0.8829, 0.9561] | [0.6700, 0.8454] |
| sentiment | [0.7463, 0.8537] | [0.7418, 0.8487] |

## Note on selection

Seed **4242** was the Run B winner on the val-64 selection metric. For publication, prefer the **three-seed mean ± sample std** above; do not treat 4242 alone as an unbiased estimate of the recipe.

## Artifacts

| Seed | split | score path |
|---|---|---|
| 3407 | test_iid | `/mnt/d/projects/gecx-optimizer/reports/pub/scores/runB_seed3407_test_iid_score.json` |
| 4242 | test_iid | `/mnt/d/projects/gecx-optimizer/reports/pub/scores/runB_seed4242_test_iid_score.json` |
| 7777 | test_iid | `/mnt/d/projects/gecx-optimizer/reports/pub/scores/runB_seed7777_test_iid_score.json` |
| 3407 | test_novel | `/mnt/d/projects/gecx-optimizer/reports/pub/scores/runB_seed3407_test_novel_score.json` |
| 4242 | test_novel | `/mnt/d/projects/gecx-optimizer/reports/pub/scores/runB_seed4242_test_novel_score.json` |
| 7777 | test_novel | `/mnt/d/projects/gecx-optimizer/reports/pub/scores/runB_seed7777_test_novel_score.json` |
