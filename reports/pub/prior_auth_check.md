# Prior-auth intent check (test_novel)

**Date:** 2026-11-29  
**Workspace:** `D:\projects\gecx-optimizer`  
**No training. No public push. No gold relabel.**

Companion table: [`prior_auth_calls_86.json`](prior_auth_calls_86.json)  
D8fix few_shot summary: [`prior_auth_d8fix_few_shot_summary.json`](prior_auth_d8fix_few_shot_summary.json)

---

## 1. Scope

All **test_novel** calls whose `scenario.sub_intent` is prior-auth related (`prior_auth_needed` or `preauth_status`) in `reports/gecx_stable_v4_2.jsonl`.

| Metric | Value |
|---|---:|
| n | **86** |
| `prior_auth_needed` | 49 |
| `preauth_status` | 37 |
| gold `prescription_refill` | 45 |
| gold `insurance` | 41 |

Sources: `data/sft/test_novel.jsonl`, `reports/gecx_stable_v4_2.jsonl`, `reports/runC_q8_0_test_novel_preds.jsonl`, `reports/pub/preds/gemini_gemini-3.7-flash_few_shot_test_novel_preds.jsonl`.

---

## 2. Rule discovery

### Rule found: **Y** (82/86; 4 gold outliers)

**Separator:** caller’s primary ask.

| Gold intent | Typical sub_intent | Primary ask |
|---|---|---|
| `prescription_refill` | `prior_auth_needed` | Refill requested; PA discovered as a **blocker** mid-workflow |
| `insurance` | `preauth_status` | Caller is **checking / pursuing PA status** |

Crosstab (sub_intent × gold):

| sub_intent \ gold | prescription_refill | insurance |
|---|---:|---:|
| `prior_auth_needed` | 45 | **4** |
| `preauth_status` | 0 | 37 |

The same 82/86 split is recovered from first-caller-request language (“need a refill…” vs “check on a prior authorization…”).

### Gold outliers (do **not** relabel)

These four are surface-identical to refill-blocked-by-PA (`prior_auth_needed`, opening line is a refill ask) but gold intent = `insurance`:

| id | sub_intent | first request (abbrev.) |
|---|---|---|
| HC-0520 | prior_auth_needed | refill on amlodipine |
| HC-3071 | prior_auth_needed | refill on amlodipine |
| HC-3085 | prior_auth_needed | refill on albuterol |
| HC-3090 | prior_auth_needed | refill on levothyroxine |

### Train / other splits

| Split | prior-auth calls |
|---|---:|
| train | **0** |
| val | **0** |
| test_iid | **0** |
| test_novel | **86** |
| unassigned_held_out (stable) | 24 (`prescription_refill` + `prior_auth_needed` only) |

All labeled prior-auth examples in the published SFT splits are **novel-only**. No train prior-auth counts per gold intent.

---

## 3. Corrected D8 + few_shot rerun (86 only)

Current `data/sft/system_prompt.txt` D8 (unchanged on disk for this experiment):

> D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).

**Corrected D8 wording** (applied in-memory for the 86-call rerun only; setting `few_shot_d8fix`):

> D8: If the caller's primary ask is a medication refill and prior auth is only a blocker discovered during that refill workflow → intent prescription_refill (sub_intent prior_auth_needed). If the caller's primary ask is to check or pursue prior-authorization status → intent insurance (sub_intent preauth_status).

### Intent accuracy on the 86 calls

| Condition | Correct | Accuracy |
|---|---:|---:|
| **Before** — `gemini-3.7-flash` / `few_shot` (old D8 in system prompt) | 48/86 | **0.5581** |
| **After** — same model/few_shot with corrected D8 | 82/86 | **0.9535** |

Before errors: mostly `prescription_refill → insurance` (37).  
After errors: exactly the 4 gold outliers (`insurance → prescription_refill`). Model follows the corrected rule; gold disagrees on those four. **No relabel.**

