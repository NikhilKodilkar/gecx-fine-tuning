# Review Sample: 10 Accepted Records

Random sample of 10 from the 1001 unique accepted records in `data/raw/attempts.jsonl`.
Full transcripts (clean and noisy) and expected summaries are in `reports/review_sample_10.json`.

## Sample Overview

| # | ID | Intent / sub-intent | Difficulty | Outcome / next step | Mood (start → end) | Turns |
|---|----|---------------------|------------|---------------------|--------------------|-------|
| 1 | HC-0975 | prescription_refill / pharmacy_transfer | ambiguous_next_step | patient_action_required / clarify_with_patient | negative → positive | 21 |
| 2 | HC-0468 | appointment_scheduling / cancel | ambiguous_next_step | patient_action_required / clarify_with_patient | positive → positive | 18 |
| 3 | HC-1174 | billing / balance_inquiry | multi_issue | resolved / send_itemized_statement | neutral → neutral | 13 |
| 4 | HC-0586 | prescription_refill / refill_too_soon | straightforward | transferred / route_to_nurse | neutral → neutral | 15 |
| 5 | HC-0167 | appointment_scheduling / waitlist | straightforward | callback_needed / call_patient_when_slot_opens | neutral → neutral | 17 |
| 6 | HC-0843 | prescription_refill / pharmacy_transfer | frustrated_caller | patient_action_required / clarify_with_patient | neutral → negative | 21 |
| 7 | HC-0295 | appointment_scheduling / waitlist | incomplete_resolution | callback_needed / call_patient_when_slot_opens | neutral → neutral | 18 |
| 8 | HC-1431 | billing / balance_inquiry | ambiguous_next_step | callback_needed / clarify_with_patient | neutral → negative | 19 |
| 9 | HC-0530 | prescription_refill / prior_auth_needed | frustrated_caller | callback_needed / submit_prior_auth | negative → negative | 21 |
| 10 | HC-0166 | appointment_scheduling / waitlist | straightforward | callback_needed / call_patient_when_slot_opens | neutral → neutral | 15 |

## What to Check

### General checklist (apply to every record)

1. **Scenario fidelity**: the call matches the intent, sub-intent, and outcome in the record's scenario block. No drift into a different intent (for example, a refill call that turns into a billing dispute).
2. **Key facts**: every key fact in the scenario appears in the transcript (names, dates, medication, amounts, provider, reference numbers). Nothing contradicts them.
3. **Outcome happens on the call**: the stated outcome (resolved, transferred, callback_needed, patient_action_required) is actually reached in the conversation, not just implied or promised vaguely.
4. **Next step is explicit**: the agent states the next step aloud (who will act, what, and when). For `clarify_with_patient`, the agent asks for the missing detail before ending.
5. **Mood arc is believable**: start and end moods match what a caller would plausibly sound like. Soft matches (for example, negative vs neutral on a frustrated caller) should still read sensibly.
6. **Turn count and pacing**: the call length feels natural and is not padded with repeated filler turns.
7. **Clean vs noisy versions**: the noisy version keeps the same facts and meaning. Noise is light and does not remove key details.
8. **Summary vs transcript**: the `expected_output.summary` only states facts that appear in the transcript. Check names, dates, and the outcome.
9. **PII is synthetic**: names, phone numbers, DOBs, and addresses look fake and are not real people or organizations.
10. **Banned phrasing and tone**: no robotic or templated phrasing, and no disallowed phrases.

### Record-specific checks

- **HC-0975** (`pharmacy_transfer`, ends `clarify_with_patient`, mood negative → positive): confirm the pharmacy transfer is completed or clearly pending, the missing detail is asked for, and the mood shift is earned by the agent's handling.
- **HC-0468** (`cancel`, ends `clarify_with_patient`, positive throughout): confirm the cancellation is clear and the agent asks for the missing detail. Check the positive tone isn't forced.
- **HC-1174** (`balance_inquiry`, `multi_issue`, resolved): confirm both issues are addressed and the itemized statement is promised with a delivery method.
- **HC-0586** (`refill_too_soon`, ends `transferred` to `route_to_nurse`): confirm the nurse handoff is explicit (who, why, and that the patient is told). Check the refill-too-soon reason is stated correctly.
- **HC-0167** (`waitlist`, ends `callback_needed`): confirm the callback is promised with a timeframe and the waitlist slot preference is captured.
- **HC-0843** (`pharmacy_transfer`, frustrated caller, ends `clarify_with_patient`, neutral → negative): confirm it doesn't drift into a provider review. Check the caller's frustration is consistent with the events.
- **HC-0295** (`waitlist`, `incomplete_resolution`, ends `callback_needed`): confirm the call is genuinely incomplete (primary request not finished) and the callback is distinct from an escalation.
- **HC-1431** (`balance_inquiry`, ends `callback_needed` with `clarify_with_patient`): check the outcome and next step don't contradict each other (callback vs clarify on the same call).
- **HC-0530** (`prior_auth_needed`, frustrated caller, ends `submit_prior_auth`, negative → negative): confirm the prior auth submission is stated and the callback timing is clear. This tests the frustrated-caller soft sentiment match, so check the negative end mood reads as intended.
- **HC-0166** (`waitlist`, ends `callback_needed`): same checks as HC-0167. Compare the two for near-duplicate wording or structure.

### Red flags to note

- Summary states a fact the transcript never mentions.
- Outcome or next step is only implied, not stated.
- Agent promises a callback or transfer that never gets confirmed.
- Two records share near-identical wording or structure.
- Caller mood changes without any cause in the conversation.

## Review Status

| ID | Transcript matches scenario | Summary matches transcript | Notes |
|----|-----------------------------|----------------------------|-------|
| HC-0975 | _pending_ | _pending_ | |
| HC-0468 | _pending_ | _pending_ | |
| HC-1174 | _pending_ | _pending_ | |
| HC-0586 | _pending_ | _pending_ | |
| HC-0167 | _pending_ | _pending_ | |
| HC-0843 | _pending_ | _pending_ | |
| HC-0295 | _pending_ | _pending_ | |
| HC-1431 | _pending_ | _pending_ | |
| HC-0530 | _pending_ | _pending_ | |
| HC-0166 | _pending_ | _pending_ | |

## Full Records

### HC-0975

**Scenario**

- Intent: prescription_refill / pharmacy_transfer
- Secondary intents: none
- Difficulty: ambiguous_next_step
- Caller role: patient
- Mood: negative -> positive
- Outcome: patient_action_required
- Required next step: clarify_with_patient

Key facts:

- Patient wants gabapentin transferred to a new pharmacy
- New pharmacy is Lakeview Rx
- Clinic is Brightpath Community Clinic
- Provider is Dr. Dickens

Constraints:

- target_turns: 10 to 20
- clinic: Brightpath Community Clinic
- payer: Blue Peak Coverage
- medication: gabapentin
- provider: Dr. Dickens
- amount: $351.24
- date: Tuesday

**Expected output**

