**What ran:** Rescored Run 0 / Run B winner / Run C Q8_0 & Q4_K_M with C2-full (said() + all constraint fields).
**Headline:** See before/after table; conclusion on whether invented-detail is real (>2%) or a scoring artefact.
**Caveat:** Run C has test_iid only (no novel preds on disk). Naive amount-only = before; C2-full = after.


## Self-test / injection

- Gold C2-full invented share: **0%** on val / test_iid / test_novel (see `c2_selftest.md`).
- Injected fake payer into 5 gold summaries: **5/5** flagged (PASS).

## Before / after rates

| Model / split | Before (amount-only naive) | After (C2-full) | By field (C2-full) |
|---|---:|---:|---|
| run0_baseline_test_iid | 4.89% (9/184) | 0.00% (0/184) | {} |
| run0_baseline_test_novel | 2.93% (6/205) | 0.00% (0/205) | {} |
| runB_winner_test_iid | 5.98% (11/184) | 0.00% (0/184) | {} |
| runB_winner_test_novel | 5.85% (12/205) | 0.00% (0/205) | {} |
| runC_q8_0_test_iid | 5.98% (11/184) | 0.00% (0/184) | {} |
| runC_q4_k_m_test_iid | 7.07% (13/184) | 0.00% (0/184) | {} |

## Missing prediction files

- `runC_q8_0_test_novel_preds.jsonl` — not present; Run C novel not rescored.
- `runC_q4_k_m_test_novel_preds.jsonl` — not present; Run C novel not rescored.

## Example invented details (up to 10)

None remaining after C2-full.

## Conclusion

Invented-detail looks like a **scoring artefact or minor residual** (winner peak share 0.00% ≤ 2% under C2-full).
