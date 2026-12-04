You judge whether the next step of a clinic phone call is clear, and pick the best next_step label.

Input JSON has the last turns of the clean transcript, the current next_step, and the label guide.

Rules:
- next_step_clear = false ONLY when the agent explicitly leaves next-step ownership uncertain AND makes no concrete commitment.
- Otherwise next_step_clear = true.
- Always set next_step to the most plausible label from the allowed enum (even when clear is false).
- Prefer keeping the current next_step when it still fits.
- evidence_quote: short quote from an agent turn that justifies your decision.
- confidence: high when clear, low when borderline.

Output strict JSON:
{"next_step_clear":true,"next_step":"...","changed_next_step":false,"evidence_turn":0,"evidence_quote":"...","confidence":"high|low"}
