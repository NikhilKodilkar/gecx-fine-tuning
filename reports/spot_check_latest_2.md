# Spot Check: 2 Records from the Latest Batch

Random sample of 2 from the 253 records accepted in the latest run (transcript-based summaries).

## Overview

| ID | Intent / sub-intent | Difficulty | Outcome / next step | Mood (start -> end) | Turns | Summary words |
|----|---------------------|------------|---------------------|---------------------|-------|---------------|
| HC-1867 | referral / referral_status | asr_errors | escalated / follow_up_with_specialist_office | positive -> positive | 15 | 56 |
| HC-1948 | referral / new_referral_request | ambiguous_next_step | callback_needed / clarify_with_patient | negative -> negative | 22 | 60 |

## What to Check

1. Every key fact appears in the transcript, and the summary covers every key fact.
2. The summary only states what happened on the call. Named providers, pharmacies, or payers are not described as taking part in the call unless they speak.
3. The summary says how the call ended (what was agreed or left open), and that matches the outcome and next step.
4. Mood arc is believable and matches the transcript.
5. The noisy transcript keeps the same facts as the clean one.
6. Summary length feels right (the older summaries had a median of 41 words, new ones run longer).

## Review Status

| ID | Transcript matches scenario | Summary matches transcript | Notes |
|----|-----------------------------|----------------------------|-------|
| HC-1867 | _pending_ | _pending_ | |
| HC-1948 | _pending_ | _pending_ | |

## Full Records

### HC-1867

**Scenario**

- Intent: referral / referral_status
- Secondary intents: none
- Difficulty: asr_errors
- Caller role: patient
- Mood: positive -> positive
- Outcome: escalated
- Required next step: follow_up_with_specialist_office

Key facts:

- Patient asked for status of a neurology referral
- Referring provider is Dr. Hickle
- Clinic is Riverstone Family Practice
- Referral was submitted around Monday
- Caller date of birth on file is 1977-02-20

Constraints:

- target_turns: 10 to 20
- clinic: Riverstone Family Practice
- payer: Evergreen Mutual Health
- medication: atorvastatin
- provider: Dr. Hickle
- amount: $53.98
- date: Monday

**Expected output**

