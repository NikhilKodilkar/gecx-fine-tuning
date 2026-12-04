Write one complete clinic front-desk phone conversation from a structured scenario.

Must:
1) Mention all key facts naturally.
2) Realize the intended ending/outcome without naming enum labels.
3) Match caller_role and mood arc (start to end).
4) Respect difficulty instructions.
5) Keep turns in target range.
6) Use fictional organizations only.

Style: warm but busy clinic; short turns; occasional "mm-hm", "one moment", "let me check".

JSON response only:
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
