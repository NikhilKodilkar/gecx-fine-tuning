# Q8_0 parent bf16 seed

**Parent:** `final_lr2e-4_seed4242` (merged bf16 winner)  
**Chosen how:** seed **4242** selected on **val-64** combo metric (outcome + next_step macro-F1) among seeds 3407 / 4242 / 7777 — see `reports/pub/seeds_ci.md`.  
**Export:** Unsloth Q8_0 from that adapter (`reports/runC_exports.json`, started 2026-11-28); GGUF `Qwen3.5-4B.Q8_0.gguf`.

## Per-field agreement: bf16 winner vs Q8_0

Preds: `reports/runB_winner_{split}_preds.jsonl` vs `reports/runC_q8_0_{split}_preds.jsonl`.  
Machine-readable: `reports/pub/q8_vs_bf16_parent_agreement.json`.

### test_iid (n=184)

| Field | Agree / n | Rate |
|---|---:|---:|
| intent | 184 / 184 | 1.000 |
| outcome | 184 / 184 | 1.000 |
| next_step | 183 / 184 | 0.995 |
| sentiment | 180 / 184 | 0.978 |
| disposition_code | 184 / 184 | 1.000 |
| next_step_clear | 183 / 184 | 0.995 |

### test_novel (n=205)

| Field | Agree / n | Rate |
|---|---:|---:|
| intent | 204 / 205 | 0.995 |
| outcome | 205 / 205 | 1.000 |
| next_step | 205 / 205 | 1.000 |
| sentiment | 205 / 205 | 1.000 |
| disposition_code | 204 / 205 | 0.995 |
| next_step_clear | 205 / 205 | 1.000 |
