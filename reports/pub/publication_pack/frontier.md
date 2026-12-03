**What:** Phase 1 Gemini frontier baselines on test_iid (184) + test_novel (205). **Headline:** test_iid: best Gemini next_step=0.9054 (gemini-3.7-flash / zero_shot_thinking_default); test_novel: best Gemini next_step=0.9474 (gemini-3.7-flash / zero_shot_thinking_default). bf16 winner next_step iid=0.9022; Q8_0 iid=0.9076. **Caveat:** Second provider skipped (Nikhil has not chosen); Q8_0 novel preds not on disk.

# Frontier baselines — Phase 1 (Gemini)

**Status:** Gemini settings scored below. Second provider: **SKIP** (not chosen yet).
**Evaluation only** — Gemini outputs must never be used for training / few-shot pools / prompt tuning.

## Models

| Role | Model ID |
|---|---|
| Fast / cheap | `gemini-3.5-flash-lite` |
| Flagship | `gemini-3.7-flash` (JSON MIME) |

Settings: `zero_shot` (thinking minimal/LOW), `few_shot` (5 fixed train IDs),
`structured` (API `responseMimeType`+`responseSchema`),
`zero_shot_thinking_default` (API default thinking).

## test_iid

| System | next_step acc [95% CI] | next_step macro-F1 | outcome acc | intent acc | invalid | C2-full |
|---|---|---|---|---|---|---|
| Run 0 (base) | 0.6033 [0.527,0.674] | 0.4612 [0.371,0.552] | 0.8261 [0.766,0.880] | 0.9457 [0.913,0.978] | 0.00% (0/184) | 0.00% (0/184) |
| bf16 winner seed4242 | 0.9022 [0.859,0.940] | 0.7859 [0.712,0.885] | 0.9674 [0.940,0.989] | 0.9946 [0.984,1.000] | 0.00% (0/184) | 0.00% (0/184) |
| Q8_0 | 0.9076 [0.864,0.946] | 0.7907 [0.715,0.893] | 0.9674 [0.940,0.989] | 0.9946 [0.984,1.000] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.5-flash-lite` / zero_shot | 0.8889 [0.844,0.933] | 0.7191 [0.658,0.855] | 0.9667 [0.939,0.989] | 0.9778 [0.956,0.994] | 2.17% (4/184) | 0.00% (0/180) |
| `gemini-3.5-flash-lite` / few_shot | 0.8967 [0.853,0.940] | 0.6979 [0.649,0.822] | 0.9728 [0.946,0.995] | 0.9783 [0.957,0.995] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.5-flash-lite` / structured | 0.8859 [0.842,0.929] | 0.7074 [0.628,0.836] | 0.9620 [0.929,0.984] | 0.9783 [0.957,0.995] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.5-flash-lite` / zero_shot_thinking_default | 0.8913 [0.848,0.935] | 0.7199 [0.661,0.840] | 0.9674 [0.940,0.989] | 0.9783 [0.957,0.995] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.7-flash` / zero_shot | 0.8804 [0.832,0.924] | 0.7096 [0.648,0.837] | 0.9620 [0.929,0.984] | 0.9783 [0.957,0.995] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.7-flash` / few_shot | 0.8533 [0.799,0.902] | 0.6512 [0.574,0.777] | 0.9728 [0.946,0.995] | 0.9891 [0.973,1.000] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.7-flash` / structured | 0.8859 [0.837,0.929] | 0.7229 [0.668,0.850] | 0.9783 [0.957,0.995] | 0.9891 [0.973,1.000] | 0.00% (0/184) | 0.00% (0/184) |
| `gemini-3.7-flash` / zero_shot_thinking_default | 0.9054 [0.858,0.946] | 0.7430 [0.686,0.885] | 0.9865 [0.966,1.000] | 0.9865 [0.966,1.000] | 19.57% (36/184) | 0.00% (0/148) |

## test_novel