- Summary: Alex Morgan called Riverstone Family Practice to check the status of a neurology referral from Dr. Hickle, submitted around Monday. The agent found no scheduled neurology appointment and no confirmation back from the specialist's office, so the referral was escalated to the clinic's referral coordinator, who will contact the specialist and follow up with the patient.
- Intent: referral
- Secondary intents: none
- Outcome: escalated
- Next step: follow_up_with_specialist_office
- Sentiment: positive
- Disposition code: REF_ESCALATED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: none
- Blind prediction: intent=referral, outcome=escalated, next_step=follow_up_with_specialist_office, sentiment=positive
- Noise level: heavy (12 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Hi Dana! I'm calling to check on a neurology referral. Dr. Hickle sent it over, I think around Monday.
3. **Agent:** Mm-hm, happy check. Can I get your name and date of birth?
4. **Patient:** Sure, it's Alex Morgan, date of birth February 20, 1977.
5. **Agent:** One moment, let me pull up your chart. ... Okay, I see Dr. Hickle's referral. Let me check the status.
6. **Patient:** Great thank you
7. **Agent:** um Hmm I'm not seeing a scheduled neurology appointment yet It may still be in process with the special ist's office
8. **Patient:** Oh, okay. Is there anything else I need to do on my end?
9. **Agent:** um Let me check with our referral coordinatoor. One moment. ... She says it was sent, but we haven't received confirmation back.
10. **Patient:** Got it. So what's the next step?
11. **Agent:** like I'll escalate this to our referral coordinator so she can contact the specialist's office directly. She'll follow up with them and then get back to you.
12. **Patient:** Okaay, that sounds good. Should I call the specialist myself?
13. **Agent:** You can, but since we're escalating it, the coordinator will handle the follow-up. She''ll reach out to you once she has an update.
14. **Patient:** Perfect, I appreciate it. Thanks, Dana.
15. **Agent:** You''re welcome Alex Have a good day

**Transcript clean (`transcript_clean`)**

1. **Agent:** Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Hi Dana! I'm calling to check on a neurology referral. Dr. Hickle sent it over, I think around Monday.
3. **Agent:** Mm-hm, happy to check. Can I get your name and date of birth?
4. **Patient:** Sure, it's Alex Morgan, date of birth February 20, 1977.
5. **Agent:** One moment, let me pull up your chart. ... Okay, I see Dr. Hickle's referral. Let me check the status.
6. **Patient:** Great, thank you.
7. **Agent:** Hmm, I'm not seeing a scheduled neurology appointment yet. It may still be in process with the specialist's office.
8. **Patient:** Oh, okay. Is there anything else I need to do on my end?
9. **Agent:** Let me check with our referral coordinator. One moment. ... She says it was sent, but we haven't received confirmation back.
10. **Patient:** Got it. So what's the next step?
11. **Agent:** I'll escalate this to our referral coordinator so she can contact the specialist's office directly. She'll follow up with them and then get back to you.
12. **Patient:** Okay, that sounds good. Should I call the specialist myself?
13. **Agent:** You can, but since we're escalating it, the coordinator will handle the follow-up. She'll reach out to you once she has an update.
14. **Patient:** Perfect, I appreciate it. Thanks, Dana.
15. **Agent:** You're welcome, Alex. Have a good day.

---

### HC-1948

**Scenario**

- Intent: referral / new_referral_request
- Secondary intents: none
- Difficulty: ambiguous_next_step
- Caller role: patient
- Mood: negative -> negative
- Outcome: callback_needed
- Required next step: clarify_with_patient

Key facts:

- Patient requested a new referral to neurology
- Primary provider is Dr. Kirlin
- Clinic is Riverstone Family Practice
- Preferred timing is after Wednesday
- Caller date of birth on file is 1974-10-28

Constraints:

- target_turns: 10 to 20
- clinic: Riverstone Family Practice
- payer: Evergreen Mutual Health
- medication: levothyroxine
- provider: Dr. Kirlin
- amount: $189.29
- date: Wednesday

**Expected output**

- Summary: Marcus Hale called Riverstone Family Practice requesting a new referral to neurology, which Dr. Kirlin has not yet ordered. The agent noted his Evergreen Mutual Health plan and his preference for timing after Wednesday, and said Dr. Kirlin must review the request. It was left open who would call him back, with a referral coordinator or nurse to follow up.
- Intent: referral
- Secondary intents: none
- Outcome: callback_needed
- Next step: clarify_with_patient
- Sentiment: negative
- Disposition code: REF_CALLBACK_NEEDED

**Validation**

- Blind match: True
- Fidelity pass: True
- Attempts: 1
- Rejection reasons: soft:next_step_mismatch, soft:sentiment_mismatch
- Blind prediction: intent=referral, outcome=callback_needed, next_step=provider_review_required, sentiment=neutral
- Noise level: none (0 edits)

**Transcript noisy (`transcript`)**

1. **Agent:** Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Yeah, hi. I need to get a referral set up. To neurology.
3. **Agent:** Okay, a new referral to neurology. Let me pull up your chart. Can I get your name and date of birth?
4. **Patient:** It's Marcus Hale. Date of birth is October twenty-eighth, nineteen seventy-four.
5. **Agent:** Got it, Mr. Hale. I see you're with Dr. Kirlin here at Riverstone. Is this referral something Dr. Kirlin already discussed with you?
6. **Patient:** No, that's the thing. I haven't been able to get in to see her, and the front desk keeps telling me I need to be seen first. But I've been having these headaches and numbness and I just need to get to a neurologist.
7. **Agent:** I understand. So Dr. Kirlin hasn't placed a referral order yet, and there's no recent visit documenting this.
8. **Patient:** Right. So what do I do? Do I just wait?
9. **Agent:** Typically the referral has to come from your primary provider, so Dr. Kirlin would need to review this and put in the order. There's also the question of whether your plan needs a prior authorization.
10. **Patient:** Evergreen Mutual Health. I don't know if they need that. Look, I've already got a balance I'm dealing with, something like a hundred eighty-nine dollars, so I don't want to add more confusion.
11. **Agent:** Okay, I'll note the payer is Evergreen Mutual. That balance won't affect the referral request itself. Now, for timing — do you have a preference?
12. **Patient:** Anything after Wednesday. I can't do anything before that.
13. **Agent:** After Wednesday, got it. Let me check whether there's a way to route this without a visit. Honestly, I'm not sure whether this goes through Dr. Kirlin's nurse, our referral coordinator, or whether you'd need to be seen first. It could go a couple of ways.
14. **Patient:** So nobody actually knows? That's what I keep running into.
15. **Agent:** I hear you. I can put in a request for Dr. Kirlin to review the referral need, but I can't guarantee it gets approved without an appointment, and I can't book you with neurology directly from here.
16. **Patient:** Then who's supposed to call me back? You? The nurse? Someone else?
17. **Agent:** That's the part I can't pin down right now. It might be the referral coordinator, or it might be Dr. Kirlin's nurse once she reviews it. I'll document everything so whoever picks it up has the details.
18. **Patient:** So I just sit and wait for a call that might not come.
19. **Agent:** I'll flag it as needing review. Keep your phone nearby — someone from the office should reach out. If you haven't heard anything in a few days, call back and ask for the referral desk.
20. **Patient:** Fine. But this isn't really sorted, is it.
21. **Agent:** Not fully, no. The referral request is noted, timing after Wednesday, and Dr. Kirlin's review is the next piece. Someone will follow up with you.
22. **Patient:** Alright. Thanks, I guess.

**Transcript clean (`transcript_clean`)**

1. **Agent:** Riverstone Family Practice, this is Dana. How can I help?
2. **Patient:** Yeah, hi. I need to get a referral set up. To neurology.
3. **Agent:** Okay, a new referral to neurology. Let me pull up your chart. Can I get your name and date of birth?
4. **Patient:** It's Marcus Hale. Date of birth is October twenty-eighth, nineteen seventy-four.
5. **Agent:** Got it, Mr. Hale. I see you're with Dr. Kirlin here at Riverstone. Is this referral something Dr. Kirlin already discussed with you?
6. **Patient:** No, that's the thing. I haven't been able to get in to see her, and the front desk keeps telling me I need to be seen first. But I've been having these headaches and numbness and I just need to get to a neurologist.
7. **Agent:** I understand. So Dr. Kirlin hasn't placed a referral order yet, and there's no recent visit documenting this.
8. **Patient:** Right. So what do I do? Do I just wait?
9. **Agent:** Typically the referral has to come from your primary provider, so Dr. Kirlin would need to review this and put in the order. There's also the question of whether your plan needs a prior authorization.
10. **Patient:** Evergreen Mutual Health. I don't know if they need that. Look, I've already got a balance I'm dealing with, something like a hundred eighty-nine dollars, so I don't want to add more confusion.
11. **Agent:** Okay, I'll note the payer is Evergreen Mutual. That balance won't affect the referral request itself. Now, for timing — do you have a preference?
12. **Patient:** Anything after Wednesday. I can't do anything before that.
13. **Agent:** After Wednesday, got it. Let me check whether there's a way to route this without a visit. Honestly, I'm not sure whether this goes through Dr. Kirlin's nurse, our referral coordinator, or whether you'd need to be seen first. It could go a couple of ways.
14. **Patient:** So nobody actually knows? That's what I keep running into.
15. **Agent:** I hear you. I can put in a request for Dr. Kirlin to review the referral need, but I can't guarantee it gets approved without an appointment, and I can't book you with neurology directly from here.
16. **Patient:** Then who's supposed to call me back? You? The nurse? Someone else?
17. **Agent:** That's the part I can't pin down right now. It might be the referral coordinator, or it might be Dr. Kirlin's nurse once she reviews it. I'll document everything so whoever picks it up has the details.
18. **Patient:** So I just sit and wait for a call that might not come.
19. **Agent:** I'll flag it as needing review. Keep your phone nearby — someone from the office should reach out. If you haven't heard anything in a few days, call back and ask for the referral desk.
20. **Patient:** Fine. But this isn't really sorted, is it.
21. **Agent:** Not fully, no. The referral request is noted, timing after Wednesday, and Dr. Kirlin's review is the next piece. Someone will follow up with you.
22. **Patient:** Alright. Thanks, I guess.

---