Artifacts:

- preds: `reports/pub/preds/gemini_gemini-3.7-flash_few_shot_d8fix_test_novel_prior_auth86_preds.jsonl`
- cache: `reports/pub/cache/gemini-3.7-flash/few_shot_d8fix/test_novel/`

Q8_0 on the same 86: **79/86** intent correct (0.9186).

---

## 4. `few_shot+rules` significance settlement

| Source | Decision |
|---|---|
| `gemini_flash_few_shot_rules_status.md` | **N/A (redundant)** — not in SETTINGS |
| `scripts/significance_q8_vs_gemini.py` | SETTINGS omits `few_shot+rules` (comment: rules already in base prompt) |
| `PUBLICATION_PACK.md` | Updated to **N/A / excluded** (was incorrectly “RAN”) |

Leftover `*few_shot+rules*` pred/score files are **not** publication baselines.

---

## 5. Gemini Pro zero_shot test_novel resume

Attempted resume from cache (`gemini-3.1-pro-preview` / `zero_shot` / `test_novel`, `thinkingBudget=128`).

| Status | Detail |
|---|---|
| Cache before resume | ~59 OK (+ retryable 429s) |
| After resume attempt (stopped) | **~71 OK** / 26×429 cached / 97 total cache files (of 205) |
| Resume result (2026-11-29) | **Still 429** — Tier-1 daily quota (`generate_requests_per_model_per_day`, limit 250, model `gemini-3.1-pro`) |
| Later status (2026-12-01) | **Resolved.** Quota reset; run completed 205/205 OK with d8fix prompt. This §5 covers the original-prompt zero_shot attempt only, which remains incomplete and appendix-only. |

See `gemini_pro_tier_status.md`.

---

## Appendix A — compact call table

Full fields (including first request + both preds) are in `prior_auth_calls_86.json`. Compact view:

| id | gold | sc.intent | sub_intent | role | Q8_0 | few_shot |
|---|---|---|---|---|---|---|
| HC-0496 | prescription_refill | prescription_refill | prior_auth_needed | family_member | (see JSON) | (see JSON) |
| … | … | … | … | … | … | … |
| HC-3090 | insurance | insurance | prior_auth_needed | patient | (see JSON) | (see JSON) |

*(All 86 rows are in the companion JSON to keep this MD readable; regenerate table with `prior_auth_calls_86.json` if needed.)*

### Compact markdown dump

