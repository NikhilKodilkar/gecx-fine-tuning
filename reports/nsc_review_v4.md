# NSC review v4

79 low-confidence `next_step_clear` judgements for Nikhil.
Do not change records until decisions return (follow-up check_id `NSC-H`).

## HC-0433

- split: `train`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `true`
- evidence: "Just remember it isn't confirmed until that clarification happens."

### Last 6 turns
1. **patient**: Okay. And if she can't call, can I do it for her?
2. **agent**: You can, as long as she's given you permission to discuss her care. Either way, someone needs to touch base before the slot is finalized.
3. **patient**: Alright, I'll talk to her and figure out who's calling.
4. **agent**: That sounds good. I'll note the request for Dr. Parker, follow-up care, Wednesday preferred. Just remember it isn't confirmed until that clarification happens.
5. **patient**: Got it. Thanks for your help.
6. **agent**: You're welcome. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0435

- split: `pending`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Honestly, I'm not sure who's going to grab this. I can note it down, but I don't know if it'll be me or the billing side or Dr. Dicki's nurse who follows up."

### Last 6 turns
1. **patient**: Is somebody going to call him, or do I need to call back, or what?
2. **agent**: Honestly, I'm not sure who's going to grab this. I can note it down, but I don't know if it'll be me or the billing side or Dr. Dicki's nurse who follows up.
3. **patient**: That's... not really an answer. So nothing's booked?
4. **agent**: Nothing's booked yet, no. I'm going to leave a note for the team to look at the balance and the metformin question, and then somebody should reach out about a Tuesday slot. But I can't promise when.
5. **patient**: Okay, so I guess I'll tell him to wait for a call. That's kind of frustrating, but fine.
6. **agent**: I understand. I'll get that note in today.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0436

- split: `pending`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "someone from the clinic should follow up with you. I just can't say exactly who or when."

### Last 6 turns
1. **patient**: And then someone calls me back? Who exactly is going to call me?
2. **agent**: That's the part I'm not clear on. It could be the billing office, or it could be the nursing desk. I'll flag it for both, but I can't promise which one reaches out first.
3. **patient**: So I'm just supposed to wait and hope somebody calls? That's frustrating. I called to book an appointment, not to get bounced around.
4. **agent**: I hear you, and I'm sorry. The best I can tell you is that your request for a Wednesday follow-up with Dr. Murray is noted, along with the balance question, and someone from the clinic should follow up with you. I just can't say exactly who or when.
5. **patient**: Okay. I guess I'll wait for a call. But I'm not happy about this.
6. **agent**: I understand, Casey. I've got your number on file, so keep an eye out. Thanks for your patience.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0439

- split: `val`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `false`
- evidence: "Right, it could go either way. If you call scheduling and they say there's nothing, then the flag route would be the backup."

### Last 6 turns
1. **agent**: Right, it could go either way. If you call scheduling and they say there's nothing, then the flag route would be the backup. But before any of that — and this is important — you'd need to check with your mother first about whether Friday is really the day she wants, since you mentioned she had other questions about her medication.
2. **patient**: I mean, she told me Friday. But fine, I'll ask her again.
3. **agent**: Yeah, just confirm with her, and then you can decide whether to call scheduling or have me put the flag in. Either way, nothing's booked yet, so don't count on Friday until someone confirms it with you.
4. **patient**: Okay. So I talk to her, and then... I guess I call back?
5. **agent**: That'd be the way, yeah. Or call the scheduling line — whichever. Sorry I can't just pin it down for you today.
6. **patient**: Alright. I'll talk to her and figure out what to do next. Thanks, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0440

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Someone should get back to you, though I can't say exactly who or when."

### Last 6 turns
1. **agent**: I know, and I'm sorry. Let me at least get your callback number so whoever picks this up can reach you.
2. **patient**: Fine. It's 555-0147.
3. **agent**: Got it. So to recap — you're looking for a routine checkup with Dr. Nicolas, ideally a Tuesday, and I'm flagging the schedule issue for follow-up. Someone should get back to you, though I can't say exactly who or when.
4. **patient**: Should I call back if I don't hear anything?
5. **agent**: Honestly, that might be the safest thing. I'd give it a couple days and then check in, because I don't want this to just sit there.
6. **patient**: Alright. I'll wait to hear from someone. Thanks, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0446

- split: `train`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `true`
- evidence: "It might be worth checking with either the front desk or the nursing line, just to be safe."

### Last 6 turns
1. **agent**: Honestly, I can't promise that. The front desk doesn't automatically get notified when the review is done.
2. **patient**: So I need to be the one to follow up.
3. **agent**: It might be worth checking with either the front desk or the nursing line, just to be safe. I'd hate for the Friday slots to fill up while it's pending.
4. **patient**: Alright, I'll try calling back before Friday.
5. **agent**: Sounds good, Karen. Sorry I couldn't set it up right now. Is there anything else I can help with?
6. **patient**: No, that's all. Thanks.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0448

- split: `pending`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Honestly I'm not sure who picks it up — it might be our front desk lead, or it could route to billing first."

### Last 6 turns
1. **patient**: Okay, and who's going to call me? Like, is that you, or billing, or the nurse?
2. **agent**: Honestly I'm not sure who picks it up — it might be our front desk lead, or it could route to billing first. I'll put the note in and it should get to the right person.
3. **patient**: Alright. And should I call back if I don't hear anything?
4. **agent**: You can, but give it a day or two. The note will be in your chart either way, so whoever calls will know it's about the Thursday follow-up with Dr. Aufderhar.
5. **patient**: Okay, that works. Thanks for checking.
6. **agent**: You're welcome, Marissa. Someone will be in touch about that Thursday visit.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0450

- split: `train`
- next_step: `provider_review_required`
- next_step_clear: `false`
- evidence: "Possibly. It's not fully clear who will handle it first. I'll document everything."

### Last 6 turns
1. **patient**: Okay. And what about the amlodipine refill? I'm almost out.
2. **agent**: That would need a provider review. I'll add it to the same note, but you may need to follow up with the nurse line.
3. **patient**: So I might need to call back for that too?
4. **agent**: Possibly. It's not fully clear who will handle it first. I'll document everything.
5. **patient**: Alright, I'll wait to hear. Thanks.
6. **agent**: Thanks, Jamie. Have a good day.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0455

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I'll flag that too, but I can't say when you'll hear back. It may be a different person."

### Last 6 turns
1. **patient**: Should I call back if I don't hear anything?
2. **agent**: You can, but I'm not sure who will be handling it — scheduling or the nurse line. I'll leave a note either way.
3. **patient**: Okay. And the albuterol?
4. **agent**: I'll flag that too, but I can't say when you'll hear back. It may be a different person.
5. **patient**: Alright. I'll keep the Tuesday one for now. Thanks.
6. **agent**: Thanks for calling. Someone should follow up, but if not, give us a ring.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0457

- split: `train`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `false`
- evidence: "Honestly, either could work. If you call back, we can look at what's open. If she asks Dr. Grimes on Friday, he can note it too, but that might be later than you'd like."

### Last 6 turns
1. **patient**: Okay. Should I call you back, or should I just mention it to Dr. Grimes at the visit?
2. **agent**: Honestly, either could work. If you call back, we can look at what's open. If she asks Dr. Grimes on Friday, he can note it too, but that might be later than you'd like.
3. **patient**: I don't want to leave it to chance. But I also don't want to move it without her agreeing to the new day.
4. **agent**: Understood. I'll leave a note that you're checking with her about a weekday morning and the possible fee. Just keep in mind nothing is changed yet.
5. **patient**: Alright. So I'll talk to her tonight and then figure out the next step.
6. **agent**: Sounds good. Have a good evening.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0459

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Honestly, I'm not sure who will take the lead. I'll flag it for billing, but you may want to follow up if you don't hear by tomorrow."

