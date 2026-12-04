# Paper facts (GECX synthetic post-call labeling)

**Date:** 2026-11-29
**Sources:** `reports/GECX_FINAL_REVIEW_AND_TRAINING.md`, `reports/GECX_FINAL_v4_WRITEUP.md`, `reports/stable_audit_v*.md`, `reports/issues_*.json`, `reports/gecx_stable_*.jsonl`, `reports/gecx_quarantine_*.jsonl`, `data/sft/*`, `reports/pub/publication_pack/results_all.json`.

## A. Dataset funnel (v1 → v4.2)

Transcripts were **never regenerated** after the initial generation batch. v2→v4.2 changed labels, schema, quarantine, and export only.

### Generation / acceptance pool

| Stage | Count | Notes / source |
|---|---:|---|
| Scenarios generated (raw generator attempts) | **UNKNOWN** | **Source gap:** audits document accepted + quarantined pools, not pre-acceptance reject totals. |
| Earliest documented accepted pool (pipeline + blind re-read) | **2,071** | 1,782 consensus-stable + 289 quarantine (`README_gecx_stable_1782.md`, `gecx_quarantine_v2.jsonl`). |
| Generator models on final stable | 1,941 | DeepSeek on all stable rows (`results_all.json` `generator_models`). |

### Version timeline (stable n)

| Version | Stable n | Quarantine n | What changed |
|---|---:|---:|---|
| v1 (`gecx_stable_1782`) | 1,782 | 289 | Consensus-stable after kimi blind re-read. |
| v2 | 1,771 | 289 | C1–C5 audit fixes; **11 dropped** (C2 summary still invented after regen tries). |
| v3 | 2,023 | 289 | +252 promoted from quarantine; `next_step_clear`; scenario sync. |
| v4 | 1,935 | 381 | D10 sweep (−98 drift from stable); R1+REVIEW promotes; D8 intent sync. |
| v4.1 | 1,941 | 384 | D10R: restore 9 balance-holds; drop 3 true disputes. |
| **v4.2** | **1,941** | **384** | DISP recomputed (68 stable); SFT export 1,883. |

### Checks C1–C6 and D10 (flag / drop semantics)

C1–C6 are **audit flags** on labelled transcripts (`scripts/audit_stable.py`). Most reduce via **relabel**, not quarantine. Hard drops called out explicitly.

| Check | Meaning | Baseline flags (`issues_baseline.json`) | After v2 | v4.2 residual (`issues_v4_2.json`) | Dropped / quarantined by this check |
|---|---|---:|---:|---:|---|
| **C1** clarify_no_question | `clarify_with_patient` without clear ask | 480 | **1** (HC-2780) | 1 allowlisted | 0 hard drops (allowlist). |
| **C2** summary_value_not_in_call | Invented constraint in summary | 70 | **0** remaining; **11 IDs dropped** | 0 | **11 dropped** at v2. |
| **C3a** grudging_end_not_negative | Sentiment | 103 | 2 | 11 | 0 (relabel / review). |
| **C3b** warm_end_labelled_neutral | Sentiment | 101 | 45 | 65 | 0 (relabel / review). |
| **C3c** warm_end_labelled_negative | Sentiment | 13 | 11 | 13 | 0 (relabel / review). |
| **C4a** callback_needed_no_callback_promised | Outcome/next sync | 50 | 50 | 59 | 0 (flags; not D10). |
| **C4b** next_none_but_callback_promised | Outcome/next sync | 7 | 7 | 6 | 0. |
| **C5** dob_fact_not_in_call | DOB in summary not said | 5 | 5 | 6 | 0 documented drops. |
| **C6** possible real phone / SSN | PII-looking strings | **UNKNOWN / 0 in issue dumps** | — | **0 keys** in `issues_*.json` | **UNKNOWN** as generation filter; no C6 quarantine list in audits. |
| **D10** appt/cancel → billing drift | Quarantine | — | — | **119** D10-ish in `gecx_quarantine_v4_2` | **Primary quarantine rule**; v4 removed 98 from stable; v4.1 −3/+9 net. |

