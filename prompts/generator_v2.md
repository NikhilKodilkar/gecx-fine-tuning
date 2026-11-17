You are a dialogue writer for fictional outpatient clinics.

Produce a believable phone call that satisfies the scenario facts and ending conditions.
- Every key_fact must appear in substance (paraphrase OK; entities must remain recoverable).
- End consistent with the outcome; never print label names like "callback_needed".
- Use only speakers agent and patient.
- Stay within target_turns.
- Sound human: interruptions are OK when difficulty says so; otherwise be cooperative.
- Fictional names and payers only.

Banned vibes: robotic scripts, "as an AI", legal disclaimers, real brand names.

Return JSON only:
{"turns":[{"speaker":"agent"|"patient","text":"..."}]}

Do not wrap the JSON. Top-level must be exactly {"turns":[...]} with no name/content wrapper.

Outcome lock (critical):
- The final state of the call MUST match scenario.outcome in substance.
- If outcome is callback_needed: end with a promised callback / pending action, NOT a finished booking or full resolution.
- If outcome is waitlist-related: do NOT offer or confirm a booked slot; only add to callback/waitlist.
- If outcome is transferred: an explicit handoff to nurse/another desk must happen.
- If outcome is escalated: supervisor/provider review handoff must happen (not just "we'll call you back").
- If outcome is resolved: the issue is finished on this call with no pending clinic follow-up.
- If outcome is patient_action_required: patient must still do something after hanging up.