### Last 6 turns
1. **patient**: I'd rather not call. Can you have someone call me back?
2. **agent**: I'll note it, but I can't promise when they'll call. You might also need to call us to finalize the reschedule after they confirm.
3. **patient**: So will someone call me, or do I need to call you?
4. **agent**: Honestly, I'm not sure who will take the lead. I'll flag it for billing, but you may want to follow up if you don't hear by tomorrow.
5. **patient**: Alright, I'll wait for a call. Thanks for your help.
6. **agent**: You're welcome. Have a good day.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0460

- split: `pending`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `true`
- evidence: "you might want to check with Summit Care in the meantime"

### Last 6 turns
1. **patient**: That's vague. Who's actually going to fix this?
2. **agent**: Honestly, I'm not sure whose queue it lands in. I'll put a note on your chart about the Thursday morning preference and the balance question, but you might want to check with Summit Care in the meantime.
3. **patient**: So I should call them, and also maybe call you back?
4. **agent**: That would probably help. I can't guarantee the Tuesday slot stays open while this is pending, so keep an eye on it.
5. **patient**: Fine. I'll call Summit Care and then follow up. Thanks, I guess.
6. **agent**: Sounds good. Take care, Dana.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0467

- split: `pending`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Someone should follow up, though I can't say exactly when or from which desk."

### Last 6 turns
1. **agent**: What I can do is log the cancellation request and flag the account so the right person sees it. But I can't promise you a specific time or who exactly will reach out.
2. **patient**: That's not an answer. Do I need to call back, or are you calling me?
3. **agent**: I'd say keep an eye out for a call, but if you don't hear anything, it wouldn't hurt to check back with us. I know that's vague — I'm sorry.
4. **patient**: Fine. Just make sure it's noted that I want Thursday cancelled. I'm not paying anything today and I'm not rescheduling.
5. **agent**: I've got it noted: cancellation requested for Thursday with Dr. Thiel, no replacement appointment, account flagged for review. Someone should follow up, though I can't say exactly when or from which desk.
6. **patient**: Unbelievable. Alright, I'll wait to hear something.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0476

- split: `test_iid`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `true`
- evidence: "I'd suggest you call back and confirm it went through — and decide whether you want a message sent to Dr. Greenfelder about the metformin."

### Last 6 turns
1. **patient**: That's a little confusing. So who do I need to talk to?
2. **agent**: That's the part I can't pin down for you. It could be the front desk, it could be the nurse, and it may just get handled without you doing anything. I'd rather not promise you one person when I'm not sure.
3. **patient**: All right, I'll figure it out. Is there anything I should do in the meantime?
4. **agent**: If you want the cancellation to stick without a reschedule, I'd suggest you call back and confirm it went through — and decide whether you want a message sent to Dr. Greenfelder about the metformin. Otherwise, you may see a reminder for Friday and wonder if it's still on.
5. **patient**: Okay. I'll call back and sort out who I need to talk to. Thanks, Dana.
6. **agent**: You're welcome, Mr. Bell. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0485

- split: `pending`
- next_step: `call_patient_when_slot_opens`
- next_step_clear: `false`
- evidence: "Honestly, either could work. I can't say which one the office will handle first, so it may be best for her to call in and ask directly."

### Last 6 turns
1. **patient**: So should I have her call the nurse about the gabapentin, or should she call about the Thursday list first?
2. **agent**: Honestly, either could work. I can't say which one the office will handle first, so it may be best for her to call in and ask directly.
3. **patient**: All right. So nothing is scheduled for Thursday, and she's just on the callback list?
4. **agent**: Correct. No confirmed Thursday appointment. She's on the cancellation callback list, and someone may reach out if there's an opening.
5. **patient**: I'll talk to her and figure out what she wants to do next.
6. **agent**: Sounds good. Have her call us if she has questions about the list or the balance.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0494

- split: `train`
- next_step: `call_patient_when_slot_opens`
- next_step_clear: `true`
- evidence: "that's kind of up to you. You could call back and check, or... I mean, the list is the main thing we have for Thursday."

### Last 6 turns
1. **agent**: Um... that's kind of up to you. You could call back and check, or... I mean, the list is the main thing we have for Thursday.
2. **patient**: So nobody's actually responsible for letting me know? I'm supposed to just hope?
3. **agent**: I've noted you on the list, Mr. Whitfield. That's the process we have. If a slot opens, someone from the desk would try to reach you.
4. **patient**: Try. Okay. So I should just keep an eye on my phone and call back if I hear nothing.
5. **agent**: That would probably be the safest thing, yes. Sorry I can't do more for Thursday.
6. **patient**: Yeah. Alright. I'll figure it out.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0929

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "someone should get back to you. But I can't promise who or when."

### Last 6 turns
1. **agent**: What I can do is put in a message for the care team to look at the refill and the account note together, and someone should get back to you. But I can't promise who or when.
2. **patient**: That's the same thing they told me last time. Fine — but if nobody calls by tomorrow, I'm calling back and asking for a manager.
3. **agent**: That's fair. I'll note that you called and that he's out of medication. Is this the best number to reach you?
4. **patient**: Yeah, this number. Just make sure they actually call.
5. **agent**: I'll put the message in now. Thanks for calling, and sorry for the runaround.
6. **patient**: Yeah. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0933

- split: `test_iid`
- next_step: `route_to_nurse`
- next_step_clear: `false`
- evidence: "I'd say try the portal once more tonight, and if it errors again, call the nursing line and reference the note I'm leaving. But I can't promise either one gets it done before you run out."

### Last 6 turns
1. **patient**: This is really frustrating. So nobody's actually handling it right now?
2. **agent**: I wish I could give you a straight answer. The note I leave might get seen, or the portal request might be the faster route — it depends on which queue gets to it first, and I honestly can't tell you which that'll be.
3. **patient**: So I might call back tomorrow and still be in the same spot.
4. **agent**: Possibly, yeah. I'd say try the portal once more tonight, and if it errors again, call the nursing line and reference the note I'm leaving. But I can't promise either one gets it done before you run out.
5. **patient**: Alright. I'll try the portal again, I guess. This is the third time though.
6. **agent**: I know. I'm sorry, Marcus. The note's in there now, so at least there's a record either way.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0937

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `false`
- evidence: "You can ask for the refill desk, but I'm not sure who's covering it on Wednesday. It may be the nurse line or it may route back to me."

### Last 6 turns
1. **agent**: Honestly, either could work. I can put a note in the chart, but I can't promise who will follow up first.
2. **patient**: That's a little confusing. Is there a specific person I should ask for when I call back?
3. **agent**: You can ask for the refill desk, but I'm not sure who's covering it on Wednesday. It may be the nurse line or it may route back to me.
4. **patient**: Alright. So I'll call Greenleaf and see what they say, and then figure out next steps from there.
5. **agent**: That sounds reasonable. Just keep your phone handy in case anyone reaches out.
6. **patient**: Okay, thanks. I'll start with the pharmacy.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0940

- split: `test_iid`
- next_step: `route_to_nurse`
- next_step_clear: `true`
- evidence: "If you don't hear anything by Thursday, give us a call. And check with Greenleaf about a bridge supply."

### Last 6 turns
1. **patient**: Will you call me either way?
2. **agent**: I'll leave the note, but I can't promise who will reach out or when. It might be the nurse, or the front desk, or Dr. Langworth herself. Do you want to leave a preferred number?
3. **patient**: Yes, it's 555-0147. So I just wait?
4. **agent**: For now, yes. If you don't hear anything by Thursday, give us a call. And check with Greenleaf about a bridge supply.
5. **patient**: Alright, thanks. I'll do that.
6. **agent**: You're welcome. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0946

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "There's a chance it goes to Dr. Daugherty's team and a chance it goes to the refill desk, and I can't say which just yet."

### Last 6 turns
1. **patient**: Sure, it's 555-0142. Is there a time frame I should expect?
2. **agent**: Honestly, I don't want to give you a wrong window. There's a chance it goes to Dr. Daugherty's team and a chance it goes to the refill desk, and I can't say which just yet.
3. **patient**: Hmm, okay. That's a little vague, but I get it. Should I check back if I don't hear anything?
4. **agent**: You can, though I'd give it a little time first. Either way, your number's on file now, so someone should be in touch about the metformin.
5. **patient**: Alright, I'll keep an eye out. Thanks for checking.
6. **agent**: You're welcome, Dennis. Take care, and we'll be in contact.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0948

