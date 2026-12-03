# Intent errors — test_novel (Q8_0 + Gemini)

**Gold:** `D:/projects/gecx-optimizer/data/sft/test_novel.jsonl` (n=205)
**Stable metadata:** `D:/projects/gecx-optimizer/reports/gecx_stable_v4_2.jsonl`
**System prompt Gemini receives (prepended):** `D:/projects/gecx-optimizer/data/sft/system_prompt.txt`

## Prompt rules Gemini received

### (a) Prior-auth → insurance

**Present (YES).** Exact line:

> - D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).

### (b) Sentiment = last two caller turns

**Absent (NO)** for exact wording "last two caller turns".
Related sentiment-scope line that *is* in the prompt:

> - Sentiment from the caller's last turns only.

### few_shot+rules (gemini-3.7-flash / test_novel)

Because exact (b) was absent, **`gemini-3.7-flash` / `few_shot+rules` was run** with an appended rules block (D8 + last-two-turns sentiment). Preds: `present` `gemini_gemini-3.7-flash_few_shot+rules_test_novel_preds.jsonl`.

Extra rules block appended by Phase 1 for this setting:

> Additional labeling rules (must follow):
> - D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).
> - Sentiment: use only the caller's last two turns (ignore earlier caller turns and agent turns).

Phase 1 `build_prompt` prepends `system_prompt.txt` to every Gemini call.

## Q8_0

Preds: `runC_q8_0_test_novel_preds.jsonl` · correct=198 · errors=7 (incl. invalid/missing=0) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | appointment_scheduling | billing | insurance | prescription_refill | referral | row n |
|---|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | 41 | · | · | · | · | 41 |
| billing | · | 46 | · | · | · | 46 |
| insurance | · | · | 37 | 4 | · | 41 |
| prescription_refill | · | · | 3 | 42 | · | 45 |
| referral | · | · | · | · | 32 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 7 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| insurance | prescription_refill | prior_auth_needed | 4 |
| prescription_refill | insurance | prior_auth_needed | 3 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 7)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **3**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **4**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **42**

## gemini-3.5-flash-lite / zero_shot

Preds: `gemini_gemini-3.5-flash-lite_zero_shot_test_novel_preds.jsonl` · correct=155 · errors=50 (incl. invalid/missing=3) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | __INVALID__ | appointment_scheduling | billing | insurance | referral | row n |
|---|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | 1 | 40 | · | · | · | 41 |
| billing | · | · | 46 | · | · | 46 |
| insurance | 1 | · | · | 40 | · | 41 |
| prescription_refill | · | · | · | 45 | · | 45 |
| referral | 1 | · | · | 2 | 29 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 45 |
| referral_denied | 2 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 45 |
| referral | insurance | referral_denied | 2 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 46)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **45**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **0**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **0**

## gemini-3.5-flash-lite / few_shot

Preds: `gemini_gemini-3.5-flash-lite_few_shot_test_novel_preds.jsonl` · correct=159 · errors=46 (incl. invalid/missing=0) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | appointment_scheduling | billing | insurance | prescription_refill | referral | row n |
|---|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | 41 | · | · | · | · | 41 |
| billing | · | 46 | · | · | · | 46 |
| insurance | · | · | 40 | 1 | · | 41 |
| prescription_refill | · | · | 45 | · | · | 45 |
| referral | · | · | · | · | 32 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 46 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 45 |
| insurance | prescription_refill | prior_auth_needed | 1 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 46)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **45**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **1**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **0**

## gemini-3.5-flash-lite / structured

Preds: `gemini_gemini-3.5-flash-lite_structured_test_novel_preds.jsonl` · correct=160 · errors=45 (incl. invalid/missing=0) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | appointment_scheduling | billing | insurance | referral | row n |
|---|---:|---:|---:|---:|---:|
| appointment_scheduling | 41 | · | · | · | 41 |
| billing | · | 46 | · | · | 46 |
| insurance | · | · | 41 | · | 41 |
| prescription_refill | · | · | 45 | · | 45 |
| referral | · | · | · | 32 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 45 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 45 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 45)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **45**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **0**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **0**

## gemini-3.5-flash-lite / zero_shot_thinking_default

Preds: `gemini_gemini-3.5-flash-lite_zero_shot_thinking_default_test_novel_preds.jsonl` · correct=159 · errors=46 (incl. invalid/missing=0) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | appointment_scheduling | billing | insurance | referral | row n |
|---|---:|---:|---:|---:|---:|
| appointment_scheduling | 41 | · | · | · | 41 |
| billing | · | 46 | · | · | 46 |
| insurance | · | · | 41 | · | 41 |
| prescription_refill | · | · | 45 | · | 45 |
| referral | · | · | 1 | 31 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 45 |
| referral_denied | 1 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 45 |
| referral | insurance | referral_denied | 1 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 45)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **45**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **0**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **0**

