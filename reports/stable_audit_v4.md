# Stable audit v4

Date: 2026-11-25
Stable records: 1935 (from v3 2023)

| Check | v3 | v4 | Target |
|---|---|---|---|
| Records | 2023 | 1935 | — |
| Scenario vs label mismatches | 0 | **0** | 0 |
| next_step_clear=false share | 3.3% | **3.2%** (61) | ≤12% |
| D10 removals from stable | — | **98** | listed |
| D10 low-confidence (left in stable) | — | **0** | Nikhil |
| REVIEW still quarantined | 4 | **0** | 0 |
| Quarantine drops other than D10 | — | **0** | 0 (R1 reversed) |
| Held-out in train | 0 | **0** | 0 |
| Template multi-split (incl. pre-existing) | 40 | 38 | note |
| SFT-eligible quarantined | 0 | **0** | 0 |

## Promotions
- REVIEW: HC-1650, HC-2006, HC-2030, HC-2479
- R1: HC-1512, HC-1514, HC-1739, HC-1762, HC-1510, HC-0781
- SYNC intents → insurance: HC-0520, HC-3071, HC-3085, HC-3090

## D10 removals (moved to quarantine)
- HC-0008
- HC-0052
- HC-0054
- HC-0055
- HC-0058
- HC-0059
- HC-0073
- HC-0074
- HC-0076
- HC-0081
- HC-0104
- HC-0107
- HC-0116
- HC-0207
- HC-0209
- HC-0213
- HC-0290
- HC-0312
- HC-0313
- HC-0315
- HC-0338
- HC-0340
- HC-0345
- HC-0372
- HC-0375
- HC-0376
- HC-0377
- HC-0381
- HC-0382
- HC-0435
- HC-0436
- HC-0437
- HC-0443
- HC-0448
- HC-0449
- HC-0452
- HC-0453
- HC-0456
- HC-0460
- HC-0463
- HC-0464
- HC-0466
- HC-0467
- HC-0469
- HC-0471
- HC-0473
- HC-0474
- HC-0477
- HC-0487
- HC-2485
- HC-2549
- HC-2600
- HC-2623
- HC-2700
- HC-2718
- HC-2726
- HC-2747
- HC-2771
- HC-2776
- HC-2780
- HC-2782
- HC-2785
- HC-2786
- HC-2787
- HC-2797
- HC-2814
- HC-2861
- HC-2921
- HC-2922
- HC-2926
- HC-2927
- HC-2933
- HC-2935
- HC-2936
- HC-2944
- HC-2946
- HC-2962
- HC-2999
- HC-3001
- HC-3002
- HC-3004
- HC-3005
- HC-3007
- HC-3008
- HC-3011
- HC-3014
- HC-3017
- HC-3019
- HC-3024
- HC-3027
- HC-3028
- HC-3029
- HC-3030
- HC-3037
- HC-3047
- HC-3048
- HC-3050
- HC-3063

## D10 low-confidence (still in stable — Nikhil)
_none_

## Non-D10 quarantine drops (should be 0 after R1)
_none_

## Code confirmed
- SFT export guard: `assertNoQuarantine` in `gen/split.ts`
- Validator asks-for-detail judge: `clarifyAsksForDetail` in `gen/validate.ts`
- Generator name pools: `AGENT_FIRST_NAMES` / caller pools in `gen/generate_calls.ts`
- Label guide R1 added in `prompts/label_guide_v3.md`