- split: `train`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `false`
- evidence: "Honestly, either could work. If you find out he's out, you can call us back, or you could have the pharmacy fax over a request. I don't want to promise a callback and have it slip."

### Last 6 turns
1. **agent**: That's one option. Or he could check his bottle and tell us exactly how many he has left. If he's truly out, Dr. Strosin may want to see him before writing anything.
2. **patient**: So do I need to call you back after I talk to him, or does somebody call me?
3. **agent**: Honestly, either could work. If you find out he's out, you can call us back, or you could have the pharmacy fax over a request. I don't want to promise a callback and have it slip.
4. **patient**: That's not super clear, but fine. Let me go ask him how many he's got and what Lakeview told him last time.
5. **agent**: That sounds good. Once you know, we can figure out whether it's a refill request or an appointment.
6. **patient**: Alright, I'll talk to him and then decide who to call. Thanks.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0950

- split: `train`
- next_step: `route_to_nurse`
- next_step_clear: `false`
- evidence: "I'll flag it as time-sensitive so it's more likely someone reaches out, but I can't promise who will own the follow-up."

### Last 6 turns
1. **patient**: So do I call back, or does someone call me?
2. **agent**: That's the part I'm not sure about — the message goes into the pool, so it might be a call back or it might just get addressed without one.
3. **patient**: That's frustrating. I don't want to run out and then be stuck.
4. **agent**: I understand. I'll flag it as time-sensitive so it's more likely someone reaches out, but I can't promise who will own the follow-up.
5. **patient**: Alright. I'll keep an eye on my phone, but I might still call back if I don't hear anything.
6. **agent**: That's fine. I've got the note in for Dr. Spencer's team, and I've included that you use Cornerstone Pharmacy. Someone should review the fill timing and get back to you.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0957

- split: `train`
- next_step: `provider_review_required`
- next_step_clear: `false`
- evidence: "I'm putting the note in now, but the review will be with Dr. Waelchi's team. After that it depends on what they find."

### Last 6 turns
1. **agent**: I'll flag it for follow-up. I can't promise a specific time, but someone should reach out once they've sorted out the fill history.
2. **patient**: Should I call the pharmacy myself in the meantime, or wait to hear from you?
3. **agent**: Honestly, I'm not sure which is faster. It might help to check with Lakeview Rx about whether anything is waiting for you, but the refill itself has to come from here.
4. **patient**: That's not really an answer. So who's actually handling this — you, the doctor, or the pharmacy?
5. **agent**: I'm putting the note in now, but the review will be with Dr. Waelchi's team. After that it depends on what they find.
6. **patient**: Fine. I'll wait to hear something, but this is frustrating.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0958

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `false`
- evidence: "Right now I can't say for certain who owns the next step. The safest thing is for you to follow up with the pharmacy and also keep an eye out for a message from us."

### Last 6 turns
1. **patient**: That's pretty vague. I'm the one who's going to run out of medication.
2. **agent**: I hear you, and I'm sorry. What I can suggest is that you check with Greenleaf Drugstore too, since sometimes they can tell you if a partial fill or a cash price is possible.
3. **patient**: So I'm supposed to call the pharmacy, and maybe wait for someone here, and nobody can tell me which one will actually fix it?
4. **agent**: Right now I can't say for certain who owns the next step. The safest thing is for you to follow up with the pharmacy and also keep an eye out for a message from us.
5. **patient**: Fine. I'll call Greenleaf, but this is frustrating. If nothing comes through, I'll have to figure something out myself.
6. **agent**: I've documented your request for the amlodipine refill and the too-soon flag, Marcus. Please do follow up on your end, since I can't guarantee when or if this gets resolved from our side.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0959

- split: `train`
- next_step: `provider_review_required`
- next_step_clear: `false`
- evidence: "Honestly, I'm not sure yet. It could be the nurse line, or it might route to the prior authorization desk if the plan blocks it."

### Last 6 turns
1. **agent**: The $535.90 was likely because of how it was billed under Blue Peak Coverage. If Dr. Harris approves an early refill, the pharmacy would run it again and the price could be different.
2. **patient**: Okay, so who actually calls me back? You or the doctor?
3. **agent**: Honestly, I'm not sure yet. It could be the nurse line, or it might route to the prior authorization desk if the plan blocks it. I'll put in the request, but I can't guarantee who owns it from there.
4. **patient**: That's not super clear, but fine. Just make sure someone does.
5. **agent**: I'll note that you're requesting the refill and that you're unsure of your last dose date. If you find the bottle, call us back with that date and it'll be faster. Otherwise, keep an eye out for a call from the clinic.
6. **patient**: Alright. Thanks, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0960

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Honestly, I'm not sure yet. It might be the nurse or the front desk. But we'll need to speak with him directly before anything moves forward."

### Last 6 turns
1. **patient**: That's fine. Can you make sure they have my number? It's 555-0147.
2. **agent**: Got it. I'll note that you're asking about transferring hydrochlorothiazide to Cornerstone and the $586.45 balance. Someone should follow up after they clarify with your father.
3. **patient**: Should I tell him to expect a call, or should he call you?
4. **agent**: Honestly, I'm not sure yet. It might be the nurse or the front desk. But we'll need to speak with him directly before anything moves forward.
5. **patient**: All right. I'll let him know someone might call. Thanks for your help.
6. **agent**: You're welcome. We'll be in touch as soon as we can.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0962

- split: `val`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "have someone reach out once we sort out the ownership on this. But I can't promise a specific time or who exactly it'll be from."

### Last 6 turns
1. **agent**: I hear you, and I'm sorry. What I can do is put a note in your chart and have someone reach out once we sort out the ownership on this. But I can't promise a specific time or who exactly it'll be from.
2. **patient**: So I just wait? That's not really an answer.
3. **agent**: I know. The best I can do right now is flag it for follow-up. Someone from the clinic should get back to you once we know whether this is a front desk thing or if Dr. Hayes needs to sign off on a new script. Um, is this the best number to reach you at?
4. **patient**: Yeah, this number works. But I really hope someone actually calls me back this time. This has been going on for days.
5. **agent**: I've added the note and your number. Someone will be in touch. Again, sorry for the runaround, Jordan.
6. **patient**: Alright. I'll wait to hear from someone, I guess. Thanks.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0969

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `false`
- evidence: "I'd start with billing, but if they say it's not them, then Lakeview. I wish I could tell you exactly."

### Last 6 turns
1. **patient**: Okay... but will the transfer actually go through?
2. **agent**: That's the thing — I'm not sure if it's on our side or theirs to clear that first. I'll document that you requested Lakeview Rx, and Dr. McClure's office will see it, but someone needs to confirm the balance is resolved before it can be sent.
3. **patient**: So I should call billing? Or Lakeview?
4. **agent**: I'd start with billing, but if they say it's not them, then Lakeview. I wish I could tell you exactly. Either way, the transfer request is noted in your chart.
5. **patient**: Alright. I'll figure it out. Thanks for your help.
6. **agent**: No problem, Morgan. Sorry I couldn't give you a straight answer on that. Have a good one.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0971

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I don't have a time frame. It may be the nurse, or it may be the prescription desk."

### Last 6 turns
1. **agent**: Thank you. I'm going to document this as a request to clarify with the patient and have Dr. Braun's team review the transfer. I can't promise it'll go through today, and I can't say exactly who will call you back yet.
2. **patient**: So someone will call me? When?
3. **agent**: I don't have a time frame. It may be the nurse, or it may be the prescription desk. But your request is in the chart, and someone should reach out. Is this the best number?
4. **patient**: Yes, but this isn't what I expected. I thought you could just send it over.
5. **agent**: I know. I'm sorry it's not simpler. We'll need to clarify with your mom directly before anything changes. I've noted the callback request.
6. **patient**: Okay. I'll wait for the call, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0972

