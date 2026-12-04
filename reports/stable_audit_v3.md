# Stable audit v3

Date: 2026-11-25
Stable records: 2023 (1771 v2 + 252 promoted from quarantine)

| Check | v2 | v3 | Target |
|---|---|---|---|
| Records | 1771 | 2023 | — |
| C2 summary invented values | 0 | **0** | 0 |
| Scenario vs label mismatches | 774 next / 163 sent | **0** | 0 |
| next_step_clear present | 0% | **100.0%** | 100% |
| next_step_clear=false share | — | **3.3%** (66) | ≤12% |
| clarify_with_patient | 50 | 52 | 8–12% next gen |
| C1 ? warning (excl. allowlist) | 1 (HC-2780) | **0** | allowlist only |
| C1 allowlisted (HC-2780) | 1 | **1** | allowlist |
| Quarantined in stable file | — | **0** | 0 |
| Held-out sub_intent in train | — | **0** | 0 |
| NSC low-confidence | — | 79 | Nikhil review |

## Code / schema changes
- `expected_output.next_step_clear` required; label guide D8–D10
- Validator clarify gate: LLM asks-for-detail judge; `?` is soft warning only
- Blind-match / reblind prefer `expected_output` over scenario
- SFT export refuses `meta.quarantine` / `accepted=false`
- Generator (next run): name pools, clarify statement requests, ambiguous → `next_step_clear=false`

## C1 allowlist
- HC-2780 (statement-form clarify request)

## NSC low-confidence IDs
- HC-0433
- HC-0435
- HC-0436
- HC-0439
- HC-0440
- HC-0446
- HC-0448
- HC-0450
- HC-0455
- HC-0457
- HC-0459
- HC-0460
- HC-0467
- HC-0476
- HC-0485
- HC-0494
- HC-0929
- HC-0933
- HC-0937
- HC-0940
- HC-0946
- HC-0948
- HC-0950
- HC-0957
- HC-0958
- HC-0959
- HC-0960
- HC-0962
- HC-0969
- HC-0971
- HC-0972
- HC-0982
- HC-0985
- HC-0988
- HC-1424
- HC-1428
- HC-1429
- HC-1445
- HC-1447
- HC-1453
- HC-1463
- HC-1464
- HC-1466
- HC-1468
- HC-1469
- HC-1473
- HC-1919
- HC-1922
- HC-1924
- HC-1927
- HC-1928
- HC-1937
- HC-1938
- HC-1946
- HC-1949
- HC-1950
- HC-1953
- HC-1955
- HC-1960
- HC-1961
- HC-1963
- HC-1964
- HC-1966
- HC-1975
- HC-1978
- HC-2415
- HC-2425
- HC-2427
- HC-2428
- HC-2430
- HC-2442
- HC-2443
- HC-2451
- HC-2474
- HC-2530
- HC-2535
- HC-3001
- HC-3028
- HC-3062