## gemini-3.7-flash / zero_shot

Preds: `gemini_gemini-3.7-flash_zero_shot_test_novel_preds.jsonl` · correct=162 · errors=43 (incl. invalid/missing=0) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | appointment_scheduling | billing | insurance | prescription_refill | referral | row n |
|---|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | 41 | · | · | · | · | 41 |
| billing | · | 46 | · | · | · | 46 |
| insurance | · | · | 41 | · | · | 41 |
| prescription_refill | · | · | 43 | 2 | · | 45 |
| referral | · | · | · | · | 32 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 43 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 43 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 43)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **43**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **0**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **2**

## gemini-3.7-flash / few_shot

Preds: `gemini_gemini-3.7-flash_few_shot_test_novel_preds.jsonl` · correct=167 · errors=38 (incl. invalid/missing=0) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | appointment_scheduling | billing | insurance | prescription_refill | referral | row n |
|---|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | 41 | · | · | · | · | 41 |
| billing | · | 46 | · | · | · | 46 |
| insurance | · | · | 40 | 1 | · | 41 |
| prescription_refill | · | · | 37 | 8 | · | 45 |
| referral | · | · | · | · | 32 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 38 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 37 |
| insurance | prescription_refill | prior_auth_needed | 1 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 38)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **37**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **1**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **8**

## gemini-3.7-flash / structured

Preds: `gemini_gemini-3.7-flash_structured_test_novel_preds.jsonl` · correct=166 · errors=39 (incl. invalid/missing=1) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | __INVALID__ | appointment_scheduling | billing | insurance | prescription_refill | referral | row n |
|---|---:|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | · | 41 | · | · | · | · | 41 |
| billing | · | · | 46 | · | · | · | 46 |
| insurance | · | · | · | 41 | · | · | 41 |
| prescription_refill | 1 | · | · | 38 | 6 | · | 45 |
| referral | · | · | · | · | · | 32 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 38 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 38 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 39)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **38**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **0**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **6**

## gemini-3.7-flash / zero_shot_thinking_default

Preds: `gemini_gemini-3.7-flash_zero_shot_thinking_default_test_novel_preds.jsonl` · correct=110 · errors=95 (incl. invalid/missing=72) · n=205

### Confusion: gold intent → predicted intent (counts)

| gold \ pred | __INVALID__ | appointment_scheduling | billing | insurance | referral | row n |
|---|---:|---:|---:|---:|---:|---:|
| appointment_scheduling | 7 | 34 | · | · | · | 41 |
| billing | 14 | · | 32 | · | · | 46 |
| insurance | 22 | · | · | 19 | · | 41 |
| prescription_refill | 22 | · | · | 23 | · | 45 |
| referral | 7 | · | · | · | 25 | 32 |

### Top sub_intents behind intent errors

| sub_intent (gold/stable) | error count |
|---|---:|
| prior_auth_needed | 23 |

Top gold→pred×sub_intent triples:

| gold | predicted | sub_intent | n |
|---|---|---|---:|
| prescription_refill | insurance | prior_auth_needed | 23 |

### Prior-auth-for-medication ↔ pharmacy (prescription_refill) / insurance

- Prior-auth sub_intent calls (stable): **86** (intent errors among them: 67)
- Gold `prescription_refill` → pred `insurance` (D8-style / prior-auth→insurance): **23**
- Gold `insurance` → pred `prescription_refill` (prior-auth→pharmacy reverse): **0**
- Gold `prescription_refill` → pred `prescription_refill` among prior-auth subs: **0**

## gemini-3.1-pro-preview / zero_shot

**Missing preds:** `D:/projects/gecx-optimizer/reports/pub/preds/gemini_gemini-3.1-pro-preview_zero_shot_test_novel_preds.jsonl`

## gemini-3.1-pro-preview / few_shot

**Missing preds:** `D:/projects/gecx-optimizer/reports/pub/preds/gemini_gemini-3.1-pro-preview_few_shot_test_novel_preds.jsonl`

## gemini-3.1-pro-preview / structured

**Missing preds:** `D:/projects/gecx-optimizer/reports/pub/preds/gemini_gemini-3.1-pro-preview_structured_test_novel_preds.jsonl`

## gemini-3.1-pro-preview / zero_shot_thinking_default

**Missing preds:** `D:/projects/gecx-optimizer/reports/pub/preds/gemini_gemini-3.1-pro-preview_zero_shot_thinking_default_test_novel_preds.jsonl`


---

*Canonical copy:* `reports/pub/intent_errors_test_novel_final.md`
