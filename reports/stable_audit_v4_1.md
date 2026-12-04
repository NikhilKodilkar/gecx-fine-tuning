# Stable audit v4.1

Date: 2026-11-25

## Dataset size (train + eval — not train-only)

| Split | Count |
|---|---|
| test_iid | 184 |
| test_novel | 205 |
| train | 1302 |
| unassigned_held_out | 58 |
| val | 192 |
| **Total stable** | **1941** |

| Check | v4 | v4.1 | Target |
|---|---|---|---|
| Stable records | 1935 | **1941** | — |
| Scenario mismatches | 0 | **0** | 0 |
| Held-out in train | 0 | **0** | 0 |
| next_step_clear=false | 3.2% | **3.1%** (61) | ≤12% |
| D10R restored | — | **9** | listed |
| D10R newly dropped | — | **3** | listed |
| D10R low-confidence (kept v4) | — | **0** | listed |

## D10R results

### Restored to stable
- HC-0054 → train
- HC-0058 → train
- HC-0073 → train
- HC-0104 → train
- HC-2485 → test_novel (matched template peer; original was unassigned_held_out)
- HC-2600 → train
- HC-2780 → train
- HC-2921 → val
- HC-2933 → train

### Newly moved to quarantine
- HC-3034
- HC-3038
- HC-0480

### Low-confidence (v4 decision kept)
_none_

### Re-judged but unchanged vs v4
- HC-0424
- HC-3053

## Label support by split

## Split: `train` (n=1302)

### intent

| Label | Count |
|---|---|
| `appointment_scheduling` | 491 |
| `referral` | 220 |
| `billing` | 206 |
| `prescription_refill` | 202 |
| `insurance` | 183 |

### outcome

| Label | Count |
|---|---|
| `callback_needed` | 576 |
| `patient_action_required` | 413 |
| `resolved` | 214 |
| `escalated` | 70 |
| `transferred` | 29 |

### next_step

| Label | Count |
|---|---|
| `patient_to_call_back_with_info` | 270 |
| `clinic_to_call_back` | 179 |
| `call_patient_when_slot_opens` | 171 |
| `none` | 95 |
| `follow_up_with_specialist_office` | 93 |
| `route_to_nurse` | 72 |
| `provider_review_required` | 70 |
| `patient_to_contact_insurer` | 65 |
| `patient_to_contact_other_party` | 52 |
| `clarify_with_patient` | 35 |
| `open_billing_dispute` | 35 |
| `send_appointment_confirmation` | 33 |
| `set_up_payment_plan` | 27 |
| `verify_coverage_with_payer` | 25 |
| `send_refill_to_pharmacy` | 23 |
| `update_insurance_on_file` | 21 |
| `send_itemized_statement` | 18 |
| `request_medical_records` | 16 |
| `resubmit_claim_to_insurance` | 2 |

### sentiment

| Label | Count |
|---|---|
| `neutral` | 496 |
| `positive` | 439 |
| `negative` | 367 |

### next_step_clear

| Label | Count |
|---|---|
| `true` | 1253 |
| `false` | 49 |

## Split: `val` (n=192)

### intent

| Label | Count |
|---|---|
| `appointment_scheduling` | 69 |
| `billing` | 35 |
| `referral` | 35 |
| `prescription_refill` | 28 |
| `insurance` | 25 |

### outcome

| Label | Count |
|---|---|
| `callback_needed` | 77 |
| `patient_action_required` | 62 |
| `resolved` | 36 |
| `escalated` | 10 |
| `transferred` | 7 |

### next_step

| Label | Count |
|---|---|
| `patient_to_call_back_with_info` | 33 |
| `call_patient_when_slot_opens` | 24 |
| `clinic_to_call_back` | 22 |
| `patient_to_contact_insurer` | 19 |
| `route_to_nurse` | 17 |
| `none` | 13 |
| `follow_up_with_specialist_office` | 11 |
| `provider_review_required` | 10 |
| `send_appointment_confirmation` | 6 |
| `send_itemized_statement` | 6 |
| `clarify_with_patient` | 5 |
| `patient_to_contact_other_party` | 5 |
| `request_medical_records` | 5 |
| `open_billing_dispute` | 4 |
| `set_up_payment_plan` | 4 |
| `send_refill_to_pharmacy` | 3 |
| `verify_coverage_with_payer` | 3 |
| `update_insurance_on_file` | 2 |