| System | next_step acc [95% CI] | next_step macro-F1 | outcome acc | intent acc | invalid | C2-full |
|---|---|---|---|---|---|---|
| Run 0 (base) | 0.4000 [0.332,0.468] | 0.3364 [0.255,0.410] | 0.8293 [0.776,0.878] | 0.7561 [0.702,0.824] | 0.00% (0/205) | 0.00% (0/205) |
| bf16 winner seed4242 | 0.9220 [0.883,0.956] | 0.7545 [0.670,0.845] | 0.9805 [0.961,0.995] | 0.9610 [0.932,0.985] | 0.00% (0/205) | 0.00% (0/205) |
| Q8_0 | — | — | — | — | — | — |
| `gemini-3.5-flash-lite` / zero_shot | 0.9257 [0.886,0.960] | 0.8462 [0.727,0.923] | 0.9653 [0.941,0.985] | 0.7673 [0.713,0.827] | 1.46% (3/205) | 0.00% (0/202) |
| `gemini-3.5-flash-lite` / few_shot | 0.9317 [0.898,0.966] | 0.8332 [0.690,0.906] | 0.9659 [0.937,0.990] | 0.7756 [0.722,0.834] | 0.00% (0/205) | 0.00% (0/205) |
| `gemini-3.5-flash-lite` / structured | 0.9220 [0.883,0.956] | 0.8227 [0.711,0.899] | 0.9659 [0.937,0.985] | 0.7805 [0.727,0.839] | 0.00% (0/205) | 0.00% (0/205) |
| `gemini-3.5-flash-lite` / zero_shot_thinking_default | 0.9122 [0.873,0.946] | 0.7812 [0.674,0.904] | 0.9659 [0.942,0.990] | 0.7756 [0.722,0.834] | 0.00% (0/205) | 0.00% (0/205) |
| `gemini-3.7-flash` / zero_shot | 0.8732 [0.829,0.917] | 0.7707 [0.668,0.896] | 0.9756 [0.951,0.995] | 0.7902 [0.732,0.844] | 0.00% (0/205) | 0.00% (0/205) |
| `gemini-3.7-flash` / few_shot | 0.8195 [0.766,0.873] | 0.7476 [0.642,0.875] | 0.9805 [0.956,0.995] | 0.8146 [0.766,0.863] | 0.00% (0/205) | 0.00% (0/205) |
| `gemini-3.7-flash` / structured | 0.8824 [0.838,0.926] | 0.7533 [0.652,0.892] | 0.9706 [0.941,0.990] | 0.8137 [0.760,0.868] | 0.49% (1/205) | 0.00% (0/204) |
| `gemini-3.7-flash` / zero_shot_thinking_default | 0.9474 [0.902,0.985] | 0.9322 [0.843,0.988] | 1.0000 [1.000,1.000] | 0.8271 [0.759,0.887] | 35.12% (72/205) | 0.00% (0/133) |

## Paired tests vs Q8_0 (test_iid only)

Paired bootstrap of accuracy difference (Gemini − Q8_0); significant if 95% CI excludes 0. Claim language follows master-plan §8 (±3 pts + n.s. → matches).

| Gemini setting | next_step Δ [lo,hi] | sig? | claim |
|---|---|---|---|
| `gemini-3.5-flash-lite` / zero_shot | -0.0167 [-0.0722,0.0389] | False | matches Q8_0 on next_step (Δ=-0.0167, n.s.) |
| `gemini-3.5-flash-lite` / few_shot | -0.0109 [-0.0652,0.0435] | False | matches Q8_0 on next_step (Δ=-0.0109, n.s.) |
| `gemini-3.5-flash-lite` / structured | -0.0217 [-0.0761,0.038] | False | matches Q8_0 on next_step (Δ=-0.0217, n.s.) |
| `gemini-3.5-flash-lite` / zero_shot_thinking_default | -0.0163 [-0.0761,0.0435] | False | matches Q8_0 on next_step (Δ=-0.0163, n.s.) |
| `gemini-3.7-flash` / zero_shot | -0.0272 [-0.0761,0.0217] | False | matches Q8_0 on next_step (Δ=-0.0272, n.s.) |
| `gemini-3.7-flash` / few_shot | -0.0543 [-0.1087,0.0] | False | vs Q8_0 next_step Δ=-0.0543 (n.s.) |
| `gemini-3.7-flash` / structured | -0.0217 [-0.0707,0.0272] | False | matches Q8_0 on next_step (Δ=-0.0217, n.s.) |
| `gemini-3.7-flash` / zero_shot_thinking_default | -0.0203 [-0.0743,0.0338] | False | matches Q8_0 on next_step (Δ=-0.0203, n.s.) |