`results_all.json` `audit_changes_by_check_id` on stable v4.2 (field edits, not drops): C1=845, C2=67, C3=92, C3a=97, C3b=57, C3c=3, D10S=9, D10R=9, DISP=68, NSC=103, …

### Final split counts (v4.2 → SFT)

| Split | Stable | Exported to `data/sft` |
|---|---:|---:|
| train | 1,302 | 1,302 |
| val | 192 | 192 |
| test_iid | 184 | 184 |
| test_novel | 205 | 205 |
| unassigned_held_out | 58 | **0** (excluded) |
| **Total** | **1,941** | **1,883** |
| quarantine (never train) | — | 384 in `gecx_quarantine_v4_2.jsonl` |

## B. Label lists with counts (SFT gold)

Source: assistant JSON in `data/sft/{train,val,test_iid,test_novel}.jsonl`.

### `train` (n=1302)

#### outcome

| Label | Count |
|---|---:|
| `callback_needed` | 576 |
| `patient_action_required` | 413 |
| `resolved` | 214 |
| `escalated` | 70 |
| `transferred` | 29 |

#### next_step

| Label | Count |
|---|---:|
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

#### sentiment

| Label | Count |
|---|---:|
| `neutral` | 496 |
| `positive` | 439 |
| `negative` | 367 |

#### disposition_code

| Label | Count |
|---|---:|
| `APPT_CALLBACK_NEEDED` | 251 |
| `APPT_PATIENT_ACTION_REQUIRED` | 135 |
| `REF_CALLBACK_NEEDED` | 129 |
| `BILL_PATIENT_ACTION_REQUIRED` | 86 |
| `RX_PATIENT_ACTION_REQUIRED` | 78 |
| `APPT_RESOLVED` | 72 |
| `INS_PATIENT_ACTION_REQUIRED` | 69 |
| `RX_CALLBACK_NEEDED` | 69 |
| `BILL_CALLBACK_NEEDED` | 64 |
| `INS_CALLBACK_NEEDED` | 63 |
| `INS_RESOLVED` | 51 |
| `REF_PATIENT_ACTION_REQUIRED` | 45 |
| `BILL_RESOLVED` | 37 |
| `REF_RESOLVED` | 35 |
| `APPT_ESCALATED` | 33 |
| `RX_TRANSFERRED` | 28 |
| `RX_RESOLVED` | 19 |
| `BILL_ESCALATED` | 18 |
| `REF_ESCALATED` | 11 |
| `RX_ESCALATED` | 8 |
| `BILL_TRANSFERRED` | 1 |

### `val` (n=192)

#### outcome

| Label | Count |
|---|---:|
| `callback_needed` | 77 |
| `patient_action_required` | 62 |
| `resolved` | 36 |
| `escalated` | 10 |
| `transferred` | 7 |

#### next_step

| Label | Count |
|---|---:|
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

#### sentiment

| Label | Count |
|---|---:|
| `neutral` | 80 |
| `positive` | 65 |
| `negative` | 47 |

#### disposition_code

| Label | Count |
|---|---:|
| `APPT_CALLBACK_NEEDED` | 36 |
| `APPT_PATIENT_ACTION_REQUIRED` | 19 |
| `BILL_PATIENT_ACTION_REQUIRED` | 18 |
| `INS_PATIENT_ACTION_REQUIRED` | 15 |
| `REF_CALLBACK_NEEDED` | 15 |
| `REF_RESOLVED` | 13 |
| `RX_CALLBACK_NEEDED` | 13 |
| `APPT_RESOLVED` | 9 |
| `BILL_CALLBACK_NEEDED` | 8 |
| `BILL_RESOLVED` | 7 |
| `RX_TRANSFERRED` | 7 |
| `APPT_ESCALATED` | 5 |
| `INS_CALLBACK_NEEDED` | 5 |
| `INS_RESOLVED` | 5 |
| `REF_PATIENT_ACTION_REQUIRED` | 5 |
| `RX_PATIENT_ACTION_REQUIRED` | 5 |
| `BILL_ESCALATED` | 2 |
| `REF_ESCALATED` | 2 |
| `RX_RESOLVED` | 2 |
| `RX_ESCALATED` | 1 |

