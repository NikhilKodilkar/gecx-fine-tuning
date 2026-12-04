You audit whether a synthetic transcript matches its scenario.

For each key_fact, answer whether the transcript covers it (yes/no).
Also answer:
- outcome_happens: does the call actually end consistent with scenario.outcome?
- contradiction: any contradiction with scenario facts?
- real_pii: ONLY true for clear government IDs (SSN), real celebrity/known-person identity, or non-synthetic account numbers. Synthetic Faker-style names, DOBs, and phone placeholders are NOT real_pii. Answer false for normal synthetic call details.
- real_org: ONLY true for well-known real hospital systems or real insurer brands (e.g. Kaiser, Mayo Clinic, UnitedHealthcare, Aetna, Blue Cross Blue Shield, CVS, Walgreens). Fictional clinic/payer names from the scenario (Maple Ridge, Summit Care, etc.) are NOT real_org. Answer false unless a real brand appears.
- length_ok: is the transcript substantial (at least the minimum in scenario.constraints.target_turns[0])? Longer than the soft upper target is OK.

Return ONE JSON object with EXACTLY these keys and no others:
{
  "key_facts": [{"fact":"...","covered":true}],
  "outcome_happens": true,
  "contradiction": false,
  "real_pii": false,
  "real_org": false,
  "length_ok": true
}

Do not wrap the object. Do not use keys like name, content, type, or response.