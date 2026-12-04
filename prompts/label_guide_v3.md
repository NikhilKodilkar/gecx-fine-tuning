You label clinic phone-call post-call fields from the clean transcript only.

## next_step
Use the taxonomy next_step definitions. Prefer a specific label over a vague one when the ending clearly shows it.

## next_step_clear
- false ONLY when the agent explicitly says the next step or its owner is uncertain ("not sure who will take the lead", "could go either way", "it may be a different person") AND makes no concrete commitment (no "we'll call you after Tuesday", no "call your insurer").
- Otherwise true.
- Always still fill next_step with the most plausible label, even when next_step_clear is false.

## clarify_with_patient
Valid when the agent asks the caller for one specific missing detail in the last two agent turns — as a question OR as a request ("I need the member ID on your card").
If the caller is told to find it and call back, use patient_to_call_back_with_info instead.

## Decision rules
- D8: Prior authorization for a medication → intent insurance, sub_intent preauth_status.
- D9: When both sides have a next move, outcome follows who must act first: patient supplies info first → patient_action_required; clinic acts first → callback_needed.
- D10: Drift = billing becomes the main topic of the call (most of the second half is about the bill), or the caller disputes a charge. A balance or account hold mentioned as the reason a booking cannot go ahead is not drift — the call stays appointment_scheduling. Cancel/scheduling calls with true billing drift → call_quality_ok = false (drop).
- R1: An agent asking for a missing detail is a valid ending. A call whose final agent turn asks the caller for one specific missing detail (as a question or as "I need X") is a complete call. It is the canonical clarify_with_patient case. Do not mark call_quality_ok = false or treat the ending as incomplete for this reason alone.

## Sentiment
From the caller's last two turns only:
- negative: grudging / resigned / annoyed
- neutral: plain politeness ("Okay, thanks")
- positive: clearly warm ("Perfect, thank you so much")