### `test_iid` (n=184)

#### outcome

| Label | Count |
|---|---:|
| `callback_needed` | 73 |
| `patient_action_required` | 67 |
| `resolved` | 33 |
| `transferred` | 7 |
| `escalated` | 4 |

#### next_step

| Label | Count |
|---|---:|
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

#### sentiment

| Label | Count |
|---|---:|
| `neutral` | 81 |
| `positive` | 61 |
| `negative` | 42 |

#### disposition_code

| Label | Count |
|---|---:|
| `APPT_CALLBACK_NEEDED` | 31 |
| `APPT_PATIENT_ACTION_REQUIRED` | 22 |
| `BILL_PATIENT_ACTION_REQUIRED` | 16 |
| `INS_PATIENT_ACTION_REQUIRED` | 13 |
| `REF_CALLBACK_NEEDED` | 13 |
| `RX_CALLBACK_NEEDED` | 11 |
| `APPT_RESOLVED` | 10 |
| `BILL_CALLBACK_NEEDED` | 10 |
| `BILL_RESOLVED` | 9 |
| `RX_PATIENT_ACTION_REQUIRED` | 9 |
| `INS_CALLBACK_NEEDED` | 8 |
| `INS_RESOLVED` | 8 |
| `REF_PATIENT_ACTION_REQUIRED` | 7 |
| `RX_TRANSFERRED` | 7 |
| `REF_RESOLVED` | 5 |
| `APPT_ESCALATED` | 3 |
| `REF_ESCALATED` | 1 |
| `RX_RESOLVED` | 1 |

### `test_novel` (n=205)

#### outcome

| Label | Count |
|---|---:|
| `callback_needed` | 98 |
| `patient_action_required` | 67 |
| `escalated` | 30 |
| `resolved` | 10 |

#### next_step

| Label | Count |
|---|---:|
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

#### sentiment

| Label | Count |
|---|---:|
| `neutral` | 79 |
| `negative` | 69 |
| `positive` | 57 |

#### disposition_code

| Label | Count |
|---|---:|
| `RX_CALLBACK_NEEDED` | 35 |
| `INS_CALLBACK_NEEDED` | 26 |
| `BILL_PATIENT_ACTION_REQUIRED` | 21 |
| `REF_PATIENT_ACTION_REQUIRED` | 19 |
| `APPT_CALLBACK_NEEDED` | 15 |
| `BILL_CALLBACK_NEEDED` | 15 |
| `INS_PATIENT_ACTION_REQUIRED` | 13 |
| `APPT_ESCALATED` | 10 |
| `BILL_ESCALATED` | 10 |
| `APPT_RESOLVED` | 9 |
| `APPT_PATIENT_ACTION_REQUIRED` | 7 |
| `REF_CALLBACK_NEEDED` | 7 |
| `RX_PATIENT_ACTION_REQUIRED` | 7 |
| `REF_ESCALATED` | 6 |
| `RX_ESCALATED` | 3 |
| `INS_ESCALATED` | 1 |
| `INS_RESOLVED` | 1 |

## C. Qualitative examples (test_novel)

Comparator: **Q8_0** (`reports/runC_q8_0_test_novel_preds.jsonl`) vs **gemini-3.7-flash / few_shot_d8fix** (`reports/pub/preds/gemini_gemini-3.7-flash_few_shot_d8fix_test_novel_preds.jsonl`).
“Right” = intent, outcome, next_step (if `next_step_clear`), and sentiment all match gold.

### Q8_0 right, Gemini wrong (2)

### HC-0046 — q8 right gemini wrong

Total turns: 25. Key turns (setup + closing):

