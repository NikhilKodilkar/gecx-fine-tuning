# next_step_clear filter confirmation

**What:** Gold `next_step_clear=true` counts per split; significance `next_step_clear_only` filters on gold.
**Headline:** test_novel 205/205 clear; test_iid 180/184.
**Caveat:** Filter applied in `scripts/significance_q8_vs_gemini.py` `align_field(..., clear_only=True)`.

## Gold counts

| Split | n | next_step_clear=true | false |
|---|---:|---:|---:|
| train | 1302 | 1253 | 49 |
| val | 192 | 186 | 6 |
| test_iid | 184 | 180 | 4 |
| test_novel | 205 | 205 | 0 |

## Filter in scoring / significance

- Field key `next_step_clear_only` maps to score field `next_step` with `clear_only=True`.
- Rows with gold `next_step_clear` false are skipped before accuracy / F1 / McNemar.
- test_novel: clear-only n equals full next_step n (205) because all gold are clear.
- test_iid: clear-only n = 180 (excludes 4 unclear).

## Q8 parent (bf16) note

- Q8_0 GGUF exported from bf16 winner **seed4242** (`final_lr2e-4_seed4242`), selected on val-64 combo (outcome+next_step macro-F1). See `reports/runC_exports.json`, `reports/pub/seeds_ci.md`, `reports/pub/q8_vs_bf16_parent_agreement.json`.