## Tokens & latency (from run summaries)

| Model | setting | split | n_ok/n | prompt tok | cand tok | total tok | mean latency ms |
|---|---|---|---|---:|---:|---:|---:|
| `gemini-3.5-flash-lite` | zero_shot | test_iid | 180/184 | 347603 | 24226 | 371829 | 782.5944444444444 |
| `gemini-3.5-flash-lite` | zero_shot | test_novel | 202/205 | 400862 | 28034 | 428896 | 787.7425742574258 |
| `gemini-3.5-flash-lite` | few_shot | test_iid | 184/184 | 928039 | 29523 | 957562 | 839.1739130434783 |
| `gemini-3.5-flash-lite` | few_shot | test_novel | 205/205 | 1045652 | 33858 | 1079510 | 853.5463414634146 |
| `gemini-3.5-flash-lite` | structured | test_iid | 184/184 | 355063 | 26432 | 381495 | 874.8369565217391 |
| `gemini-3.5-flash-lite` | structured | test_novel | 205/205 | 407282 | 30132 | 437414 | 889.5560975609756 |
| `gemini-3.5-flash-lite` | zero_shot_thinking_default | test_iid | 184/184 | 355063 | 24949 | 380012 | 778.1467391304348 |
| `gemini-3.5-flash-lite` | zero_shot_thinking_default | test_novel | 205/205 | 407282 | 28472 | 435754 | 779.8780487804878 |
| `gemini-3.7-flash` | zero_shot | test_iid | 184/184 | 355063 | 21507 | 376570 | 3386.5815217391305 |
| `gemini-3.7-flash` | zero_shot | test_novel | 205/205 | 407282 | 24306 | 431588 | 2556.7512195121953 |
| `gemini-3.7-flash` | few_shot | test_iid | 184/184 | 928039 | 25938 | 953977 | 2705.2228260869565 |
| `gemini-3.7-flash` | few_shot | test_novel | 205/205 | 1045652 | 29975 | 1075627 | 2745.848780487805 |
| `gemini-3.7-flash` | structured | test_iid | 184/184 | 355063 | 21367 | 376430 | 2889.516304347826 |
| `gemini-3.7-flash` | structured | test_novel | 204/205 | 407282 | 23948 | 432134 | 3229.131707317073 |
| `gemini-3.7-flash` | zero_shot_thinking_default | test_iid | 148/184 | 355063 | 19158 | 469519 | 7121.614130434783 |
| `gemini-3.7-flash` | zero_shot_thinking_default | test_novel | 133/205 | 407282 | 20024 | 555241 | 7965.868292682927 |

**Logged token totals across completed Gemini summaries:** prompt=8507572, candidates=411849, total=9143558.
Cost $/1k calls deferred to Phase 2 (`cost_latency.md`) with dated pricing links.

## Second provider

**SKIP for now** — Nikhil has not chosen the second frontier provider.

## Pointers

| Artifact | Path |
|---|---|
| Cache | `reports/pub/cache/<model>/<split>/<id>__<setting>.json` |
| Preds | `reports/pub/preds/gemini_*_preds.jsonl` |
| Scores | `reports/pub/scores/gemini_*_score.json` |
| Few-shot IDs | `reports/pub/fewshot_ids.json` |
| Model IDs | `reports/pub/gemini_models.md` |