### sentiment

| Label | Count |
|---|---|
| `neutral` | 80 |
| `positive` | 65 |
| `negative` | 47 |

### next_step_clear

| Label | Count |
|---|---|
| `true` | 186 |
| `false` | 6 |

## Split: `test_iid` (n=184)

### intent

| Label | Count |
|---|---|
| `appointment_scheduling` | 66 |
| `billing` | 35 |
| `insurance` | 29 |
| `prescription_refill` | 28 |
| `referral` | 26 |

### outcome

| Label | Count |
|---|---|
| `callback_needed` | 73 |
| `patient_action_required` | 67 |
| `resolved` | 33 |
| `transferred` | 7 |
| `escalated` | 4 |

### next_step

| Label | Count |
|---|---|
| `patient_to_call_back_with_info` | 44 |
| `clinic_to_call_back` | 24 |
| `call_patient_when_slot_opens` | 22 |
| `none` | 17 |
| `route_to_nurse` | 14 |
| `patient_to_contact_insurer` | 10 |
| `send_itemized_statement` | 10 |
| `follow_up_with_specialist_office` | 9 |
| `patient_to_contact_other_party` | 8 |
| `provider_review_required` | 8 |
| `set_up_payment_plan` | 7 |
| `verify_coverage_with_payer` | 4 |
| `clarify_with_patient` | 3 |
| `open_billing_dispute` | 1 |
| `request_medical_records` | 1 |
| `send_appointment_confirmation` | 1 |
| `send_refill_to_pharmacy` | 1 |

### sentiment

| Label | Count |
|---|---|
| `neutral` | 81 |
| `positive` | 61 |
| `negative` | 42 |

### next_step_clear

| Label | Count |
|---|---|
| `true` | 180 |
| `false` | 4 |

## Split: `test_novel` (n=205)

### intent

| Label | Count |
|---|---|
| `billing` | 46 |
| `prescription_refill` | 45 |
| `appointment_scheduling` | 41 |
| `insurance` | 41 |
| `referral` | 32 |

### outcome

| Label | Count |
|---|---|
| `callback_needed` | 98 |
| `patient_action_required` | 67 |
| `escalated` | 30 |
| `resolved` | 10 |

### next_step

| Label | Count |
|---|---|
| `submit_prior_auth` | 59 |
| `patient_to_call_back_with_info` | 30 |
| `clinic_to_call_back` | 26 |
| `patient_to_contact_insurer` | 26 |
| `resubmit_claim_to_insurance` | 22 |
| `provider_review_required` | 21 |
| `clarify_with_patient` | 5 |
| `send_appointment_confirmation` | 5 |
| `none` | 4 |
| `open_billing_dispute` | 3 |
| `patient_to_contact_other_party` | 3 |
| `route_to_nurse` | 1 |

### sentiment

| Label | Count |
|---|---|
| `neutral` | 79 |
| `negative` | 69 |
| `positive` | 57 |

### next_step_clear

| Label | Count |
|---|---|
| `true` | 205 |

## Split: `unassigned_held_out` (n=58)

### intent

| Label | Count |
|---|---|
| `appointment_scheduling` | 34 |
| `prescription_refill` | 24 |

### outcome

| Label | Count |
|---|---|
| `callback_needed` | 33 |
| `resolved` | 10 |
| `patient_action_required` | 8 |
| `escalated` | 7 |

### next_step

| Label | Count |
|---|---|
| `submit_prior_auth` | 23 |
| `clinic_to_call_back` | 9 |
| `provider_review_required` | 7 |
| `send_appointment_confirmation` | 7 |
| `none` | 4 |
| `patient_to_call_back_with_info` | 3 |
| `patient_to_contact_other_party` | 3 |
| `clarify_with_patient` | 1 |
| `route_to_nurse` | 1 |

### sentiment

| Label | Count |
|---|---|
| `neutral` | 26 |
| `positive` | 21 |
| `negative` | 11 |

### next_step_clear

| Label | Count |
|---|---|
| `true` | 56 |
| `false` | 2 |

## Low-support next_step in train (< 20 examples)

- `request_medical_records` (16)
- `resubmit_claim_to_insurance` (2)
- `send_itemized_statement` (18)

## Leakage
- Held-out sub_intent in train: **0**
- Scenario vs label mismatches: **0**
