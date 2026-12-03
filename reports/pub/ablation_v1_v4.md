**What:** Phase 4 ablation — same winner config × 3 seeds trained on v1 labels (intersection train n=1151) vs v4.2 labels; scored on v4.2 test labels.  
**Headline:** test_iid next_step acc v4 0.9203±0.0191 vs v1 0.4801±0.0251.  
**Caveat:** Shared fields only; v1 prompt omits `next_step_clear`. 151 v4.2 train IDs absent from stable_1782 were dropped for v1.

# Data-cleaning ablation (v1 vs v4) — Phase 4

## Data

| Split | v4.2 count | intersection with stable_1782 | written |
|---|---:|---:|---:|
| train | 1302 | 1151 | 1151 |
| val | 192 | 167 | 167 |

v1 labels from `reports/gecx_stable_1782.jsonl` `expected_output` (original next_step / sentiment / summary; no `next_step_clear`). Transcripts taken from v4.2 SFT rows for matched IDs.

## test_iid — mean ± std over seeds

| Field | v4 mean±std acc | v4 F1 | v1 mean±std acc | v1 F1 | Δacc (v4−v1) |
|---|---|---|---|---|---|
| intent | 0.9982±0.0031 | 0.9979±0.0036 | 0.9909±0.0032 | 0.9894±0.0037 | 0.0073 |
| outcome | 0.9674±0.0054 | 0.9721±0.0142 | 0.9601±0.0063 | 0.9490±0.0288 | 0.0073 |
| next_step | 0.9203±0.0191 | 0.7922±0.0228 | 0.4801±0.0251 | 0.5289±0.0473 | 0.4402 |
| sentiment | 0.7500±0.0000 | 0.7658±0.0035 | 0.6939±0.0309 | 0.6937±0.0348 | 0.0561 |

| Extra | v4 mean±std | v1 mean±std |
|---|---|---|
| share `clarify_with_patient` | 0.0199±0.0063 | 0.4801±0.0332 |
| C2-full invented rate | 0.0236±0.0408 | 0.0743±0.0062 |

## test_novel — mean ± std over seeds

| Field | v4 mean±std acc | v4 F1 | v1 mean±std acc | v1 F1 | Δacc (v4−v1) |
|---|---|---|---|---|---|
| intent | 0.9545±0.0203 | 0.9563±0.0196 | 0.9659±0.0212 | 0.9671±0.0205 | -0.0114 |
| outcome | 0.9805±0.0049 | 0.9844±0.0043 | 0.9821±0.0028 | 0.9838±0.0031 | -0.0016 |
| next_step | 0.8960±0.0246 | 0.7390±0.0516 | 0.4797±0.0488 | 0.3047±0.0304 | 0.4163 |
| sentiment | 0.7886±0.0123 | 0.7854±0.0148 | 0.7040±0.0618 | 0.7095±0.0580 | 0.0846 |

| Extra | v4 mean±std | v1 mean±std |
|---|---|---|
| share `clarify_with_patient` | 0.0244±0.0049 | 0.4325±0.0707 |
| C2-full invented rate | 0.0228±0.0394 | 0.0634±0.0049 |

## Example disagreements (seed 4242, test_iid)

### HC-0103 (diff on next_step, sentiment)

| | next_step | outcome | sentiment |
|---|---|---|---|
| gold (v4.2) | patient_to_call_back_with_info | patient_action_required | positive |
| v4 model | patient_to_call_back_with_info | patient_action_required | positive |
| v1 model | clarify_with_patient | patient_action_required | neutral |

### HC-0128 (diff on sentiment)

| | next_step | outcome | sentiment |
|---|---|---|---|
| gold (v4.2) | none | resolved | neutral |
| v4 model | none | resolved | positive |
| v1 model | none | resolved | neutral |

### HC-0144 (diff on sentiment)

| | next_step | outcome | sentiment |
|---|---|---|---|
| gold (v4.2) | send_appointment_confirmation | resolved | positive |
| v4 model | none | resolved | positive |
| v1 model | none | resolved | neutral |