- split: `train`
- next_step: `route_to_nurse`
- next_step_clear: `false`
- evidence: "I'll put a note for the nurse to review, and she may call you. Or she might send it to the pharmacy and they'll call you. I'm not sure which."

### Last 6 turns
1. **agent**: Let me take down your info and I'll have someone from the clinic get back to you. But I can't promise it'll be today. Is this the best number to reach you?
2. **patient**: Yes, this number is fine. But who exactly is going to call me? You or the pharmacy?
3. **agent**: I'll put a note for the nurse to review, and she may call you. Or she might send it to the pharmacy and they'll call you. I'm not sure which.
4. **patient**: That's a little confusing. But okay, I'll wait to hear from someone.
5. **agent**: I'm sorry I can't give you a clearer answer. We'll be in touch as soon as we can. Thanks for your patience, Margaret.
6. **patient**: Alright, thanks, Dana. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0982

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't say for certain who owns the follow-up or when it lands."

### Last 6 turns
1. **patient**: Okay, so nothing's actually happening right now, is what you're saying.
2. **agent**: I'd rather be straight with you — I'm going to document both things, but I can't say for certain who owns the follow-up or when it lands. I'll make sure your number is on the message so whoever picks it up can reach you.
3. **patient**: Alright. I mean, I'm not thrilled, but at least I know where it stands. Just make sure someone calls me, because I'm down to my last few puffs.
4. **agent**: Understood. I'll flag it as urgent on the refill side and note that you have a question about how often you're using it. Is the number on file the best one to reach you?
5. **patient**: Yeah, that's fine. Thanks for at least explaining it.
6. **agent**: Of course. Sorry again for the hold, Marcus. Keep an eye out for a call from us.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0985

- split: `val`
- next_step: `route_to_nurse`
- next_step_clear: `false`
- evidence: "A nurse or Dr. Langosh's team should review it, but I can't give you an exact owner or timeframe."

### Last 6 turns
1. **agent**: I'll be honest, I'm not sure yet whether the nurse will handle the refill or if it goes back to Dr. Langosh. I'm going to escalate this so both pieces get looked at together, but I can't promise who will own the follow-up until the nurse reviews it.
2. **patient**: So what happens now? Do I call back, or do you call me?
3. **agent**: I'm putting in the escalation now. A nurse or Dr. Langosh's team should review it, but I can't give you an exact owner or timeframe. If you haven't heard by end of day tomorrow, call us back and ask for the triage escalation.
4. **patient**: Okay. That's not great, but at least it's something. I'll watch for a call.
5. **agent**: Thanks for your patience. And if the leg aches get worse or you get weakness, seek care sooner. I've noted your question and the refill date.
6. **patient**: Alright. I'll wait to hear. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-0988

- split: `val`
- next_step: `route_to_nurse`
- next_step_clear: `false`
- evidence: "That's the part I can't nail down — it depends on the nurse. I'll transfer you now and she can sort out whether it's a callback or whether Danielle needs to call in."

### Last 6 turns
1. **agent**: Okay, I have a nurse available, but she says she can't really address the dizziness without speaking to Danielle directly, since it's her prescription and her symptoms.
2. **patient**: So what does that mean? Can you transfer me to her?
3. **agent**: I can put you through to the nurse's line now, but honestly the nurse may just tell you the same thing — that Danielle needs to call in herself. Do you want me to transfer you anyway?
4. **patient**: I mean, yes, transfer me. But who's supposed to call who back? Is she going to get a call, or do I have to have her call in?
5. **agent**: That's the part I can't nail down — it depends on the nurse. I'll transfer you now and she can sort out whether it's a callback or whether Danielle needs to call in. Hold on.
6. **patient**: Fine, but this is getting frustrating. Just put me through.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1424

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "It might be the billing office or it might be the insurance side, but someone will let you know."

### Last 6 turns
1. **patient**: Sure, it's 555-0148.
2. **agent**: Got it. I'll note the account that you called about the $199.33 from the Wednesday statement, and that it's related to Anchor Health Assurance. Someone should reach out to you about the next step.
3. **patient**: Okay, so I just wait to hear from someone?
4. **agent**: Yeah, I'll make sure it gets flagged. It might be the billing office or it might be the insurance side, but someone will let you know. Is there anything else I can help with today?
5. **patient**: No, that's it. Thanks.
6. **agent**: Alright, take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1428

- split: `train`
- next_step: `open_billing_dispute`
- next_step_clear: `false`
- evidence: "I just can't promise exactly who or when until they've had a chance to look."

### Last 6 turns
1. **patient**: I suppose. When would that be? I don't want this sitting around.
2. **agent**: Let me take down the best number and a good time to reach you. I'll pass it along today, but I want to be upfront — I'm not sure yet whether it'll be our billing desk or the clinical office that follows up, since the coding question may need Dr. Barton's input.
3. **patient**: Fine. It's the same number on file. Afternoons are better.
4. **agent**: Got it. So I'll note that you're disputing the $684.73 and need a breakdown from Summit Care, and someone will get back to you about it. I just can't promise exactly who or when until they've had a chance to look.
5. **patient**: Alright. I'll wait to hear from someone. Just don't let it get lost.
6. **agent**: I'll flag it before I leave today. If you don't hear anything within a few business days, give us a call back and ask for the billing review on your account.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1429

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "It may be that billing calls you, or it may be that you need to call Blue Peak. I don't want to promise something I can't control."

### Last 6 turns
1. **agent**: That's alright. I'll note the balance and that it's tied to Blue Peak Coverage. I'll flag it so someone can review whether it's a coverage issue or a billing error, and then they'll reach out to you.
2. **patient**: Okay... so just to be clear, am I supposed to do anything in the meantime? Or call anyone?
3. **agent**: I wish I could give you a straight answer on that. It may be that billing calls you, or it may be that you need to call Blue Peak. I don't want to promise something I can't control.
4. **patient**: Alright. Well, as long as someone's looking at it. That's better than nothing.
5. **agent**: Absolutely, I've got it noted. We'll be in touch about the $785.53 balance. Thanks for being patient with me, and I'm glad your mom has you helping her.
6. **patient**: Thanks. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1445

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "But I can't say exactly who's going to call you or when."

### Last 6 turns
1. **agent**: Let me take down your number and the details, and I'll try to get it to the right person. But I can't say exactly who's going to call you or when.
2. **patient**: That's not really reassuring. This is a lot of runaround for eighty bucks.
3. **agent**: I hear you. I'll note the charge, the date, and that you believe Summit Care should have covered part of it. Someone should reach out once it's sorted out on our end.
4. **patient**: Fine. Just make sure they actually call me.
5. **agent**: I'll do my best to flag it. Thanks for your patience, Dana.
6. **patient**: Yeah. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1447

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't give you an exact time because I don't know yet who owns the next step."

### Last 6 turns
1. **patient**: Then what am I supposed to do in the meantime? Just sit on a $376 bill?
2. **agent**: Don't pay it yet. Let me get the details straight and someone will get back to you with a clear answer on whether it's a billing correction or something you need to take up with Evergreen. I'll make sure your number is on the account.
3. **patient**: And when is that going to be? I've heard 'someone will call you' before.
4. **agent**: I can't give you an exact time because I don't know yet who owns the next step. But I'll note that you disputed the $376.11 from Friday and that you believe Evergreen should have covered part of it.
5. **patient**: Fine. Just make sure they actually call me.
6. **agent**: I'll do that. Thanks for your patience, Mr. Bell.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1453

- split: `train`
- next_step: `patient_to_contact_insurer`
- next_step_clear: `false`
- evidence: "The next step would be to get that EOB from Summit Care and then contact our billing office. But I can't say for sure who will handle it after that."

