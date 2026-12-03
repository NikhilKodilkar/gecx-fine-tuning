# Q8_0 vs parent bf16 — per-field agreement

**What:** Q8_0 GGUF preds vs bf16 winner preds on both test splits.  
**Headline:** Near-perfect agreement (iid next_step 183/184; novel intent/disp 204/205).  
**Caveat:** Parent is seed4242 winner, not a mean of 3 seeds.

## Parent seed naming

| Item | Value | Source |
|---|---|---|
| Parent adapter | `final_lr2e-4_seed4242` | `reports/runC_exports.json` |
| Seed | **4242** | same + `seeds_ci.md` |
| Selection | val-64 combo (outcome + next_step macro-F1) | `reports/pub/seeds_ci.md` |
| Export method | Unsloth `q8_0` from that adapter | `reports/runC_exports.json` |
| Ship GGUF | `Qwen3.5-4B.Q8_0.gguf` | Run C export dir |

## Agreement rates

Machine-readable: `reports/pub/q8_vs_bf16_parent_agreement.json`.

### test_iid (n=184 paired)

| Field | Agree / n | Rate |
|---|---:|---:|
| intent | 184 / 184 | 1.000 |
| outcome | 184 / 184 | 1.000 |
| next_step | 183 / 184 | 0.995 |
| sentiment | 180 / 184 | 0.978 |
| disposition_code | 184 / 184 | 1.000 |
| next_step_clear | 183 / 184 | 0.995 |

Preds: `reports/runB_winner_test_iid_preds.jsonl` vs `reports/runC_q8_0_test_iid_preds.jsonl`.

### test_novel (n=205 paired)

| Field | Agree / n | Rate |
|---|---:|---:|
| intent | 204 / 205 | 0.995 |
| outcome | 205 / 205 | 1.000 |
| next_step | 205 / 205 | 1.000 |
| sentiment | 205 / 205 | 1.000 |
| disposition_code | 204 / 205 | 0.995 |
| next_step_clear | 205 / 205 | 1.000 |

Preds: `reports/runB_winner_test_novel_preds.jsonl` vs `reports/runC_q8_0_test_novel_preds.jsonl`.