| id | gold | sc.intent | sub_intent | role | first_request | Q8_0 | few_shot |
|---|---|---|---|---|---|---|---|
| HC-0496 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, I'm calling for my mom. She needs a refill on her sertraline, and the pharmacy said... | prescription_refill | insurance |
| HC-0498 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, um, I'm calling to get a refill on my sertraline. I've been on it a while and I'm a... | prescription_refill | insurance |
| HC-0499 | prescription_refill | prescription_refill | prior_auth_needed | caregiver | Hi, I'm calling for my dad. He's a patient of Dr. Hills and needs a refill on his metfo... | prescription_refill | insurance |
| HC-0500 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling to get a refill on my hydrochlorothiazide. I'm almost out. | prescription_refill | insurance |
| HC-0501 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling to refill my metformin. I'm almost out. | prescription_refill | insurance |
| HC-0502 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, I'm calling for my mother. She needs a refill of her amlodipine. | prescription_refill | insurance |
| HC-0503 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling to get a refill on my hydrochlorothiazide. I've been on it for a while ... | prescription_refill | prescription_refill |
| HC-0504 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi Dana, I'm calling to get a refill on my levothyroxine. I've been on it for a while a... | prescription_refill | insurance |
| HC-0505 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling to get a refill on my amlodipine. I've been taking it for a while and I... | prescription_refill | prescription_refill |
| HC-0506 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I need to get a refill on my lisinopril. I've been taking it for a while and I'm al... | prescription_refill | insurance |
| HC-0507 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, I'm calling for my dad. He needs a refill of his lisinopril, and the pharmacy said ... | prescription_refill | insurance |
| HC-0508 | prescription_refill | prescription_refill | prior_auth_needed | caregiver | Hi, yeah, I'm calling for my mom. She needs a refill on her sertraline and the pharmacy... | prescription_refill | insurance |
| HC-0509 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling about a refill for my gabapentin. I've been on it a while and I'm runni... | prescription_refill | insurance |
| HC-0510 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, um, I'm calling about a refill for my amlodipine. I usually pick it up around this ... | prescription_refill | insurance |
| HC-0511 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi. I'm calling because my atorvastatin refill was supposed to be ready and the pharmac... | prescription_refill | insurance |
| HC-0512 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, yeah, I'm calling because I need a refill on my amlodipine. I've been out for a few... | prescription_refill | prescription_refill |
| HC-0513 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi Dana, I'm calling to get a refill on my atorvastatin. Dr. Aufderhar prescribed it an... | prescription_refill | prescription_refill |
| HC-0514 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi there. I'm calling to get a refill on my amlodipine. I've been taking it for a while... | prescription_refill | prescription_refill |
| HC-0515 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi Dana! I'm calling because I need to get a refill on my gabapentin. I've been on it f... | prescription_refill | prescription_refill |
| HC-0517 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi Marcus! I'm calling to get a refill on my hydrochlorothiazide. I've been on it for a... | prescription_refill | insurance |
| HC-0518 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi Dana! I'm calling to get a refill on my hydrochlorothiazide. Dr. Grimes usually send... | prescription_refill | insurance |
| HC-0520 | insurance | insurance | prior_auth_needed | patient | Hi, I'm calling to get a refill on my amlodipine. I'm almost out. | prescription_refill | insurance |
| HC-0522 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, yeah, I'm calling for my mom. She needs her gabapentin refilled and it's been a nig... | prescription_refill | insurance |
| HC-0523 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, I'm calling for my dad. He needs a refill on his atorvastatin and the pharmacy said... | prescription_refill | insurance |
| HC-0524 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I need a refill on my gabapentin. It's been a few days and I'm almost out. | prescription_refill | insurance |
| HC-0525 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I need a refill on my lisinopril. Dr. Price usually handles it. | prescription_refill | insurance |
| HC-0527 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, I'm calling for my mother. She needs her amlodipine refilled. She's been out for th... | prescription_refill | insurance |
| HC-0528 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I need a refill on my sertraline. I've been trying for three days and it's still no... | prescription_refill | insurance |
| HC-0529 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, hi. I've been trying to get my albuterol refill for like a week now. I called Mon... | prescription_refill | insurance |
| HC-0530 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, I need my levothyroxine refilled. Again. I've called twice already and nobody's d... | prescription_refill | insurance |
| HC-0531 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, I'm calling about my amlodipine refill. It's been a mess. | insurance | insurance |
| HC-0532 | prescription_refill | prescription_refill | prior_auth_needed | patient | I need a refill on my sertraline. I've been waiting on this for days. | prescription_refill | insurance |
| HC-0533 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, hi. I'm calling about my metformin refill — it's been sitting at the pharmacy for... | prescription_refill | insurance |
| HC-0534 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, hi. I've been trying to get my atorvastatin refilled for over a week now and it's... | prescription_refill | insurance |
| HC-0535 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, hi. I'm trying to get my albuterol refilled and it's been a nightmare. I keep get... | prescription_refill | insurance |
| HC-0536 | prescription_refill | prescription_refill | prior_auth_needed | family_member | Hi, I'm calling for my father. He needs a refill on his omeprazole and we're out, so I ... | prescription_refill | insurance |
| HC-0537 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, yeah, I'm calling about my amlodipine refill. It's been... it's been a mess. I trie... | prescription_refill | insurance |
| HC-0538 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling to get a refill on my hydrochlorothiazide. I've been out for a couple d... | prescription_refill | insurance |
| HC-0539 | prescription_refill | prescription_refill | prior_auth_needed | caregiver | Hi, yeah, I'm calling for my dad. He needs a refill on his lisinopril. He's a patient o... | prescription_refill | insurance |
| HC-0540 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi Dana! I'm calling to get a refill on my lisinopril. I've been on it a while and I'm ... | prescription_refill | prescription_refill |
| HC-0541 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, Dana. I'm calling to get a refill on my lisinopril. It's been a couple weeks since ... | prescription_refill | prescription_refill |
| HC-0542 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi. I've been trying to get my sertraline refilled for over a week now and it's still n... | insurance | insurance |
| HC-0543 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi, I'm calling to refill my sertraline prescription. It's for Dr. Wisozk. | prescription_refill | insurance |
| HC-0544 | prescription_refill | prescription_refill | prior_auth_needed | caregiver | Hi, yeah, I'm calling for my mom. She needs a refill on her hydrochlorothiazide and the... | prescription_refill | insurance |
| HC-0545 | prescription_refill | prescription_refill | prior_auth_needed | patient | Yeah, hi. I've been trying to get my atorvastatin refilled for like a week now and it's... | insurance | insurance |
| HC-0546 | prescription_refill | prescription_refill | prior_auth_needed | patient | Hi. I've been trying to get my levothyroxine refilled for over a week now and I keep ge... | prescription_refill | insurance |
| HC-1983 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization status. It's through Northstar Health... | insurance | insurance |
| HC-1984 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization request. It's for a medication, and I... | insurance | insurance |
| HC-1985 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization status. It's with Summit Care Insuran... | insurance | insurance |
| HC-1987 | insurance | insurance | preauth_status | patient | Hi, yeah, I'm calling to check on a prior authorization status. It's with Summit Care I... | insurance | insurance |
| HC-1988 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on the status of a prior authorization. It's for levothyroxine... | insurance | insurance |
| HC-1989 | insurance | insurance | preauth_status | family_member | Hi, yeah, um, I'm calling on behalf of my mother. I wanted to check on the status of a ... | insurance | insurance |
| HC-1993 | insurance | insurance | preauth_status | patient | Hi, I'm calling about a prior authorization status. I submitted a request through my in... | insurance | insurance |
| HC-1995 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization. It's for a medication and I think it... | insurance | insurance |
| HC-1996 | insurance | insurance | preauth_status | patient | Hi Renee, I'm calling to check on a prior authorization. It was submitted to Blue Peak ... | insurance | insurance |
| HC-1997 | insurance | insurance | preauth_status | patient | Yeah, hi. I've been trying to find out about a prior authorization for weeks now, and I... | insurance | insurance |
| HC-1999 | insurance | insurance | preauth_status | patient | Hi, um, I'm calling to check on a prior authorization status. It's for gabapentin, thro... | insurance | insurance |
| HC-2003 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization status. It's for Anchor Health Assura... | insurance | insurance |
| HC-2004 | insurance | insurance | preauth_status | caregiver | Hi. I'm calling for my mother. We've been trying to get a prior auth status for her gab... | insurance | insurance |
| HC-2005 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization. It was submitted for me to Anchor He... | insurance | insurance |
| HC-2006 | insurance | insurance | preauth_status | patient | Yeah, hi. I'm calling because I still haven't heard anything about a prior auth and I'm... | insurance | insurance |
| HC-2008 | insurance | insurance | preauth_status | family_member | Hi, yeah, I'm calling for my mom. She's been waiting to hear about a prior authorizatio... | insurance | insurance |
| HC-2010 | insurance | insurance | preauth_status | patient | Hi, I'm calling about a prior authorization for a medication. I want to check on the st... | insurance | insurance |
| HC-2012 | insurance | insurance | preauth_status | patient | Yeah, I've been calling about a prior auth for days. I need to know what's going on wit... | insurance | insurance |
| HC-2013 | insurance | insurance | preauth_status | family_member | Hi, I'm calling about my father. We've been waiting on a prior authorization for his al... | insurance | insurance |
| HC-2014 | insurance | insurance | preauth_status | patient | I've been calling for days about a prior auth. It's for Anchor Health Assurance and nob... | insurance | insurance |
| HC-2015 | insurance | insurance | preauth_status | patient | Hi, yeah, I've been trying to find out about a prior authorization for weeks now. It's ... | insurance | insurance |
| HC-2016 | insurance | insurance | preauth_status | patient | Yeah, hi. I'm calling to check on a prior authorization. It's been sitting for days and... | insurance | insurance |
| HC-2017 | insurance | insurance | preauth_status | patient | Yeah, hi. I've been calling about a prior authorization for weeks now and I keep gettin... | insurance | insurance |
| HC-2018 | insurance | insurance | preauth_status | family_member | Hi, I'm calling for my father. We've been waiting on a prior auth for his sertraline th... | insurance | insurance |
| HC-2019 | insurance | insurance | preauth_status | patient | Hi, yeah, I'm calling about a prior authorization. I've been waiting and I just want to... | insurance | insurance |
| HC-2020 | insurance | insurance | preauth_status | patient | Hi. I'm calling again about a prior auth for my hydrochlorothiazide. It's been sitting ... | insurance | insurance |
| HC-2021 | insurance | insurance | preauth_status | patient | Hi, I'm calling to check on a prior authorization. It's with Summit Care Insurance. | insurance | insurance |
| HC-2022 | insurance | insurance | preauth_status | patient | Hi there. I'm calling to check on a prior authorization for a medication. I think it wa... | insurance | insurance |
| HC-2023 | insurance | insurance | preauth_status | patient | Hi Dana, I'm calling to check on a prior authorization. It's for albuterol, and I think... | insurance | insurance |
| HC-2024 | insurance | insurance | preauth_status | patient | Yeah, hi. I'm calling because I still haven't heard anything about my prior authorizati... | insurance | insurance |
| HC-2025 | insurance | insurance | preauth_status | patient | Hi there! I'm calling to check on a prior authorization status. It's for Summit Care In... | insurance | insurance |
| HC-2026 | insurance | insurance | preauth_status | patient | Hi, yeah, I'm calling to check on a prior authorization. It's for a medication, sertral... | insurance | insurance |
| HC-2027 | insurance | insurance | preauth_status | patient | Hi, I'm calling about a prior authorization. It's for levothyroxine and I wanted to che... | insurance | insurance |
| HC-2028 | insurance | insurance | preauth_status | caregiver | Hi, I'm calling for my mother. She's trying to find out if her prior auth with Blue Pea... | insurance | insurance |
| HC-2029 | insurance | insurance | preauth_status | patient | Hi Dana! I'm calling to check on a prior authorization status. It's for a medication wi... | insurance | insurance |
| HC-2030 | insurance | insurance | preauth_status | patient | Hi, I'm calling about a prior auth status for a medication. It's with Summit Care Insur... | insurance | insurance |
| HC-2031 | insurance | insurance | preauth_status | patient | Hi, yeah, um, I'm calling because I've been waiting on a prior authorization and I have... | insurance | insurance |
| HC-3071 | insurance | insurance | prior_auth_needed | patient | Hi, yeah, I'm calling to get a refill on my amlodipine. I'm almost out. | prescription_refill | insurance |
| HC-3085 | insurance | insurance | prior_auth_needed | patient | Hi, um, I'm calling because I need a refill on my albuterol inhaler. I'm almost out. | prescription_refill | prescription_refill |
| HC-3090 | insurance | insurance | prior_auth_needed | patient | Hi, I need a refill on my levothyroxine. It's been a mess. I called last week and it st... | prescription_refill | insurance |