### Last 6 turns
1. **patient**: Alright. So I should call Summit Care, get the EOB, and then call you back? Or should I wait for someone from billing to call me?
2. **agent**: Um, I think either could work, but I'm not sure if billing will reach out automatically. It might be faster if you call them once you have the EOB. But I can't guarantee that.
3. **patient**: That's a little frustrating. I feel like I'm getting the runaround.
4. **agent**: I'm sorry, I wish I could give you a clear answer. I've added a note about the dispute. The next step would be to get that EOB from Summit Care and then contact our billing office. But I can't say for sure who will handle it after that.
5. **patient**: Okay, so I'll call Summit Care and then figure out the rest. Thanks, I guess.
6. **agent**: You're welcome, Alex. Sorry I couldn't do more today. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1463

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I'm not sure yet whether it'll be the billing office or the patient accounts team that picks it up, so I can't tell you exactly who or exactly when."

### Last 6 turns
1. **patient**: Alright, so who's going to call me, and when? Because I don't want this going to collections while I'm waiting.
2. **agent**: I hear you. I'll flag it so it doesn't get sent anywhere while it's being reviewed. But I'll be honest — I'm not sure yet whether it'll be the billing office or the patient accounts team that picks it up, so I can't tell you exactly who or exactly when.
3. **patient**: Hmm. So I'm just supposed to wait and hope somebody calls?
4. **agent**: I know that's not a great answer. What I can do is make sure your note is in the account with your number, and ask that someone reach out about the $190.85. If you don't hear anything in a few days, call us back and ask for billing directly.
5. **patient**: Okay... I guess I'll wait, then. But please make sure it's noted that I called about this.
6. **agent**: It's noted, Marcus. Someone will follow up with you about the payment options for that balance. Thanks for calling.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1464

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `true`
- evidence: "It may be billing, or it may be that they ask you to bring the EOB in when you're next here. I'd say keep an eye out for a call or a letter, and if you don't hear anything within a week or so, you may want to check back in with us directly."

### Last 6 turns
1. **patient**: Alright, that's a little frustrating, but I get it. So I'm basically waiting on billing to figure it out?
2. **agent**: It may be billing, or it may be that they ask you to bring the EOB in when you're next here. I'd say keep an eye out for a call or a letter, and if you don't hear anything within a week or so, you may want to check back in with us directly.
3. **patient**: Okay. So I should probably dig up that EOB from Northstar just in case.
4. **agent**: That wouldn't hurt, honestly. It could speed things up if they ask for it. I'm sorry I can't give you a cleaner answer today.
5. **patient**: No, that's okay, you've been helpful. I'll look for the paperwork and keep an eye on my phone.
6. **agent**: Sounds good, Dana. Thanks for calling Silver Oak, and we'll be in touch one way or another.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1466

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't give you an exact time since I don't know who's picking it up, but I'll flag it as a callback request today so it's in the queue."

### Last 6 turns
1. **patient**: And who's calling me back? Is that you, or billing, or the supervisor?
2. **agent**: Honestly, I'm not certain yet who owns it — it could be billing, or it could need a supervisor's sign-off first. Either way, the note will have your name, the balance, the visit date, and your number, so you won't have to start over.
3. **patient**: Alright. When should I expect to hear something?
4. **agent**: I can't give you an exact time since I don't know who's picking it up, but I'll flag it as a callback request today so it's in the queue. If you don't hear anything in a couple of days, call us back and reference this note.
5. **patient**: Okay, that's better than nothing. Thanks, Renee.
6. **agent**: You're welcome, Mr. Hale. We'll be in touch about the payment plan. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1468

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `true`
- evidence: "I can't promise a specific person will own the follow-up until they review it."

### Last 6 turns
1. **agent**: You can call back if you don't hear from them, but I can't promise a specific person will own the follow-up until they review it. I've added your request to the account.
2. **patient**: That's not really clear. Am I supposed to do something or not?
3. **agent**: I understand the confusion. The best thing is to watch for their call, and if you don't hear anything within a few days, follow up with the billing office. They'll need to confirm the plan details with you.
4. **patient**: Fine. I'll keep an eye out. But I'm not happy about this.
5. **agent**: I'm sorry it's been frustrating. I've noted the balance and your request. Is there anything else I can help with today?
6. **patient**: No. I'll wait for the call.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1469

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `false`
- evidence: "But whether billing calls you or you need to call them, I can't say for sure right now."

### Last 6 turns
1. **patient**: So what should I actually do after I hang up with you?
2. **agent**: That's the part I can't fully answer yet. I think the safest thing is for me to note that you're requesting a payment plan for the $273.79 and that your preferred contact is the phone on file. But whether billing calls you or you need to call them, I can't say for sure right now.
3. **patient**: Okay, so nothing is set up yet, and I might need to follow up?
4. **agent**: Right, nothing is confirmed today. I'll put a note on the account about the request, but you may need to reach out to billing yourself to finalize the plan. I'm sorry I can't give you a cleaner answer.
5. **patient**: Alright, I appreciate you being honest about it. I'll keep an eye out and maybe call billing if I don't hear anything.
6. **agent**: That sounds reasonable. Thanks for your patience, Marion. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1473

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I'm not certain yet. I'll put the request in and we'll call you back once we know. It may be billing or it may be me."

### Last 6 turns
1. **patient**: That's not very helpful. I've been going back and forth with Northstar already.
2. **agent**: I'm sorry. I'll mark it urgent and ask billing to clarify. But I want to be honest—I don't have a confirmed turnaround.
3. **patient**: So who is actually going to call me? You or billing?
4. **agent**: I'm not certain yet. I'll put the request in and we'll call you back once we know. It may be billing or it may be me.
5. **patient**: Fine. Just make sure someone does. I still need that statement.
6. **agent**: I've noted it. We'll follow up with you. Thanks for your patience.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1919

- split: `val`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't guarantee who will reach out first, but the note will be in the chart. If you don't hear anything in a couple of days, you may want to check with the neurology office or call us back."

### Last 6 turns
1. **patient**: So I might hear from the coordinator, or I might need to call the neurology office myself? That's not really an answer.
2. **agent**: I know it's frustrating. I can't guarantee who will reach out first, but the note will be in the chart. If you don't hear anything in a couple of days, you may want to check with the neurology office or call us back.
3. **patient**: A couple of days? That's vague. Fine — I'll wait, but if nobody calls, I'm going to have to start making calls myself.
4. **agent**: That's understandable. I've added the note about the referral status and that you're waiting to hear back. Is there anything else I can note for the coordinator?
5. **patient**: No, just that we need to know if it's scheduled or not. Please make sure someone actually looks at it.
6. **agent**: I'll do that. Thanks for calling.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1922

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `true`
- evidence: "I'll send the note today, and if she hasn't heard anything in a few days, calling Dr. Dare's office would be reasonable."

### Last 6 turns
1. **patient**: Okay. So will someone call her, or should I call back?
2. **agent**: I'll put in the request, but I want to be honest — I'm not sure who will own the follow-up, the coordination team or Dr. Dare's office. It may be worth having your mother check with Dr. Dare's office too, since they sent it.
3. **patient**: So it's kind of up in the air right now.
4. **agent**: A bit, yes. I'll send the note today, and if she hasn't heard anything in a few days, calling Dr. Dare's office would be reasonable. I just can't promise a specific callback time from our side.
5. **patient**: Alright, I'll let her know. Thanks for checking.
6. **agent**: You're welcome. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1924

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "What I can do is put a note in your chart and have someone reach out once we figure out which side is holding it up. But I can't promise a time, because I don't know who that would be yet."

### Last 6 turns
1. **patient**: No, I don't know. Dr. Fritsch just said he was referring me and that I'd get a call. That's all I've got.
2. **agent**: Okay. Without knowing which office or whether it was sent electronically or by fax, I can't really trace it from my end right now.
3. **patient**: So nobody can tell me anything today?
4. **agent**: What I can do is put a note in your chart and have someone reach out once we figure out which side is holding it up. But I can't promise a time, because I don't know who that would be yet.
5. **patient**: Fine. I guess I'll wait to hear from someone. Thanks, I suppose.
6. **agent**: You're welcome, Marcus. Sorry I couldn't give you a clearer answer today.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1927