### HC-0180 (diff on sentiment)

| | next_step | outcome | sentiment |
|---|---|---|---|
| gold (v4.2) | call_patient_when_slot_opens | callback_needed | positive |
| v4 model | call_patient_when_slot_opens | callback_needed | positive |
| v1 model | call_patient_when_slot_opens | callback_needed | neutral |

### HC-0206 (diff on next_step)

| | next_step | outcome | sentiment |
|---|---|---|---|
| gold (v4.2) | patient_to_call_back_with_info | patient_action_required | positive |
| v4 model | patient_to_call_back_with_info | patient_action_required | positive |
| v1 model | clarify_with_patient | patient_action_required | positive |

## Paired bootstrap (accuracy Δ = v4 − v1)

Positive Δ means v4 wins. Significant if the 95% CI excludes 0. Also compare each v1 seed against the shipped v4 winner (seed 4242).

### test_iid — per-seed v4 vs v1

| Seed | Field | Δacc | 95% CI | sig? | n |
|---:|---|---:|---|---|---:|
| 3407 | next_step | 0.4239 | [0.3533, 0.5000] | True | 184 |
| 3407 | outcome | 0.0163 | [0.0000, 0.0380] | False | 184 |
| 4242 | next_step | 0.4511 | [0.3750, 0.5326] | True | 184 |
| 4242 | outcome | 0.0000 | [-0.0163, 0.0163] | False | 184 |
| 7777 | next_step | 0.4457 | [0.3696, 0.5217] | True | 184 |
| 7777 | outcome | 0.0054 | [-0.0163, 0.0326] | False | 184 |

### test_iid — each v1 seed vs v4 winner (4242)

| v1 seed | Field | Δacc (winner−v1) | 95% CI | sig? | n |
|---:|---|---:|---|---|---:|
| 3407 | next_step | 0.4076 | [0.3370, 0.4837] | True | 184 |
| 3407 | outcome | 0.0109 | [0.0000, 0.0272] | False | 184 |
| 4242 | next_step | 0.4511 | [0.3750, 0.5326] | True | 184 |
| 4242 | outcome | 0.0000 | [-0.0163, 0.0163] | False | 184 |
| 7777 | next_step | 0.4076 | [0.3315, 0.4837] | True | 184 |
| 7777 | outcome | 0.0109 | [-0.0109, 0.0326] | False | 184 |

### test_novel — per-seed v4 vs v1

| Seed | Field | Δacc | 95% CI | sig? | n |
|---:|---|---:|---|---|---:|
| 3407 | next_step | 0.3463 | [0.2732, 0.4244] | True | 205 |
| 3407 | outcome | -0.0049 | [-0.0244, 0.0098] | False | 205 |
| 4242 | next_step | 0.4927 | [0.4244, 0.5610] | True | 205 |
| 4242 | outcome | -0.0049 | [-0.0244, 0.0195] | False | 205 |
| 7777 | next_step | 0.4098 | [0.3415, 0.4829] | True | 205 |
| 7777 | outcome | 0.0049 | [0.0000, 0.0146] | False | 205 |

### test_novel — each v1 seed vs v4 winner (4242)

| v1 seed | Field | Δacc (winner−v1) | 95% CI | sig? | n |
|---:|---|---:|---|---|---:|
| 3407 | next_step | 0.3951 | [0.3317, 0.4634] | True | 205 |
| 3407 | outcome | 0.0000 | [-0.0195, 0.0244] | False | 205 |
| 4242 | next_step | 0.4927 | [0.4244, 0.5610] | True | 205 |
| 4242 | outcome | -0.0049 | [-0.0244, 0.0195] | False | 205 |
| 7777 | next_step | 0.4390 | [0.3707, 0.5122] | True | 205 |
| 7777 | outcome | 0.0000 | [-0.0195, 0.0195] | False | 205 |

Paired JSON: `reports/pub/scores/ablation_v1_v4_paired.json`.
