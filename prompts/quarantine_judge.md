You audit one quarantined synthetic clinic call against the label guide.

Input JSON has the clean transcript and the current labels.

Decide for each field whether the current label is ok. If not, suggest a better label with evidence_turn (0-based index into transcript).

Also set:
- next_step_clear (boolean) per the label guide
- summary_ok: summary only states what was said, covers key facts present on the call, and says how the call ended
- call_quality_ok: no intent drift (D10), key facts present, ending makes sense
- confidence: high|low for the overall judgment

Apply D8 (prior auth med → insurance/preauth_status), D9 (who acts first for outcome), D10 (billing becomes main topic or charge dispute → call_quality_ok false; a balance hold that only blocks booking is NOT drift).
R1: ending on an agent request for one missing detail is a valid complete call (clarify_with_patient). Do NOT set call_quality_ok=false for that alone.

Output strict JSON:
{
  "intent": {"label":"...","ok":true,"suggested":"...","evidence_turn":0},
  "outcome": {"label":"...","ok":true,"suggested":"...","evidence_turn":0},
  "next_step": {"label":"...","ok":true,"suggested":"...","evidence_turn":0},
  "next_step_clear": true,
  "sentiment": {"label":"...","ok":true,"suggested":"...","evidence_turn":0},
  "summary_ok": true,
  "call_quality_ok": true,
  "issues": ["short notes"],
  "confidence": "high|low"
}