- split: `test_iid`
- next_step: `provider_review_required`
- next_step_clear: `false`
- evidence: "Honestly, I'm not certain which of those will end up owning it — it depends on what they find when they look at the chart. It could be the referral coordinator, it might be the nurse."

### Last 6 turns
1. **patient**: Okay. And who's actually going to call me? Is it you, or the nurse, or the referral desk?
2. **agent**: Honestly, I'm not certain which of those will end up owning it — it depends on what they find when they look at the chart. It could be the referral coordinator, it might be the nurse. I'll note it for the team either way.
3. **patient**: That's a little vague, but alright. I just want to know if I need to be doing something on my end.
4. **agent**: If you can dig up your Northstar card and the name of the cardiology office, that would help whoever follows up move faster. But you don't need to call back tonight — someone should be in touch after the chart gets reviewed.
5. **patient**: Okay. I'll look for the card. Thanks for at least looking into it.
6. **agent**: Of course, Dana. Sorry for the runaround. We'll be in touch once we know more.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1928

- split: `test_iid`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't promise who specifically will follow up or exactly when."

### Last 6 turns
1. **agent**: Honestly, I'm not sure yet. It could be the referral coordinator, or it might be Dr. Ruecker's nurse. Depends on what they find when they look at it.
2. **patient**: So I just wait?
3. **agent**: For now, yes. I'll flag it as urgent since it's already been several days, but I can't promise who specifically will follow up or exactly when. If you don't hear anything by early next week, call back and ask for the referral desk.
4. **patient**: Okay. I guess that's all I can do.
5. **agent**: I'll get that note in right now. Thanks for your patience, Dana.
6. **patient**: Alright, thanks. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1937

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Someone from the clinic should follow up with you to sort out next steps, but I can't say for certain who that will be or give you a firm timeframe."

### Last 6 turns
1. **agent**: That's the plan, but I want to be honest — I'm not sure who will be calling or exactly when. It might be the referral desk, it might be Dr. Kemmer's nurse, and there's a chance billing reaches out first about the $428.21.
2. **patient**: That's a little frustrating. I just want to know what's happening.
3. **agent**: I hear you. I've documented everything — new GI referral, Dr. Kemmer as primary, after Tuesday preferred, Blue Peak Coverage, and the balance. Someone from the clinic should follow up with you to sort out next steps, but I can't say for certain who that will be or give you a firm timeframe.
4. **patient**: Okay. I'll wait to hear from someone, then.
5. **agent**: Yes. If you don't hear anything in a few days, you can call back and ask for the referral coordinator, but I'd start by waiting for that call. Sorry I can't give you a clearer answer today.
6. **patient**: Alright. Thanks.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1938

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't say exactly who will call or when, but I'll make sure it's flagged."

### Last 6 turns
1. **patient**: Yes, that's right.
2. **agent**: Okay. I'm going to pass this along, and someone should follow up with you about next steps. I can't say exactly who will call or when, but I'll make sure it's flagged.
3. **patient**: Alright. So I just wait for a call?
4. **agent**: That's the plan for now. If you don't hear anything, you might want to check with Dr. Hoeger's office too, just in case. I'll note that you'd prefer after Thursday.
5. **patient**: Okay, thanks. I'll keep an eye out.
6. **agent**: Thanks for calling, Casey. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1946

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I'll put a note in the chart asking for a callback, but I can't promise which desk will make it or when."

### Last 6 turns
1. **agent**: Honestly, I'm not sure who will reach out first — it might be Dr. Wolff's nurse, or it might be our referral coordinator. They may call you, or you might need to call back to check.
2. **patient**: That's a little vague. Can you just have someone call me either way?
3. **agent**: I'll put a note in the chart asking for a callback, but I can't promise which desk will make it or when. It could be after Friday.
4. **patient**: Alright. I'll watch for a call.
5. **agent**: Sounds good. And if you don't hear anything by early next week, you might want to call us back and ask for the referral coordinator.
6. **patient**: Okay, thanks.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1949

- split: `train`
- next_step: `provider_review_required`
- next_step_clear: `false`
- evidence: "It's a little up in the air on our end right now."

### Last 6 turns
1. **agent**: I'd say give it a couple of days. If you haven't heard anything, maybe reach out to the referral coordinator directly, but honestly I'm not sure they'll have it yet. It's a little up in the air on our end right now.
2. **patient**: Alright, I guess I'll keep an eye out. Just so I know — is there anything I need to do on my side?
3. **agent**: Not right now. Just keep your phone handy in case someone from the office reaches out. And if you do call back, mention it's about a referral to orthopedics so they can find the note.
4. **patient**: Okay, that works. Thanks for your help.
5. **agent**: Of course. Sorry I can't give you a clearer answer on the timing. We'll be in touch one way or another. Take care.
6. **patient**: Thanks, bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1950

- split: `test_iid`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Honestly, I'm not a hundred percent sure yet — it could be me, or it could be the referral desk."

### Last 6 turns
1. **patient**: Okay, so what happens now? I've got a medication I take — levothyroxine — and I just need to get this sorted.
2. **agent**: I hear you. I don't want to give you a wrong answer. Can I get the best number to reach you, and I'll make sure someone gets back to you about the next step?
3. **patient**: It's 555-0182. But who exactly is calling me back? You or the coordinator?
4. **agent**: Honestly, I'm not a hundred percent sure yet — it could be me, or it could be the referral desk. I'll put in a note so it doesn't fall through.
5. **patient**: Alright. I'll wait to hear back. Just please don't leave me hanging again.
6. **agent**: I'll do my best. We'll be in touch, Marcus.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1953

- split: `val`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `false`
- evidence: "Or call Dr. Nolan's office directly. Either one might work. I know that's not a great answer."

### Last 6 turns
1. **agent**: I can note the chart that you're looking to change specialists, but the actual next move — picking the new provider and confirming coverage — that's on you before anyone here or at Dr. Nolan's can do anything.
2. **patient**: And then I just call back in and start over?
3. **agent**: Or call Dr. Nolan's office directly. Either one might work. I know that's not a great answer.
4. **patient**: No, it's not. But okay — I'll go find a provider first, I guess.
5. **agent**: That's the step to take. Once you have a name, we can look at what happens next.
6. **patient**: Alright. Thanks, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1955

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `false`
- evidence: "I can't say for sure. You may want to check with your mom first, then decide whether to call Dr. King's office or the referral desk."

### Last 6 turns
1. **patient**: Okay. She also takes lisinopril, if that matters for the new doctor.
2. **agent**: Thanks, I'll note that. Honestly, for a specialist change, the next step isn't fully clear on my end. It might be the referral desk, or it might be Dr. King's office.
3. **patient**: So who should we call?
4. **agent**: I can't say for sure. You may want to check with your mom first, then decide whether to call Dr. King's office or the referral desk.
5. **patient**: Alright, we'll talk it over and figure out who to call. Thanks, Dana.
6. **agent**: You're welcome. Have a good one.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1960

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't promise it'll be me or that it'll happen today."

### Last 6 turns
1. **agent**: I hear you. What I can do is note the request and get the details to whoever handles referral changes, but I can't promise it'll be me or that it'll happen today.
2. **patient**: So what am I supposed to do in the meantime? Just wait?
3. **agent**: For now, yeah — I'll flag it, but I can't confirm a new specialist or a time yet. If you don't hear anything in a few days, call back and ask for the referral desk.
4. **patient**: That's... not really an answer, but fine. I guess I'll wait.
5. **agent**: I know it's frustrating. I've got your name and number on the note, so someone should reach out. Thanks for your patience, Dana.
6. **patient**: Yeah. Bye.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1961

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I can't promise a time. I'll put it in the queue, but I don't know if it'll be the referral team or the nurse who calls."