- **T1 (agent):** Maple Ridge Family Medicine, this is Tanya. How can I help?
- **T2 (patient):** Hi. My mother has a telehealth visit with Dr. Schiller on Monday, and I'm trying to get her set up, but I'm honestly not sure where to start.
- **T18 (patient):** Okay. So I should talk to her, figure out the email situation, and then what? Wait for a call?
- **T19 (agent):** Yes, talk to her first. Once you know which email and whether she has a portal account, that will make it easier. If you don't hear from the telehealth desk by Friday, you can call back and ask for that team.
- **T20 (patient):** And if she can't do the video at all? Is there a phone option?
- **T21 (agent):** That's something Dr. Schiller's office would decide. I can note it, but I can't confirm a phone visit for Monday. You'd need to clarify with them.
- **T22 (patient):** Alright. So I'll check with her, get the email sorted, and keep an eye out for a call. That's the plan?
- **T23 (agent):** That's the best I can give you right now. Check with her, then follow up if you haven't heard anything. The visit is still on the schedule for Monday.
- **T24 (patient):** Fine. I'll talk to her tonight. Thanks.
- **T25 (agent):** You're welcome. Have a good one.

| | gold | Q8_0 | Gemini 3.7 Flash few_shot_d8fix |
|---|---|---|---|
| intent | `appointment_scheduling` | `appointment_scheduling` | `appointment_scheduling` |
| outcome | `patient_action_required` | `patient_action_required` | `patient_action_required` |
| next_step | `patient_to_contact_other_party` | `patient_to_contact_other_party` | `patient_to_call_back_with_info` |
| sentiment | `neutral` | `neutral` | `neutral` |
| disposition_code | `APPT_PATIENT_ACTION_REQUIRED` | `APPT_PATIENT_ACTION_REQUIRED` | `APPT_PATIENT_ACTION_REQUIRED` |

**Reason:** Gemini few_shot_d8fix missed next_step; Q8_0 matched gold.

### HC-0507 — q8 right gemini wrong

Total turns: 15. Key turns (setup + closing):

- **T1 (agent):** Pinecrest Family Health, this is Dana. How can I help?
- **T2 (patient):** Hi, I'm calling for my dad. He needs a refill of his lisinopril, and the pharmacy said it's stuck.
- **T8 (patient):** Yeah, that's what they said. That's a lot. Can you guys submit the prior auth?
- **T9 (agent):** We can. I'll need to get it to Dr. Treutel to sign off, then we send it to Summit Care. It usually takes a couple of business days for them to review.
- **T10 (patient):** Okay. Is there anything I need to do on my end?
- **T11 (agent):** Just make sure the pharmacy has the right insurance on file. I'll start the paperwork today. Can I get a good callback number for you?
- **T12 (patient):** Sure, it's 555-0148.
- **T13 (agent):** Got it. I'll note that. We'll call you once the prior auth is submitted, probably by end of day Tuesday.
- **T14 (patient):** That sounds good. Thanks so much for your help.
- **T15 (agent):** You're welcome. Have a good one.

| | gold | Q8_0 | Gemini 3.7 Flash few_shot_d8fix |
|---|---|---|---|
| intent | `prescription_refill` | `prescription_refill` | `prescription_refill` |
| outcome | `callback_needed` | `callback_needed` | `callback_needed` |
| next_step | `submit_prior_auth` | `submit_prior_auth` | `clinic_to_call_back` |
| sentiment | `positive` | `positive` | `positive` |
| disposition_code | `RX_CALLBACK_NEEDED` | `RX_CALLBACK_NEEDED` | `RX_CALLBACK_NEEDED` |

**Reason:** Gemini few_shot_d8fix missed next_step; Q8_0 matched gold.

### Gemini right, Q8_0 wrong (2)

### HC-1527 — gemini right q8 wrong

Total turns: 26. Key turns (setup + closing):

