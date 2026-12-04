**What ran:** test_novel next-step per-label tables, held-out label dump, leakage checks.
**Headline:** Leakage stop-flag=NO; winner next_step acc=0.922.
**Caveat:** Template-id / TF-IDF>0.5 are stop conditions; shared intent taxonomy overlap is expected.


## Per-label next_step (test_novel)

### run0

n=205 acc=0.4000 macroF1_all=0.3364 macroF1_excl_train<5=0.3604
excluded labels: ['resubmit_claim_to_insurance']

| label | count | correct | P | R | F1 | train | note |
|---|---:|---:|---:|---:|---:|---:|---|
| call_patient_when_slot_opens | 0 | 0 | 0.000 | 0.000 | 0.000 | 171 |  |
| clarify_with_patient | 5 | 1 | 1.000 | 0.200 | 0.333 | 35 |  |
| clinic_to_call_back | 26 | 11 | 0.234 | 0.423 | 0.301 | 179 |  |
| follow_up_with_specialist_office | 0 | 0 | 0.000 | 0.000 | 0.000 | 93 |  |
| none | 4 | 1 | 0.100 | 0.250 | 0.143 | 95 |  |
| open_billing_dispute | 3 | 2 | 1.000 | 0.667 | 0.800 | 35 |  |
| patient_to_call_back_with_info | 30 | 22 | 0.846 | 0.733 | 0.786 | 270 |  |
| patient_to_contact_insurer | 26 | 26 | 0.765 | 1.000 | 0.867 | 65 |  |
| patient_to_contact_other_party | 3 | 2 | 0.500 | 0.667 | 0.571 | 52 |  |
| provider_review_required | 21 | 4 | 1.000 | 0.191 | 0.320 | 70 |  |
| resubmit_claim_to_insurance | 22 | 0 | 0.000 | 0.000 | 0.000 | 2 | held-out label |
| route_to_nurse | 1 | 0 | 0.000 | 0.000 | 0.000 | 72 |  |
| send_appointment_confirmation | 5 | 5 | 0.556 | 1.000 | 0.714 | 33 |  |
| send_itemized_statement | 0 | 0 | 0.000 | 0.000 | 0.000 | 18 | train<20 (18) |
| submit_prior_auth | 59 | 8 | 0.471 | 0.136 | 0.210 | 0 | low train support (0) |

### winner_bf16

n=205 acc=0.9220 macroF1_all=0.7545 macroF1_excl_train<5=0.7356
excluded labels: ['resubmit_claim_to_insurance']

| label | count | correct | P | R | F1 | train | note |
|---|---:|---:|---:|---:|---:|---:|---|
| clarify_with_patient | 5 | 5 | 0.833 | 1.000 | 0.909 | 35 |  |
| clinic_to_call_back | 26 | 21 | 1.000 | 0.808 | 0.894 | 179 |  |
| follow_up_with_specialist_office | 0 | 0 | 0.000 | 0.000 | 0.000 | 93 |  |
| none | 4 | 1 | 1.000 | 0.250 | 0.400 | 95 |  |
| open_billing_dispute | 3 | 3 | 1.000 | 1.000 | 1.000 | 35 |  |
| patient_to_call_back_with_info | 30 | 28 | 1.000 | 0.933 | 0.966 | 270 |  |
| patient_to_contact_insurer | 26 | 25 | 0.962 | 0.962 | 0.962 | 65 |  |
| patient_to_contact_other_party | 3 | 3 | 0.750 | 1.000 | 0.857 | 52 |  |
| provider_review_required | 21 | 19 | 0.905 | 0.905 | 0.905 | 70 |  |
| resubmit_claim_to_insurance | 22 | 22 | 1.000 | 1.000 | 1.000 | 2 | held-out label |
| route_to_nurse | 1 | 1 | 1.000 | 1.000 | 1.000 | 72 |  |
| send_appointment_confirmation | 5 | 5 | 0.556 | 1.000 | 0.714 | 33 |  |
| submit_prior_auth | 59 | 56 | 0.966 | 0.949 | 0.957 | 0 | low train support (0) |
| verify_coverage_with_payer | 0 | 0 | 0.000 | 0.000 | 0.000 | 25 |  |

### q8_0

Missing preds: `D:\projects\gecx-optimizer\reports\runC_q8_0_test_novel_preds.jsonl`

## `resubmit_claim_to_insurance` (22-call list, winner bf16)

Train examples of this label: ['HC-1186', 'HC-2188'] (count=2)
test_novel count: 22

| id | gold | pred | correct |
|---|---|---|---|
| HC-0991 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-0992 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-0995 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-0996 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-0997 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-0999 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1000 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1001 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1003 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1004 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1005 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1007 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1012 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1013 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1018 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1022 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1023 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1027 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1029 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1031 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1032 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |
| HC-1035 | resubmit_claim_to_insurance | resubmit_claim_to_insurance | True |

## Leakage checks

- template_id overlap train∩novel: **0** []
- (intent, sub_intent, difficulty) overlap: **0** (expected for shared taxonomy; listing first 20) []
- sub_intent overlap: **0** []
- TF-IDF word-3gram cosine > 0.5 near-duplicates: **0**

## Macro-F1 with/without labels with <5 train examples

- run0: all=0.3364; excl train<5=0.3604; excluded=['resubmit_claim_to_insurance']
- winner_bf16: all=0.7545; excl train<5=0.7356; excluded=['resubmit_claim_to_insurance']

## Conclusion

No template_id or TF-IDF>0.5 transcript leakage. Winner held-out label accuracy 22/22. High test_novel next-step is consistent with real generalisation across novel sub-intents rather than train/test transcript leakage (shared taxonomy combo overlap is expected).

**STOP_FLAG:** False