### Last 6 turns
1. **agent**: Thanks for waiting. My lead said to put in a callback request, but the actual change might still need your primary to send a new referral. I'll mark it urgent due to the scheduling issue.
2. **patient**: So will someone call me today or tomorrow?
3. **agent**: I can't promise a time. I'll put it in the queue, but I don't know if it'll be the referral team or the nurse who calls. It could be within 1–2 business days.
4. **patient**: Alright. Just to confirm, you're not booking me with a new specialist now, right?
5. **agent**: Correct, no new appointment today. We'll call you once we know who can handle the change.
6. **patient**: Okay, thanks. I'll wait for the call.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1963

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "That's the part I'm not clear on either. I think the safest thing is for me to get your callback information and have the referral team reach out once they know who owns the change."

### Last 6 turns
1. **patient**: So what am I supposed to do in the meantime?
2. **agent**: That's the part I'm not clear on either. I think the safest thing is for me to get your callback information and have the referral team reach out once they know who owns the change.
3. **patient**: And if they don't call?
4. **agent**: Then you'd need to follow up with us or with Dr. Towne's office, but I can't say for certain which one until the referral team reviews it.
5. **patient**: Okay. I'll wait to hear from someone, but I might call back if I don't.
6. **agent**: That works. I've got your number on file, so someone should be in touch about the specialist change and the authorization. Thanks for your patience.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1964

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "But I honestly can't tell you exactly who will reach out or when — it might be her, it might be Dr. Emard's nurse."

### Last 6 turns
1. **agent**: That's a good point, and I can't verify that for you right now. I'll put that in the note too.
2. **patient**: So will someone call me? Or do I need to call back?
3. **agent**: I'm going to leave a message for the referral coordinator with your name, Dr. Emard's referral, the scheduling issue, and your availability. But I honestly can't tell you exactly who will reach out or when — it might be her, it might be Dr. Emard's nurse.
4. **patient**: That's not really an answer. I need to know if this is getting fixed.
5. **agent**: I understand, and I wish I could give you a definite yes. The best I can do is flag it for review and have someone follow up with you about the next step. Can I confirm the best number to reach you?
6. **patient**: It's the same one I'm calling from. Just make sure someone actually does.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1966

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `true`
- evidence: "I can't guarantee it, no. But it's in the queue now. If you don't hear anything, call us back and ask for records."

### Last 6 turns
1. **agent**: Our records supervisor is out until tomorrow. I can have someone from that team reach out to you, but I can't promise a time.
2. **patient**: This is really frustrating. I've been going in circles.
3. **agent**: I hear you. I've documented the request and the Thursday visit. Someone from records or the front desk should follow up with you to clarify the receiving practice and the release.
4. **patient**: Should should? So I might not hear back at all?
5. **agent**: I can't guarantee it, no. But it's in the queue now. If you don't hear anything, call us back and ask for records.
6. **patient**: Fine. I'll call back, I guess. Thanks for nothing.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1975

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "But I can't promise who or exactly when, since I'm not sure if it's records or the referral team that takes this."

### Last 6 turns
1. **agent**: That would help. But I also want to check whether the referral desk or records handles Dr. Price's transfers, and I can't confirm that right now. Let me get your number and I'll have someone follow up once we know who should process it.
2. **patient**: Sure, it's 555-0147. So someone will call me?
3. **agent**: I'll put in a note for a callback, yes. But I can't promise who or exactly when, since I'm not sure if it's records or the referral team that takes this. It may be tomorrow before we sort out ownership.
4. **patient**: Alright, I'll try to get that fax number too. Just want to make sure it's not going to sit somewhere.
5. **agent**: I understand. I've noted the Thursday visit and that it's related to Dr. Price. Someone should reach out to you to confirm the next step, but I'd also suggest getting that fax number ready in case they ask.
6. **patient**: Okay, thanks. I'll wait for the call.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-1978

- split: `train`
- next_step: `follow_up_with_specialist_office`
- next_step_clear: `false`
- evidence: "I'm not sure if that'll be our records team or Dr. Larson's office. I'll put the request in either way."

### Last 6 turns
1. **patient**: Sure, it's 555-0147. And just so I'm clear — are you sending the records today, or is this still pending?
2. **agent**: It's pending until we get the receiving clinic's info. Once we have that, we can send the records. I'll make sure there's a note on your chart about the Tuesday visit.
3. **patient**: Okay. And will someone call me to confirm once it's sorted, or do I need to check back?
4. **agent**: I'm going to say someone should reach out, but I want to be upfront — I'm not sure if that'll be our records team or Dr. Larson's office. I'll put the request in either way.
5. **patient**: Alright, I'll keep an eye out. Thanks for your help.
6. **agent**: You're welcome, Marcus. We'll be in touch once we know more.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2415

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Honestly, I'm not sure which is best. I'd say wait for the call, but if you don't hear anything, maybe try the billing line."

### Last 6 turns
1. **patient**: Sure, it's 555-0148.
2. **agent**: Thanks. I'll make a note to get this clarified, but I can't promise it'll be resolved before Wednesday. Someone should get back to you once we figure out who handles it.
3. **patient**: Okay, so should I just wait to hear back, or call again?
4. **agent**: Honestly, I'm not sure which is best. I'd say wait for the call, but if you don't hear anything, maybe try the billing line. I'm sorry I can't be more definite.
5. **patient**: Alright, I'll keep an eye out. Thanks, Dana.
6. **agent**: Thanks for your patience, Jordan. We'll be in touch.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2425

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I'm sorry, I really can't promise a specific person or time from here. I'll note that you need the Evergreen Mutual Health coverage checked for the Friday visit with Dr. Schaden."

### Last 6 turns
1. **agent**: I understand. I can't confirm that right now because I can't see the coverage breakdown. This might need the billing desk or the nurse to look at it, honestly.
2. **patient**: So who's going to call me back about this? Because I'm not showing up Friday not knowing.
3. **agent**: Let me get your best number. I'll flag it so someone reaches out, but I want to be upfront — I'm not sure if it'll be billing or the clinical team who follows up.
4. **patient**: It's 555-0148. But you're telling me you don't know who's calling me or when?
5. **agent**: I'm sorry, I really can't promise a specific person or time from here. I'll note that you need the Evergreen Mutual Health coverage checked for the Friday visit with Dr. Schaden.
6. **patient**: Fine. Just make sure somebody actually does. I'll be waiting.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2427

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Someone should follow up to clarify the next step with you."

### Last 6 turns
1. **patient**: Can't you just tell me now? I don't want to show up and get stuck with a huge bill.
2. **agent**: I wish I could. The estimate is there, but the coverage decision isn't. I'll flag it for a callback.
3. **patient**: A callback from who? When?
4. **agent**: I'll mark it for the billing team to reach out, but I can't promise a time. They may need to check with you before contacting Lakeside Benefits.
5. **patient**: So I just wait? This is really frustrating.
6. **agent**: I'm sorry. I've documented your question and the $339.83 estimate. Someone should follow up to clarify the next step with you.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2428

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I'll leave a note for them to call you, but I can't promise when."

### Last 6 turns
1. **patient**: So who should I call first?
2. **agent**: Honestly, I'm not sure who owns that step. I can take your number and have someone get back to you, but it might be faster if you call Anchor yourself.
3. **patient**: Okay, so should I just wait for a call back?
4. **agent**: Let me check with the billing desk... They're not available right now. I'll leave a note for them to call you, but I can't promise when.
5. **patient**: Alright, I'll keep an eye out. Thanks for checking.
6. **agent**: You're welcome. We'll be in touch as soon as we can. Have a good day.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2430

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I think someone from our team should call you back once we sort out whether it's billing or the insurance desk — but I can't promise which one, or exactly when."

### Last 6 turns
1. **agent**: Let me think. I can put the plan name on the account today, but the full update usually needs the ID number. And the balance might need a separate review by billing.
2. **patient**: So is that you, or billing, or somebody else? I'm a little confused about who's handling what.
3. **agent**: That's fair. I'll add what I have now. For the rest, I think someone from our team should call you back once we sort out whether it's billing or the insurance desk — but I can't promise which one, or exactly when.
4. **patient**: Alright, that works. Just call the number you have for me, and I'll grab the card so I can give the member ID when you do.
5. **agent**: Sounds good. So to recap: Lakeside Benefits noted, effective around Wednesday, member name matches, and we'll follow up about the ID number and that balance. Is there anything else today?
6. **patient**: No, that's all. Thanks for your help.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2442