- Summary: The patient contacted Brightpath Community Clinic to request that their gabapentin prescription be transferred to a new pharmacy, Lakeview Rx. The prescriber on file is Dr. Dickens, and it was not confirmed whether the transfer must go through Dr. Dickens's office first. The patient was advised to ask Lakeview Rx to request the transfer and, if that fails, to call the clinic nursing line and mention Dr. Dickens and the gabapentin transfer.
- Intent: prescription_refill
- Secondary intents: none
- Outcome: patient_action_required
- Next step: clarify_with_patient
- Sentiment: positive
- Disposition code: RX_PATIENT_ACTION_REQUIRED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: soft:next_step_mismatch, soft:sentiment_mismatch
- Blind prediction: intent=prescription_refill, outcome=patient_action_required, next_step=none, sentiment=neutral
- Noise level: light (1 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Thanks for calling Brightpath Community Clinic, this is Marcus. What can I do for you?
2. **Patient:** Yeah, hi. I'm trying to get my gabapentin refill moved to a different pharmacy and honestly I've been getting the runaround.
3. **Agent:** Sorry to hear that. Let me pull up your chart. Can I get your full name and date of birth?
4. **Patient:** ah It's Dana Whitfield. Date of birth, uh, March 4th, 1981.
5. **Agent:** Thanks, Dana. I see you here. So you want the gabapentin sent somewhere new — which pharmacy?
6. **Patient:** Lakeview Rx. It's the one closer to my apartment.
7. **Agent:** Got it. And the prescriber on file is Dr. Dickens, correct?
8. **Patient:** Yes, Dr. Dickens. That's the one.
9. **Agent:** Okay. Hm, so I can see the last fill went out Tuesday and it looks like there was a charge of $351.24 on it. Was that through Blue Peak Coverage?
10. **Patient:** Yeah, Blue Peak. That's part of why I'm calling — I want to make sure the transfer doesn't mess anything up.
11. **Agent:** I hear you. So here's the thing — I can note the new pharmacy, but I'm not totally sure I'm the one who sends the transfer request or if that has to go through Dr. Dickens's office first.
12. **Patient:** So who do I actually need to talk to? Because last time I called, they told me the pharmacy handles it, and the pharmacy told me the clinic handles it.
13. **Agent:** Yeah, that's the frustrating part. Let me look... okay, it looks like it could be either the nursing line or the front desk, depending on whether Dr. Dickens wants to review it first.
14. **Patient:** And nobody can just tell me which one?
15. **Agent:** I wish I could give you a straight answer. I can put a note in the chart that you want it moved to Lakeview Rx, but I don't want to promise it'll get sent today.
16. **Patient:** So what am I supposed to do — just wait and hope?
17. **Agent:** Not exactly. The note will be there, but you may also want to call the pharmacy to see if they can request the transfer directly from Dr. Dickens's office.
18. **Patient:** Okay, so I'm calling Lakeview Rx, and if that doesn't work, I call back here?
19. **Agent:** That's probably the safest bet. If Lakeview can't do it, ask for the nursing line here and mention Dr. Dickens and the gabapentin transfer.
20. **Patient:** Alright. I mean, I still don't love that I have to chase it, but at least I know the next steps now. Thanks.
21. **Agent:** You're welcome, Dana. Sorry it's not more clear-cut. Take care.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Thanks for calling Brightpath Community Clinic, this is Marcus. What can I do for you?
2. **Patient:** Yeah, hi. I'm trying to get my gabapentin refill moved to a different pharmacy and honestly I've been getting the runaround.
3. **Agent:** Sorry to hear that. Let me pull up your chart. Can I get your full name and date of birth?
4. **Patient:** It's Dana Whitfield. Date of birth, uh, March 4th, 1981.
5. **Agent:** Thanks, Dana. I see you here. So you want the gabapentin sent somewhere new — which pharmacy?
6. **Patient:** Lakeview Rx. It's the one closer to my apartment.
7. **Agent:** Got it. And the prescriber on file is Dr. Dickens, correct?
8. **Patient:** Yes, Dr. Dickens. That's the one.
9. **Agent:** Okay. Hm, so I can see the last fill went out Tuesday and it looks like there was a charge of $351.24 on it. Was that through Blue Peak Coverage?
10. **Patient:** Yeah, Blue Peak. That's part of why I'm calling — I want to make sure the transfer doesn't mess anything up.
11. **Agent:** I hear you. So here's the thing — I can note the new pharmacy, but I'm not totally sure I'm the one who sends the transfer request or if that has to go through Dr. Dickens's office first.
12. **Patient:** So who do I actually need to talk to? Because last time I called, they told me the pharmacy handles it, and the pharmacy told me the clinic handles it.
13. **Agent:** Yeah, that's the frustrating part. Let me look... okay, it looks like it could be either the nursing line or the front desk, depending on whether Dr. Dickens wants to review it first.
14. **Patient:** And nobody can just tell me which one?
15. **Agent:** I wish I could give you a straight answer. I can put a note in the chart that you want it moved to Lakeview Rx, but I don't want to promise it'll get sent today.
16. **Patient:** So what am I supposed to do — just wait and hope?
17. **Agent:** Not exactly. The note will be there, but you may also want to call the pharmacy to see if they can request the transfer directly from Dr. Dickens's office.
18. **Patient:** Okay, so I'm calling Lakeview Rx, and if that doesn't work, I call back here?
19. **Agent:** That's probably the safest bet. If Lakeview can't do it, ask for the nursing line here and mention Dr. Dickens and the gabapentin transfer.
20. **Patient:** Alright. I mean, I still don't love that I have to chase it, but at least I know the next steps now. Thanks.
21. **Agent:** You're welcome, Dana. Sorry it's not more clear-cut. Take care.

---

### HC-0468

**Scenario**

- Intent: appointment_scheduling / cancel
- Secondary intents: none
- Difficulty: ambiguous_next_step
- Caller role: caregiver
- Mood: positive -> positive
- Outcome: patient_action_required
- Required next step: clarify_with_patient

Key facts:

- Patient wants to cancel appointment with Dr. Maggio
- Appointment was scheduled for Thursday
- Clinic is Willow Bend Medical Group
- No replacement appointment was requested

Constraints:

- target_turns: 10 to 20
- clinic: Willow Bend Medical Group
- payer: Blue Peak Coverage
- medication: levothyroxine
- provider: Dr. Maggio
- amount: $34.08
- date: Thursday

**Expected output**

- Summary: The patient contacted Willow Bend Medical Group to cancel their appointment with Dr. Maggio, which was scheduled for Thursday. No replacement appointment was requested. The patient's Blue Peak Coverage and levothyroxine were noted in the context of the call.
- Intent: appointment_scheduling
- Secondary intents: none
- Outcome: patient_action_required
- Next step: clarify_with_patient
- Sentiment: positive
- Disposition code: APPT_PATIENT_ACTION_REQUIRED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 2
- Rejection reasons: none
- Blind prediction: intent=appointment_scheduling, outcome=patient_action_required, next_step=clarify_with_patient, sentiment=positive
- Noise level: light (1 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Thanks for calling Willow Bend Medical Group, this is Renee. How can I help you?
2. **Patient:** Hi Renee, um, I'm calling for my mom — she's a patient there. I need to cancel her appointment with Dr. Maggio.
3. **Agent:** Okay, I can help with that. Let me pull up her chart. Can you give me her full name and date of birth?
4. **Patient:** Yeah, it's, uh, Ruth Delgado. Her birthday is March 4th, 1953.
5. **Agent:** Got it, and I'm seeing the visit with Dr. Maggio on Thursday. Before I change anything, can you confirm the phone number on file?
6. **Patient:** Uh, let me think — it should end in 4471. That's her cell.
7. **Agent:** That matches. So this is the Thursday afternoon slot with Dr. Maggio. Just so you know, there's a $34.08 balance showing on the account — I can note it but it won't affect the cancellation.
8. **Patient:** Oh, okay. That's fine, we can deal with that later. She just wants cancel. She doesn't want to reschedule right now.
9. **Agent:** No problem, I'm not booking anything new. Let me put in the cancellation... okay, the Thursday visit is cancelled. She'll get a confirmation text in a few minutes.
10. **Patient:** Great, thank you. Uh, one thing — she was also asking about her levothyroxine refill. Would that be something I handle through you, or does she need to call the pharmacy?
11. **Agent:** That's a bit outside what I can do from the front desk. If it's a refill request, the pharmacy usually sends it over, but if she's out of refills, Dr. Maggio's nurse handles those. I can't say for sure which one applies without knowing the prescription details.
12. **Patient:** Hmm, I'm not sure either. She just said she's almost out.
13. **Agent:** Okay, so I'd say either have her call the pharmacy to see if refills remain, or reach out to the nurse line here. Honestly I'm not certain which one you'd need first — it kind of depends on what the pharmacy says.
14. **Patient:** Alright, so should I just check with her and then figure out who to call?
15. **Agent:** That would probably be the way to go. I don't want to send you in the wrong direction, and I can't confirm the refill status from my end. So check with your mom first, then the pharmacy or the nurse line.
16. **Patient:** Okay, that makes sense. Thanks for cancelling the Thursday appointment, Renee.
17. **Agent:** You're welcome. And hey, if anything comes up with the refill situation, feel free to call back. Take care.
18. **Patient:** Will do. Bye now.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Thanks for calling Willow Bend Medical Group, this is Renee. How can I help you?
2. **Patient:** Hi Renee, um, I'm calling for my mom — she's a patient there. I need to cancel her appointment with Dr. Maggio.
3. **Agent:** Okay, I can help with that. Let me pull up her chart. Can you give me her full name and date of birth?
4. **Patient:** Yeah, it's, uh, Ruth Delgado. Her birthday is March 4th, 1953.
5. **Agent:** Got it, and I'm seeing the visit with Dr. Maggio on Thursday. Before I change anything, can you confirm the phone number on file?
6. **Patient:** Uh, let me think — it should end in 4471. That's her cell.
7. **Agent:** That matches. So this is the Thursday afternoon slot with Dr. Maggio. Just so you know, there's a $34.08 balance showing on the account — I can note it but it won't affect the cancellation.
8. **Patient:** Oh, okay. That's fine, we can deal with that later. She just wants to cancel. She doesn't want to reschedule right now.
9. **Agent:** No problem, I'm not booking anything new. Let me put in the cancellation... okay, the Thursday visit is cancelled. She'll get a confirmation text in a few minutes.
10. **Patient:** Great, thank you. Uh, one thing — she was also asking about her levothyroxine refill. Would that be something I handle through you, or does she need to call the pharmacy?
11. **Agent:** That's a bit outside what I can do from the front desk. If it's a refill request, the pharmacy usually sends it over, but if she's out of refills, Dr. Maggio's nurse handles those. I can't say for sure which one applies without knowing the prescription details.
12. **Patient:** Hmm, I'm not sure either. She just said she's almost out.
13. **Agent:** Okay, so I'd say either have her call the pharmacy to see if refills remain, or reach out to the nurse line here. Honestly I'm not certain which one you'd need first — it kind of depends on what the pharmacy says.
14. **Patient:** Alright, so should I just check with her and then figure out who to call?
15. **Agent:** That would probably be the way to go. I don't want to send you in the wrong direction, and I can't confirm the refill status from my end. So check with your mom first, then the pharmacy or the nurse line.
16. **Patient:** Okay, that makes sense. Thanks for cancelling the Thursday appointment, Renee.
17. **Agent:** You're welcome. And hey, if anything comes up with the refill situation, feel free to call back. Take care.
18. **Patient:** Will do. Bye now.

---

### HC-1174

**Scenario**

- Intent: billing / balance_inquiry
- Secondary intents: insurance, referral
- Difficulty: multi_issue
- Caller role: patient
- Mood: neutral -> neutral
- Outcome: resolved
- Required next step: send_itemized_statement

Key facts:

- Patient asked about an outstanding balance of $302.35
- Clinic is Willow Bend Medical Group
- Statement date referenced was Thursday
- Payer listed was Blue Peak Coverage
- Caller date of birth on file is 1981-09-15

Constraints:

- target_turns: 10 to 20
- clinic: Willow Bend Medical Group
- payer: Blue Peak Coverage
- medication: gabapentin
- provider: Dr. Bode
- amount: $302.35
- date: Thursday

**Expected output**

- Summary: A patient with a date of birth on file of 1981-09-15 called Willow Bend Medical Group about a $302.35 balance on a Thursday statement, which the agent explained is patient responsibility under Blue Peak Coverage. The patient also asked about the referral for Dr. Bode and gabapentin coverage, and the agent confirmed both are active. The agent will mail an itemized statement today to the address on file, and both issues were resolved.
- Intent: billing
- Secondary intents: insurance, referral
- Outcome: resolved
- Next step: send_itemized_statement
- Sentiment: neutral
- Disposition code: BILL_RESOLVED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: soft:sentiment_compatible
- Blind prediction: intent=billing, outcome=resolved, next_step=send_itemized_statement, sentiment=positive
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Willow Bend Medical Group, this is Renee. How can I help?
2. **Patient:** Hi, I got a statement and I'm confused about a balance. It says I owe $302.35.
3. **Agent:** Let me pull that up. Date of birth, please?
4. **Patient:** September 15, 1981.
5. **Agent:** Mm-hm. I see the statement dated Thursday. The payer on file is Blue Peak Coverage, and the $302.35 is patient responsibility.
6. **Patient:** Patient responsibility? I thought Blue Peak covered everything. Can I get an itemized statement?
7. **Agent:** Yes. I can send that to the address we have. One moment — let me verify the charges.
8. **Patient:** Sure. Also, while I'm on the phone, is there anything wrong with my referral for Dr. Bode? I need a refill of gabapentin and want to make sure it's covered.
9. **Agent:** Let me check that too. The referral for Dr. Bode is active and the gabapentin is covered under your plan.
10. **Patient:** Okay, good. But I still want the itemized statement for the $302.35.
11. **Agent:** Of course. I'll mail it today to the address on file. You should get it in a few business days.
12. **Patient:** That works. Thanks.
13. **Agent:** You're welcome. Have a good one.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Willow Bend Medical Group, this is Renee. How can I help?
2. **Patient:** Hi, I got a statement and I'm confused about a balance. It says I owe $302.35.
3. **Agent:** Let me pull that up. Date of birth, please?
4. **Patient:** September 15, 1981.
5. **Agent:** Mm-hm. I see the statement dated Thursday. The payer on file is Blue Peak Coverage, and the $302.35 is patient responsibility.
6. **Patient:** Patient responsibility? I thought Blue Peak covered everything. Can I get an itemized statement?
7. **Agent:** Yes. I can send that to the address we have. One moment — let me verify the charges.
8. **Patient:** Sure. Also, while I'm on the phone, is there anything wrong with my referral for Dr. Bode? I need a refill of gabapentin and want to make sure it's covered.
9. **Agent:** Let me check that too. The referral for Dr. Bode is active and the gabapentin is covered under your plan.
10. **Patient:** Okay, good. But I still want the itemized statement for the $302.35.
11. **Agent:** Of course. I'll mail it today to the address on file. You should get it in a few business days.
12. **Patient:** That works. Thanks.
13. **Agent:** You're welcome. Have a good one.

---

### HC-0586

**Scenario**

- Intent: prescription_refill / refill_too_soon
- Secondary intents: none
- Difficulty: straightforward
- Caller role: patient
- Mood: neutral -> neutral
- Outcome: transferred
- Required next step: route_to_nurse

Key facts:

- Patient asked for albuterol refill too soon
- Last fill was recent according to the clinic record
- Clinic is Silver Oak Walk-In
- Pharmacy named was Greenleaf Drugstore

Constraints:

- target_turns: 10 to 20
- clinic: Silver Oak Walk-In
- payer: Blue Peak Coverage
- medication: albuterol
- provider: Dr. Hammes-Bechtelar
- amount: $510.71
- date: Monday

**Expected output**

- Summary: The patient called Silver Oak Walk-In requesting an albuterol refill, but the clinic record showed the last fill was too recent to authorize another. The patient mentioned Greenleaf Drugstore as their pharmacy. The call was handled with Dr. Hammes-Bechtelar and Blue Peak Coverage noted.
- Intent: prescription_refill
- Secondary intents: none
- Outcome: transferred
- Next step: route_to_nurse
- Sentiment: neutral
- Disposition code: RX_TRANSFERRED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: soft:sentiment_compatible
- Blind prediction: intent=prescription_refill, outcome=transferred, next_step=route_to_nurse, sentiment=positive
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Silver Oak Walk-In, this is Dana. How can I help you?
2. **Patient:** Hi, I need a refill on my albuterol inhaler. Can you send it to my pharmacy?
3. **Agent:** I can look into that. What's your name and date of birth?
4. **Patient:** It's Marcus Whitfield, date of birth 4/12/1988.
5. **Agent:** Thanks, Marcus. Let me pull up your chart. Which pharmacy do you use?
6. **Patient:** Greenleaf Drugstore over on 5th.
7. **Agent:** Got it. And the medication is albuterol — the rescue inhaler, correct?
8. **Patient:** Yes, the regular albuterol inhaler. I'm running low and need it before the weekend.
9. **Agent:** I'm checking your fill history now... It looks like your last albuterol fill was quite recent, so this request may be too soon for another refill under your plan.
10. **Patient:** Oh. I didn't realize. I've been using it more because of the pollen, so I went through it faster than usual.
11. **Agent:** That happens. Since it's too soon, I can't just send it through automatically. I want to make sure Dr. Hammes-Bechtelar reviews this before anything is sent.
12. **Patient:** Okay. Is there anything I need to do on my end?
13. **Agent:** Not right now. I'm going to route you to our nurse line so they can review the request with Dr. Hammes-Bechtelar and sort out the refill timing. Let me transfer you now — please stay on the line.
14. **Patient:** Sounds good. Thanks for checking.
15. **Agent:** Of course. One moment while I connect you to the nurse. Transferring now.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Silver Oak Walk-In, this is Dana. How can I help you?
2. **Patient:** Hi, I need a refill on my albuterol inhaler. Can you send it to my pharmacy?
3. **Agent:** I can look into that. What's your name and date of birth?
4. **Patient:** It's Marcus Whitfield, date of birth 4/12/1988.
5. **Agent:** Thanks, Marcus. Let me pull up your chart. Which pharmacy do you use?
6. **Patient:** Greenleaf Drugstore over on 5th.
7. **Agent:** Got it. And the medication is albuterol — the rescue inhaler, correct?
8. **Patient:** Yes, the regular albuterol inhaler. I'm running low and need it before the weekend.
9. **Agent:** I'm checking your fill history now... It looks like your last albuterol fill was quite recent, so this request may be too soon for another refill under your plan.
10. **Patient:** Oh. I didn't realize. I've been using it more because of the pollen, so I went through it faster than usual.
11. **Agent:** That happens. Since it's too soon, I can't just send it through automatically. I want to make sure Dr. Hammes-Bechtelar reviews this before anything is sent.
12. **Patient:** Okay. Is there anything I need to do on my end?
13. **Agent:** Not right now. I'm going to route you to our nurse line so they can review the request with Dr. Hammes-Bechtelar and sort out the refill timing. Let me transfer you now — please stay on the line.
14. **Patient:** Sounds good. Thanks for checking.
15. **Agent:** Of course. One moment while I connect you to the nurse. Transferring now.

---

### HC-0167

**Scenario**

- Intent: appointment_scheduling / waitlist
- Secondary intents: none
- Difficulty: straightforward
- Caller role: patient
- Mood: neutral -> neutral
- Outcome: callback_needed
- Required next step: call_patient_when_slot_opens

Key facts:

- Patient requested Thursday with Dr. Schowalter
- Thursday is fully booked
- Patient was added to the cancellation callback list
- Clinic is Riverstone Family Practice
- Caller date of birth on file is 1977-05-29

Constraints:

- target_turns: 10 to 20
- clinic: Riverstone Family Practice
- payer: Summit Care Insurance
- medication: levothyroxine
- provider: Dr. Schowalter
- amount: $136.88
- date: Thursday

**Expected output**

- Summary: The patient called Riverstone Family Practice to request a Thursday appointment with Dr. Schowalter, but Thursday was fully booked. The patient was added to the cancellation callback list, and the caller's date of birth on file is 1977-05-29.
- Intent: appointment_scheduling
- Secondary intents: none
- Outcome: callback_needed
- Next step: call_patient_when_slot_opens
- Sentiment: neutral
- Disposition code: APPT_CALLBACK_NEEDED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: soft:sentiment_compatible
- Blind prediction: intent=appointment_scheduling, outcome=callback_needed, next_step=call_patient_when_slot_opens, sentiment=positive
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Thanks for calling Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Hi, I'm trying to get an appointment with Dr. Schowalter. I was hoping for this Thursday if possible.
3. **Agent:** Sure, let me take a look. Can I get your name and date of birth?
4. **Patient:** It's Marcus Bell, date of birth May 29, 1977.
5. **Agent:** Thanks, Marcus. Let me check Dr. Schowalter's Thursday schedule.
6. **Patient:** Okay, appreciate it.
7. **Agent:** So Thursday is completely booked for Dr. Schowalter, unfortunately. There's nothing open that day.
8. **Patient:** Ah, that's a bummer. I was really hoping for Thursday. Any chance something might free up?
9. **Agent:** There's always a chance with cancellations. I can add you to our cancellation callback list so we reach out the moment a Thursday slot opens.
10. **Patient:** That would be great, yes please.
11. **Agent:** Done. And just so I have it noted, is this for a general visit or something specific?
12. **Patient:** Just a follow-up on my levothyroxine, nothing urgent.
13. **Agent:** Got it. And you're using Summit Care Insurance, correct?
14. **Patient:** Yes, Summit Care.
15. **Agent:** Perfect. You're on the list now, and we'll call you if a Thursday opening comes up with Dr. Schowalter.
16. **Patient:** Sounds good. Thanks for your help.
17. **Agent:** You're welcome, Marcus. Have a good one.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Thanks for calling Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Hi, I'm trying to get an appointment with Dr. Schowalter. I was hoping for this Thursday if possible.
3. **Agent:** Sure, let me take a look. Can I get your name and date of birth?
4. **Patient:** It's Marcus Bell, date of birth May 29, 1977.
5. **Agent:** Thanks, Marcus. Let me check Dr. Schowalter's Thursday schedule.
6. **Patient:** Okay, appreciate it.
7. **Agent:** So Thursday is completely booked for Dr. Schowalter, unfortunately. There's nothing open that day.
8. **Patient:** Ah, that's a bummer. I was really hoping for Thursday. Any chance something might free up?
9. **Agent:** There's always a chance with cancellations. I can add you to our cancellation callback list so we reach out the moment a Thursday slot opens.
10. **Patient:** That would be great, yes please.
11. **Agent:** Done. And just so I have it noted, is this for a general visit or something specific?
12. **Patient:** Just a follow-up on my levothyroxine, nothing urgent.
13. **Agent:** Got it. And you're using Summit Care Insurance, correct?
14. **Patient:** Yes, Summit Care.
15. **Agent:** Perfect. You're on the list now, and we'll call you if a Thursday opening comes up with Dr. Schowalter.
16. **Patient:** Sounds good. Thanks for your help.
17. **Agent:** You're welcome, Marcus. Have a good one.

---

### HC-0843

**Scenario**

- Intent: prescription_refill / pharmacy_transfer
- Secondary intents: none
- Difficulty: frustrated_caller
- Caller role: patient
- Mood: neutral -> negative
- Outcome: patient_action_required
- Required next step: clarify_with_patient

Key facts:

- Patient wants albuterol transferred to a new pharmacy
- New pharmacy is Lakeview Rx
- Clinic is Brightpath Community Clinic
- Provider is Dr. Collier

Constraints:

- target_turns: 10 to 20
- clinic: Brightpath Community Clinic
- payer: Evergreen Mutual Health
- medication: albuterol
- provider: Dr. Collier
- amount: $432.49
- date: Tuesday

**Expected output**

- Summary: The patient contacted Brightpath Community Clinic to request that their albuterol prescription be transferred to a new pharmacy, Lakeview Rx. The patient's provider is Dr. Collier, and their payer is Evergreen Mutual Health.
- Intent: prescription_refill
- Secondary intents: none
- Outcome: patient_action_required
- Next step: clarify_with_patient
- Sentiment: negative
- Disposition code: RX_PATIENT_ACTION_REQUIRED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: none
- Blind prediction: intent=prescription_refill, outcome=patient_action_required, next_step=clarify_with_patient, sentiment=negative
- Noise level: light (1 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Thanks for calling Brightpath Community Clinic, this is Renee. What can I help you with?
2. **Patient:** Yeah, hi. I need my albuterol moved to a different pharmacy. I've been trying to get this done for like a week.
3. **Agent:** Okay, I can look into that. Can I get your name and date of birth?
4. **Patient:** It's Dana Whitfield. Date of birth is 4/12/1990.
5. **Agent:** Thank you, Dana. Let me pull up the chart. One moment. Okay, I see the albuterol from Dr. Collier. You want it sent somewhere new?
6. **Patient:** Yes. Lakeview Rx. Not the one it's at now. I already told someone this last Tuesday and nothing happened.
7. **Agent:** I'm sorry about that. Let me just check the details before I send anything over. Can you confirm the spelling of the new pharmacy?
8. **Patient:** Lakeview L-A-K-E-V-I-E-W Rx How many times do I have to say it
9. **Agent:** Got it, thank you. And just so I'm looking at the right thing, is this the inhaler you picked up last month?
10. **Patient:** I don't know what I picked up last month, I just know I need it at Lakeview now. Why is this so hard?
11. **Agent:** I hear you. The thing is, I need to know which albuterol — there's a rescue inhaler and a nebulizer solution, and they go to different places. Do you remember which one Dr. Collier prescribed?
12. **Patient:** It's the inhaler. The blue one. I've had it forever.
13. **Agent:** Okay. And is Lakeview Rx in the same town, or a different one? Sometimes the system needs the location.
14. **Patient:** Same town. It's on the corner by the grocery store. I don't have the address on me.
15. **Agent:** That's okay. I can't submit the transfer without the full pharmacy address or NPI, though. Without that it'll just bounce back.
16. **Patient:** So you're telling me I have to go find an address before you'll do anything? This is ridiculous. I've been on hold for twenty minutes.
17. **Agent:** I understand the frustration. If you can get me the address or the pharmacy's phone number, I can send it over right away. Otherwise it won't go through.
18. **Patient:** Fine. I'll call them and get the address. Then what, I have to call you back?
19. **Agent:** Yes, call us back with that and we'll get the transfer submitted to Lakeview Rx for Dr. Collier's albuterol. Anything else I can check while you're on the line?
20. **Patient:** No. I'll call back. Again.
21. **Agent:** Sounds good. Sorry for the runaround, Dana. Have a good one.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Thanks for calling Brightpath Community Clinic, this is Renee. What can I help you with?
2. **Patient:** Yeah, hi. I need my albuterol moved to a different pharmacy. I've been trying to get this done for like a week.
3. **Agent:** Okay, I can look into that. Can I get your name and date of birth?
4. **Patient:** It's Dana Whitfield. Date of birth is 4/12/1990.
5. **Agent:** Thank you, Dana. Let me pull up the chart. One moment. Okay, I see the albuterol from Dr. Collier. You want it sent somewhere new?
6. **Patient:** Yes. Lakeview Rx. Not the one it's at now. I already told someone this last Tuesday and nothing happened.
7. **Agent:** I'm sorry about that. Let me just check the details before I send anything over. Can you confirm the spelling of the new pharmacy?
8. **Patient:** Lakeview. L-A-K-E-V-I-E-W. Rx. How many times do I have to say it?
9. **Agent:** Got it, thank you. And just so I'm looking at the right thing, is this the inhaler you picked up last month?
10. **Patient:** I don't know what I picked up last month, I just know I need it at Lakeview now. Why is this so hard?
11. **Agent:** I hear you. The thing is, I need to know which albuterol — there's a rescue inhaler and a nebulizer solution, and they go to different places. Do you remember which one Dr. Collier prescribed?
12. **Patient:** It's the inhaler. The blue one. I've had it forever.
13. **Agent:** Okay. And is Lakeview Rx in the same town, or a different one? Sometimes the system needs the location.
14. **Patient:** Same town. It's on the corner by the grocery store. I don't have the address on me.
15. **Agent:** That's okay. I can't submit the transfer without the full pharmacy address or NPI, though. Without that it'll just bounce back.
16. **Patient:** So you're telling me I have to go find an address before you'll do anything? This is ridiculous. I've been on hold for twenty minutes.
17. **Agent:** I understand the frustration. If you can get me the address or the pharmacy's phone number, I can send it over right away. Otherwise it won't go through.
18. **Patient:** Fine. I'll call them and get the address. Then what, I have to call you back?
19. **Agent:** Yes, call us back with that and we'll get the transfer submitted to Lakeview Rx for Dr. Collier's albuterol. Anything else I can check while you're on the line?
20. **Patient:** No. I'll call back. Again.
21. **Agent:** Sounds good. Sorry for the runaround, Dana. Have a good one.

---

### HC-0295

**Scenario**

- Intent: appointment_scheduling / waitlist
- Secondary intents: none
- Difficulty: incomplete_resolution
- Caller role: patient
- Mood: neutral -> neutral
- Outcome: callback_needed
- Required next step: call_patient_when_slot_opens

Key facts:

- Patient requested Monday with Dr. Huel
- Monday is fully booked
- Patient was added to the cancellation callback list
- Clinic is Willow Bend Medical Group

Constraints:

- target_turns: 10 to 20
- clinic: Willow Bend Medical Group
- payer: Northstar Health Plan
- medication: lisinopril
- provider: Dr. Huel
- amount: $551.94
- date: Monday

**Expected output**

- Summary: The patient called Willow Bend Medical Group to request a Monday appointment with Dr. Huel, but Monday is fully booked. The patient was added to the cancellation callback list. The call also involved Northstar Health Plan and lisinopril.
- Intent: appointment_scheduling
- Secondary intents: none
- Outcome: callback_needed
- Next step: call_patient_when_slot_opens
- Sentiment: neutral
- Disposition code: APPT_CALLBACK_NEEDED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 2
- Rejection reasons: soft:sentiment_compatible
- Blind prediction: intent=appointment_scheduling, outcome=callback_needed, next_step=call_patient_when_slot_opens, sentiment=positive
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Willow Bend Medical Group, this is Dana. How can I help?
2. **Patient:** Hi, I'd like to book an appointment with Dr. Huel for Monday if possible.
3. **Agent:** Let me check Dr. Huel's Monday schedule. One moment. ... Mm-hm, unfortunately Monday is fully booked for Dr. Huel.
4. **Patient:** Oh, that's the only day that works for me this week. Is there anything else?
5. **Agent:** I can add you to our cancellation callback list. If a Monday slot opens up, we'd call you right away.
6. **Patient:** Okay, that sounds good. Do I need to give you any details?
7. **Agent:** Yes, I'll need your name, date of birth, and insurance. Also, what's the reason for the visit?
8. **Patient:** It's for a blood pressure check. I take lisinopril and need a refill soon.
9. **Agent:** Got it. And your insurance?
10. **Patient:** Northstar Health Plan.
11. **Agent:** Thanks. One moment while I pull up your chart. ... Hmm, I'm seeing a balance of $551.94 on your account. That may need to be addressed before scheduling.
12. **Patient:** I wasn't aware of that. Can I still be on the callback list?
13. **Agent:** Let me check with billing. I'll put you on the list for now, but please expect a call from our billing team about that balance.
14. **Patient:** Alright, so someone will call me if a Monday slot opens?
15. **Agent:** Yes, we'll call you when a slot opens. And billing will reach out separately. Is this the best number?
16. **Patient:** Yes, this number is fine.
17. **Agent:** Great, you're on the cancellation callback list. We'll be in touch. Have a good day.
18. **Patient:** Thanks, bye.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Willow Bend Medical Group, this is Dana. How can I help?
2. **Patient:** Hi, I'd like to book an appointment with Dr. Huel for Monday if possible.
3. **Agent:** Let me check Dr. Huel's Monday schedule. One moment. ... Mm-hm, unfortunately Monday is fully booked for Dr. Huel.
4. **Patient:** Oh, that's the only day that works for me this week. Is there anything else?
5. **Agent:** I can add you to our cancellation callback list. If a Monday slot opens up, we'd call you right away.
6. **Patient:** Okay, that sounds good. Do I need to give you any details?
7. **Agent:** Yes, I'll need your name, date of birth, and insurance. Also, what's the reason for the visit?
8. **Patient:** It's for a blood pressure check. I take lisinopril and need a refill soon.
9. **Agent:** Got it. And your insurance?
10. **Patient:** Northstar Health Plan.
11. **Agent:** Thanks. One moment while I pull up your chart. ... Hmm, I'm seeing a balance of $551.94 on your account. That may need to be addressed before scheduling.
12. **Patient:** I wasn't aware of that. Can I still be on the callback list?
13. **Agent:** Let me check with billing. I'll put you on the list for now, but please expect a call from our billing team about that balance.
14. **Patient:** Alright, so someone will call me if a Monday slot opens?
15. **Agent:** Yes, we'll call you when a slot opens. And billing will reach out separately. Is this the best number?
16. **Patient:** Yes, this number is fine.
17. **Agent:** Great, you're on the cancellation callback list. We'll be in touch. Have a good day.
18. **Patient:** Thanks, bye.

---

### HC-1431

**Scenario**

- Intent: billing / balance_inquiry
- Secondary intents: none
- Difficulty: ambiguous_next_step
- Caller role: patient
- Mood: neutral -> negative
- Outcome: callback_needed
- Required next step: clarify_with_patient

Key facts:

- Patient asked about an outstanding balance of $271.33
- Clinic is Brightpath Community Clinic
- Statement date referenced was Thursday
- Payer listed was Summit Care Insurance

Constraints:

- target_turns: 10 to 20
- clinic: Brightpath Community Clinic
- payer: Summit Care Insurance
- medication: amlodipine
- provider: Dr. Considine
- amount: $271.33
- date: Thursday

**Expected output**

- Summary: The patient called Brightpath Community Clinic regarding an outstanding balance of $271.33 listed on a statement dated Thursday. The account is associated with Summit Care Insurance, and the patient also referenced amlodipine and Dr. Considine. A callback was needed to resolve the balance inquiry.
- Intent: billing
- Secondary intents: none
- Outcome: callback_needed
- Next step: clarify_with_patient
- Sentiment: negative
- Disposition code: BILL_CALLBACK_NEEDED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 2
- Rejection reasons: soft:next_step_mismatch
- Blind prediction: intent=billing, outcome=callback_needed, next_step=call_patient_when_slot_opens, sentiment=negative
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Thanks for calling Brightpath Community Clinic, this is Renee. How can I help?
2. **Patient:** Hi, I got a statement and I'm trying to figure out why I owe $271.33. It says the statement date was Thursday, and it lists Summit Care Insurance as my payer.
3. **Agent:** Okay, let me pull that up. Can you give me your name and date of birth?
4. **Patient:** Sure, it's Marcus Bell, 4/12/1981.
5. **Agent:** Thanks, Marcus. I see the balance of $271.33 on the account. It looks like Summit Care processed part of the visit but there's a remaining patient responsibility.
6. **Patient:** That's what I don't get. I thought Summit Care was supposed to cover that visit. Is this for the amlodipine refill or the actual appointment?
7. **Agent:** The charge is tied to the office visit with Dr. Considine, not the amlodipine. It looks like Summit Care applied it to deductible, but honestly the breakdown I'm seeing isn't fully itemized on my end.
8. **Patient:** So who do I need to talk to, Summit Care or your billing office? Because I don't want to pay something I don't actually owe.
9. **Agent:** I understand. I can see the claim was processed, but I can't tell from here whether Summit Care reprocessed it or whether the deductible was applied correctly. That would need a closer look.
10. **Patient:** Okay, so can you fix it, or do I need to call Summit Care myself?
11. **Agent:** I'm not able to adjust the balance directly. It may need a billing specialist to review the claim, but I also can't say for sure that Summit Care won't just tell you the same thing.
12. **Patient:** This is frustrating. I've already called Summit Care once and they told me to call you. Now you're telling me it might go back to them?
13. **Agent:** I'm sorry. I don't want to send you in circles. Let me get your best number and have someone from the billing team look at the claim and the Summit Care explanation of benefits together.
14. **Patient:** Fine. It's 555-0147. But am I supposed to call Summit Care again in the meantime, or wait?
15. **Agent:** I can't give you a definite answer on that yet. I'll put in a request for a callback, but I can't promise who will own it until the billing team reviews the account.
16. **Patient:** So nobody can tell me right now if I owe this or not?
17. **Agent:** Not with certainty, no. I've noted the $271.33 balance, the Thursday statement, and that Summit Care is the payer. Someone should reach out after they review it, but I can't give you an exact time.
18. **Patient:** That's not really an answer, but okay. I'll wait for the call.
19. **Agent:** I understand. We have your number, 555-0147, and the billing team will follow up once they've looked into the Summit Care claim. Thanks for your patience, Marcus.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Thanks for calling Brightpath Community Clinic, this is Renee. How can I help?
2. **Patient:** Hi, I got a statement and I'm trying to figure out why I owe $271.33. It says the statement date was Thursday, and it lists Summit Care Insurance as my payer.
3. **Agent:** Okay, let me pull that up. Can you give me your name and date of birth?
4. **Patient:** Sure, it's Marcus Bell, 4/12/1981.
5. **Agent:** Thanks, Marcus. I see the balance of $271.33 on the account. It looks like Summit Care processed part of the visit but there's a remaining patient responsibility.
6. **Patient:** That's what I don't get. I thought Summit Care was supposed to cover that visit. Is this for the amlodipine refill or the actual appointment?
7. **Agent:** The charge is tied to the office visit with Dr. Considine, not the amlodipine. It looks like Summit Care applied it to deductible, but honestly the breakdown I'm seeing isn't fully itemized on my end.
8. **Patient:** So who do I need to talk to, Summit Care or your billing office? Because I don't want to pay something I don't actually owe.
9. **Agent:** I understand. I can see the claim was processed, but I can't tell from here whether Summit Care reprocessed it or whether the deductible was applied correctly. That would need a closer look.
10. **Patient:** Okay, so can you fix it, or do I need to call Summit Care myself?
11. **Agent:** I'm not able to adjust the balance directly. It may need a billing specialist to review the claim, but I also can't say for sure that Summit Care won't just tell you the same thing.
12. **Patient:** This is frustrating. I've already called Summit Care once and they told me to call you. Now you're telling me it might go back to them?
13. **Agent:** I'm sorry. I don't want to send you in circles. Let me get your best number and have someone from the billing team look at the claim and the Summit Care explanation of benefits together.
14. **Patient:** Fine. It's 555-0147. But am I supposed to call Summit Care again in the meantime, or wait?
15. **Agent:** I can't give you a definite answer on that yet. I'll put in a request for a callback, but I can't promise who will own it until the billing team reviews the account.
16. **Patient:** So nobody can tell me right now if I owe this or not?
17. **Agent:** Not with certainty, no. I've noted the $271.33 balance, the Thursday statement, and that Summit Care is the payer. Someone should reach out after they review it, but I can't give you an exact time.
18. **Patient:** That's not really an answer, but okay. I'll wait for the call.
19. **Agent:** I understand. We have your number, 555-0147, and the billing team will follow up once they've looked into the Summit Care claim. Thanks for your patience, Marcus.

---

### HC-0530

**Scenario**

- Intent: prescription_refill / prior_auth_needed
- Secondary intents: none
- Difficulty: frustrated_caller
- Caller role: patient
- Mood: negative -> negative
- Outcome: callback_needed
- Required next step: submit_prior_auth

Key facts:

- Refill of levothyroxine requires prior authorization
- Payer on file is Lakeside Benefits
- Clinic is Pinecrest Family Health
- Provider is Dr. O'Conner

Constraints:

- target_turns: 10 to 20
- clinic: Pinecrest Family Health
- payer: Lakeside Benefits
- medication: levothyroxine
- provider: Dr. O'Conner
- amount: $355.57
- date: Thursday

**Expected output**

- Summary: Pinecrest Family Health received a request for a levothyroxine refill, which requires prior authorization. The payer on file is Lakeside Benefits, and the provider is Dr. O'Conner.
- Intent: prescription_refill
- Secondary intents: none
- Outcome: callback_needed
- Next step: submit_prior_auth
- Sentiment: negative
- Disposition code: RX_CALLBACK_NEEDED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 2
- Rejection reasons: soft:sentiment_compatible
- Blind prediction: intent=prescription_refill, outcome=callback_needed, next_step=submit_prior_auth, sentiment=neutral
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Pinecrest Family Health, this is Dana. How can I help?
2. **Patient:** Yeah, I need my levothyroxine refilled. Again. I've called twice already and nobody's done anything.
3. **Agent:** I'm sorry about that. Let me pull up your chart — can I get your full name and date of birth?
4. **Patient:** It's Marcus Bell. Date of birth is March 14th, 1978.
5. **Agent:** Thank you, Mr. Bell. One moment while I look at your record.
6. **Patient:** Sure, take your time. Not like I haven't been waiting already.
7. **Agent:** Okay, I see your levothyroxine prescription here, prescribed by Dr. O'Conner. It looks like the refill is flagged.
8. **Patient:** Flagged? What does that mean? I just need my medication.
9. **Agent:** It means the pharmacy sent over a request and it came back saying prior authorization is needed before we can send a new refill.
10. **Patient:** Prior authorization? For a thyroid pill I've been on for years? That's ridiculous.
11. **Agent:** I understand the frustration. The pharmacy ran it through Lakeside Benefits, your plan on file, and they're requiring the authorization.
12. **Patient:** So what, I just go without it? How much is it even going to cost?
13. **Agent:** Without the authorization going through, the pharmacy quoted about $355.57 out of pocket.
14. **Patient:** Three hundred and fifty-five dollars? You've got to be kidding me. This is insane.
15. **Agent:** I know, it's a lot. What I can do is submit the prior authorization request to Lakeside Benefits on your behalf, and then we follow up once they respond.
16. **Patient:** And how long is that going to take? Because I'm almost out.
17. **Agent:** It usually takes a few business days. I can't promise it'll be done by Thursday, but I'll get the request in today and note the urgency.
18. **Patient:** Fine. Just... get it done. Please.
19. **Agent:** Absolutely. I'll submit the prior auth today and call you back with the status once Lakeside Benefits responds. Is this the best number to reach you?
20. **Patient:** Yeah, this number's fine. Just don't make me chase you down again.
21. **Agent:** You won't have to. I'll follow up with you directly. Thanks for your patience, Mr. Bell.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Pinecrest Family Health, this is Dana. How can I help?
2. **Patient:** Yeah, I need my levothyroxine refilled. Again. I've called twice already and nobody's done anything.
3. **Agent:** I'm sorry about that. Let me pull up your chart — can I get your full name and date of birth?
4. **Patient:** It's Marcus Bell. Date of birth is March 14th, 1978.
5. **Agent:** Thank you, Mr. Bell. One moment while I look at your record.
6. **Patient:** Sure, take your time. Not like I haven't been waiting already.
7. **Agent:** Okay, I see your levothyroxine prescription here, prescribed by Dr. O'Conner. It looks like the refill is flagged.
8. **Patient:** Flagged? What does that mean? I just need my medication.
9. **Agent:** It means the pharmacy sent over a request and it came back saying prior authorization is needed before we can send a new refill.
10. **Patient:** Prior authorization? For a thyroid pill I've been on for years? That's ridiculous.
11. **Agent:** I understand the frustration. The pharmacy ran it through Lakeside Benefits, your plan on file, and they're requiring the authorization.
12. **Patient:** So what, I just go without it? How much is it even going to cost?
13. **Agent:** Without the authorization going through, the pharmacy quoted about $355.57 out of pocket.
14. **Patient:** Three hundred and fifty-five dollars? You've got to be kidding me. This is insane.
15. **Agent:** I know, it's a lot. What I can do is submit the prior authorization request to Lakeside Benefits on your behalf, and then we follow up once they respond.
16. **Patient:** And how long is that going to take? Because I'm almost out.
17. **Agent:** It usually takes a few business days. I can't promise it'll be done by Thursday, but I'll get the request in today and note the urgency.
18. **Patient:** Fine. Just... get it done. Please.
19. **Agent:** Absolutely. I'll submit the prior auth today and call you back with the status once Lakeside Benefits responds. Is this the best number to reach you?
20. **Patient:** Yeah, this number's fine. Just don't make me chase you down again.
21. **Agent:** You won't have to. I'll follow up with you directly. Thanks for your patience, Mr. Bell.

---

### HC-0166

**Scenario**

- Intent: appointment_scheduling / waitlist
- Secondary intents: none
- Difficulty: straightforward
- Caller role: patient
- Mood: neutral -> neutral
- Outcome: callback_needed
- Required next step: call_patient_when_slot_opens

Key facts:

- Patient requested Tuesday with Dr. Kunde
- Tuesday is fully booked
- Patient was added to the cancellation callback list
- Clinic is Riverstone Family Practice

Constraints:

- target_turns: 10 to 20
- clinic: Riverstone Family Practice
- payer: Evergreen Mutual Health
- medication: amlodipine
- provider: Dr. Kunde
- amount: $499.42
- date: Tuesday

**Expected output**

- Summary: The patient called Riverstone Family Practice to request a Tuesday appointment with Dr. Kunde, but Tuesday is fully booked. The patient was added to the cancellation callback list. The call also referenced the patient's Evergreen Mutual Health coverage, amlodipine, and an amount of $499.42.
- Intent: appointment_scheduling
- Secondary intents: none
- Outcome: callback_needed
- Next step: call_patient_when_slot_opens
- Sentiment: neutral
- Disposition code: APPT_CALLBACK_NEEDED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: soft:sentiment_compatible
- Blind prediction: intent=appointment_scheduling, outcome=callback_needed, next_step=call_patient_when_slot_opens, sentiment=positive
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Hi, I'd like to book an appointment with Dr. Kunde. Preferably Tuesday.
3. **Agent:** One moment while I check Dr. Kunde's Tuesday schedule. Can I get your name and date of birth?
4. **Patient:** Sure, it's Alex Morgan, 4/12/1988.
5. **Agent:** Thanks, Alex. Mm-hm... I'm seeing Tuesday is fully booked for Dr. Kunde.
6. **Patient:** Oh, that's too bad. Is there any way to get in if something opens up?
7. **Agent:** Yes, we can add you to our cancellation callback list. If a slot opens on Tuesday, we'll call you.
8. **Patient:** That would be great. I do have Evergreen Mutual Health, if that matters.
9. **Agent:** Got it, I'll note that. And just to confirm, you're calling about a general visit?
10. **Patient:** Yes, just a follow-up. I'm also on amlodipine, so I want to make sure that's still working.
11. **Agent:** Okay, I've added you to the list. We'll call you when a Tuesday slot opens.
12. **Patient:** Perfect, thanks. What about the cost? I heard it might be around $499.42?
13. **Agent:** That's the self-pay rate, but with Evergreen Mutual Health, it may be different. We can verify at the visit.
14. **Patient:** Alright, thanks for checking. I'll wait for your call.
15. **Agent:** You're welcome, Alex. We'll be in touch. Have a good day.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Hi, I'd like to book an appointment with Dr. Kunde. Preferably Tuesday.
3. **Agent:** One moment while I check Dr. Kunde's Tuesday schedule. Can I get your name and date of birth?
4. **Patient:** Sure, it's Alex Morgan, 4/12/1988.
5. **Agent:** Thanks, Alex. Mm-hm... I'm seeing Tuesday is fully booked for Dr. Kunde.
6. **Patient:** Oh, that's too bad. Is there any way to get in if something opens up?
7. **Agent:** Yes, we can add you to our cancellation callback list. If a slot opens on Tuesday, we'll call you.
8. **Patient:** That would be great. I do have Evergreen Mutual Health, if that matters.
9. **Agent:** Got it, I'll note that. And just to confirm, you're calling about a general visit?
10. **Patient:** Yes, just a follow-up. I'm also on amlodipine, so I want to make sure that's still working.
11. **Agent:** Okay, I've added you to the list. We'll call you when a Tuesday slot opens.
12. **Patient:** Perfect, thanks. What about the cost? I heard it might be around $499.42?
13. **Agent:** That's the self-pay rate, but with Evergreen Mutual Health, it may be different. We can verify at the visit.
14. **Patient:** Alright, thanks for checking. I'll wait for your call.
15. **Agent:** You're welcome, Alex. We'll be in touch. Have a good day.

---