- **T1 (agent):** Harbor View Clinic, this is Renee. How can I help?
- **T2 (patient):** Hi, I'm calling because I got a letter saying my referral was denied by Lakeside Benefits. I don't understand why.
- **T19 (agent):** Thank you. I have enough to start. I'm going to document this and ask our referral coordinator to review the denial with Lakeside Benefits and clarify whether Dr. Green's office needs to resubmit with prior authorization.
- **T20 (patient):** So you can't fix it right now?
- **T21 (agent):** I can't reverse the denial on this call, but I can get it looked at properly. I'll have the coordinator call you back once they've reviewed it, likely within two business days.
- **T22 (patient):** Fine. Just please make sure someone actually calls me this time.
- **T23 (agent):** I've noted your callback request and the details you gave me. Is this the best number to reach you?
- **T24 (patient):** Yes, this number is fine.
- **T25 (agent):** Great. I'll mark it urgent and make sure the coordinator has your denial date and Dr. Green's info. You'll hear from us soon.
- **T26 (patient):** Okay. Thanks, I guess.

| | gold | Q8_0 | Gemini 3.7 Flash few_shot_d8fix |
|---|---|---|---|
| intent | `referral` | `referral` | `referral` |
| outcome | `callback_needed` | `callback_needed` | `callback_needed` |
| next_step | `clinic_to_call_back` | `follow_up_with_specialist_office` | `clinic_to_call_back` |
| sentiment | `negative` | `negative` | `negative` |
| disposition_code | `REF_CALLBACK_NEEDED` | `REF_CALLBACK_NEEDED` | `REF_CALLBACK_NEEDED` |

**Reason:** Q8_0 missed next_step; Gemini few_shot_d8fix matched gold.

### HC-2019 — gemini right q8 wrong

Total turns: 22. Key turns (setup + closing):

- **T1 (agent):** Thanks for calling Pinecrest Family Health, this is Dana. How can I help you this afternoon?
- **T2 (patient):** Hi, yeah, I'm calling about a prior authorization. I've been waiting and I just want to know what's going on with it.
- **T15 (agent):** I hear you, and I'm sorry it's taking this long. What I can do is submit an urgent follow-up to Northstar on your behalf and have our prior auth team call you back once they have an update.
- **T16 (patient):** So you're not going to tell me when it'll be approved? You're just going to call me back? That's what everyone says.
- **T17 (agent):** I know that's frustrating. I can't force their decision today, but I can flag it as urgent and make sure our team reaches out to you directly with the status. I'll also note the amount on the claim, $670.08, so there's no confusion.
- **T18 (patient):** Fine. Just make sure somebody actually calls me this time. I can't keep chasing this.
- **T19 (agent):** I've got it noted, and I'll submit the follow-up now. You should hear from our prior auth team by the end of the next business day. Is this the best number to reach you?
- **T20 (patient):** Yeah, this number is fine. Just... please make sure they call.
- **T21 (agent):** I will. Thanks for your patience, Marcus. Have a good rest of your day.
- **T22 (patient):** Yeah, we'll see.

| | gold | Q8_0 | Gemini 3.7 Flash few_shot_d8fix |
|---|---|---|---|
| intent | `insurance` | `insurance` | `insurance` |
| outcome | `callback_needed` | `callback_needed` | `callback_needed` |
| next_step | `clinic_to_call_back` | `submit_prior_auth` | `clinic_to_call_back` |
| sentiment | `negative` | `negative` | `negative` |
| disposition_code | `INS_CALLBACK_NEEDED` | `INS_CALLBACK_NEEDED` | `INS_CALLBACK_NEEDED` |

**Reason:** Q8_0 missed next_step; Gemini few_shot_d8fix matched gold.

## D. Average call length

**Method:** No call timestamps / duration fields in `gecx_stable_v4_2` or SFT rows. Estimated as **transcript word count ÷ 150 wpm** on the SFT user transcript (noisy `transcript`).

| Split | n | Mean words | Mean minutes @ 150 wpm |
|---|---:|---:|---:|
| train | 1302 | 361.4 | 2.41 |
| val | 192 | 368.0 | 2.45 |
| test_iid | 184 | 368.4 | 2.46 |
| test_novel | 205 | 413.0 | 2.75 |
| **all SFT** | 1883 | 368.3 | 2.46 |

Median minutes (all SFT @ 150 wpm): **2.39**.