- split: `train`
- next_step: `patient_to_contact_other_party`
- next_step_clear: `false`
- evidence: "it would help if you could check with billing or your new insurer about how that charge should be handled... I'm sorry I can't be more definite."

### Last 6 turns
1. **agent**: I hear you, and I'm sorry. Let me at least get the plan name down so we have it. The member name matches, so that part's easy. But for the balance, I'd hate for you to wait on us if it's actually something you need to bring up with billing yourself.
2. **patient**: So you're not going to tell me which one to do?
3. **agent**: I wish I could give you a clean answer. What I can do is note the plan change, but you may want to check with billing directly about the $830.15, or check whether it should be refiled after Tuesday — I just can't confirm which path applies. I don't want to promise a callback I can't guarantee.
4. **patient**: Okay. So I'm supposed to figure that out on my own?
5. **agent**: At this point, yes — it would help if you could check with billing or your new insurer about how that charge should be handled, and let us know if you need anything else from our side. I'm sorry I can't be more definite.
6. **patient**: Fine. I'll try to sort it out. Thanks, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2443

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "The follow-up ownership isn't clear on my end, so I don't want to tell you it's handled when it isn't."

### Last 6 turns
1. **agent**: I'd call us before Tuesday if you haven't heard. I'll note that you want a callback and that the coverage starts Tuesday. I can't guarantee who will call or exactly when, but it will be in the queue.
2. **patient**: That's not really an answer. So nobody knows if it'll be fixed by Tuesday?
3. **agent**: I understand the frustration. What I can do today is document the new plan, your member name, the Tuesday start date, and request verification. The follow-up ownership isn't clear on my end, so I don't want to tell you it's handled when it isn't.
4. **patient**: Fine. Just make sure someone calls me. If I get a surprise bill at check-in, I'm not going to be happy.
5. **agent**: I've added the callback request and the note about Anchor Health Assurance. If you haven't heard by Monday, call us and reference this request. Is there anything else I can note for the billing team?
6. **patient**: No, that's it. I'll wait for the call.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2451

- split: `train`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "We'll pass it along. It might be billing or the front desk, but someone should reach out."

### Last 6 turns
1. **patient**: It's 555-0148, anytime after 2 p.m.
2. **agent**: Got it. And just to be clear, this is only a network check, not a booked appointment.
3. **patient**: Right, I understand. So someone will call me about the out-of-network question?
4. **agent**: We'll pass it along. It might be billing or the front desk, but someone should reach out.
5. **patient**: Okay, that works. Thanks for your help.
6. **agent**: You're welcome. Have a good day.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2474

- split: `val`
- next_step: `clinic_to_call_back`
- next_step_clear: `true`
- evidence: "I wish I could give you a cleaner answer, but the follow-up on this one is a little split between us and the plan."

### Last 6 turns
1. **patient**: Right, okay. So what's the next step then? I feel like I'm going in a circle here.
2. **agent**: I hear you. Here's what I can do — I'll flag your account with a note that you're questioning the $551.14 from Monday's visit with Dr. Crist, and someone from billing can reach out once they've looked at how the claim was submitted. It might be them, it might be worth you calling Northstar too, I just can't say for certain which one resolves it.
3. **patient**: Alright. And if nobody calls me, what do I do?
4. **agent**: Then I'd say call back and ask for the billing desk directly. I wish I could give you a cleaner answer, but the follow-up on this one is a little split between us and the plan.
5. **patient**: Okay, well, thanks for at least looking at it. I appreciate you being straight with me.
6. **agent**: Of course, Marcus. I've got the note on your chart, so hopefully someone gets back to you soon. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2530

- split: `unassigned_held_out`
- next_step: `none`
- next_step_clear: `false`
- evidence: "Then I'm not sure who picks it up. I'll leave the note, but I can't promise a call. You may need to follow up on your end."

### Last 6 turns
1. **agent**: The realistic option is to try the portal reset yourself from the login page one more time, and if that fails, come in early Wednesday and we'll see if the front desk can print instructions. I'll note the visit needs the link and the login steps.
2. **patient**: And if the reset fails and I can't get in early?
3. **agent**: Then I'm not sure who picks it up. I'll leave the note, but I can't promise a call. You may need to follow up on your end.
4. **patient**: Fine. I'll try the reset and figure out the rest myself. This has been really frustrating.
5. **agent**: I understand. I've documented the link request and the portal problem for Dr. Bahringer's Wednesday visit. Try the reset tonight.
6. **patient**: Yeah. I'll do that. Thanks for nothing, I guess.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-2535

- split: `unassigned_held_out`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "I've got a note started here, and someone should follow up about the video link before Thursday, but I don't have a name or time for that yet."

### Last 6 turns
1. **patient**: So am I supposed to wait for a call, or should I call back if I don't hear anything?
2. **agent**: That's the tricky part. I'd say if you don't hear anything by Wednesday, call back and ask for the telehealth team. But I can't guarantee they'll reach out first, since I'm not sure this lands with them or with the front desk.
3. **patient**: Alright. So no link right now, and I should just keep an eye out.
4. **agent**: Right. I'm sorry I can't be more definite. I've got a note started here, and someone should follow up about the video link before Thursday, but I don't have a name or time for that yet.
5. **patient**: Okay, I'll watch for it. Thanks, Dana.
6. **agent**: You're welcome, Mr. Whitfield. Take care.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-3001

- split: `pending`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `true`
- evidence: "Can you get it and call us back, or should I have the team call you once you have it? Either way, I can't finish the booking or the callback without that number."

### Last 6 turns
1. **patient**: This is frustrating. I just want to get my mom in.
2. **agent**: I understand, and I'm sorry. Here's what I can do. I'm going to have someone from the clinic call you back once we know who needs to review the balance and the follow-up request.
3. **patient**: Someone will call me? When?
4. **agent**: I'll mark it for a callback. Before I do that, I need one thing from you so the right person can pull up her account: can you confirm the member number on her Blue Peak card?
5. **patient**: I don't have the card with me right now.
6. **agent**: That's okay. Can you get it and call us back, or should I have the team call you once you have it? Either way, I can't finish the booking or the callback without that number.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-3028

- split: `pending`
- next_step: `clinic_to_call_back`
- next_step_clear: `false`
- evidence: "Someone will reach out, but I can't say exactly who yet."

### Last 6 turns
1. **agent**: Yes, someone from the clinic will call you back. But before I can pass this along, I need to confirm one thing — do you have your Blue Peak member ID handy?
2. **patient**: I think so, but I don't have it right in front of me.
3. **agent**: That's okay. I'll need that member ID to check the balance and see if it blocks the reschedule. Can you call us back with it, or should we call you?
4. **patient**: Just call me. But I'm not sure who's supposed to call me — you or billing?
5. **agent**: I'll put in the request. Someone will reach out, but I can't say exactly who yet. We'll need that member ID first.
6. **patient**: Fine. Just make sure someone calls me.

Decision: keep / set clear=true / set clear=false / change next_step to ____

## HC-3062

- split: `train`
- next_step: `patient_to_call_back_with_info`
- next_step_clear: `true`
- evidence: "Keep an eye on the portal and call back if you haven't heard anything."

### Last 6 turns
1. **agent**: That would need to be addressed with the provider or the nurse. I can only note it here.
2. **patient**: So nobody's actually handling anything. What am I supposed to do now?
3. **agent**: You'll need to call back to check on the waitlist status, or use the patient portal. I can't tell you who will follow up or exactly when.
4. **patient**: So I have to keep calling. That's the plan?
5. **agent**: Yes, that's what I'd suggest. Keep an eye on the portal and call back if you haven't heard anything.
6. **patient**: This is really frustrating. Fine. I'll call back.

Decision: keep / set clear=true / set clear=false / change next_step to ____
