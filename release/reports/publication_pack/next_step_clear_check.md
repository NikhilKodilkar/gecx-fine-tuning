# next_step_clear filter check

**Date:** 2026-11-29

## Gold counts (`next_step_clear=true`)

| Split | n | next_step_clear=true | false |
|---|---:|---:|---:|
| train | 1302 | 1253 | 49 |
| val | 192 | 186 | 6 |
| test_iid | 184 | 180 | 4 |
| test_novel | 205 | **205** | 0 |

Source: `data/sft/{split}.jsonl` via `gold_from_example`.

## Filter in scoring / significance

`scripts/significance_q8_vs_gemini.py` field `next_step_clear_only`:

- Scores the **`next_step`** label
- Keeps only gold rows where `bool(gold.get("next_step_clear"))` is true
- Applied in both `align_field(..., clear_only=True)` and `pick_best_gemini`

On **test_novel**, clear=true for all 205 examples, so `next_step` and `next_step_clear_only` rows are identical (n_paired=205).

On **test_iid**, clear subset is n=180 (4 excluded).
