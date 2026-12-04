# GECX Synthetic Post-Call Dataset (2,071 records)

## What this file is

`gecx_dataset_2071.jsonl` is a single combined export of every unique, accepted record in the GECX synthetic healthcare post-call dataset. Each record is one synthetic phone call between a clinic agent and a patient, plus the post-call labels the pipeline expects a model to produce from that transcript.

The records are synthetic. No real patient data is included. Names, clinics, and dates were generated.

- **Format:** JSON Lines (one JSON object per line, UTF-8).
- **Records:** 2,071 unique IDs (`HC-xxxx`), all with `accepted` = true.
- **Size:** about 13.9 MB.
- **SHA-256:** `CA89D565384AC560E702E5AAFC3E949C7837B13BB8596DDEB7D1FA743828A9D2`

## Split counts

Each record has a `split` field. Splits were built so no template appears in more than one split, and held-out sub-intents only appear in `test_novel`.

| `split` | Records | Meaning |
|---|---|---|
| `train` | 1,414 | Seen sub-intents, training split |
| `val` | 197 | Seen sub-intents, validation split |
| `test_iid` | 196 | Seen sub-intents, in-distribution test split |
| `test_novel` | 200 | Held-out sub-intents (never seen in train/val/test_iid) |
| `unassigned_held_out` | 64 | Held-out sub-intents that did not fit in `test_novel` (cap 200). Passed validation but are not in any split. |

Within train, val, and test_iid, each intent|difficulty cell is split in the same proportions, so difficulty and intent mix is similar across them.

## Record structure

Each line has these top-level fields:

| Field | What it holds |
|---|---|
| `id` | Scenario and record ID, for example `HC-0002`. |
| `split` | One of the split labels above. |
| `scenario` | The intended call design: `intent`, `sub_intent`, `secondary_intents`, `difficulty`, `caller_role`, `caller_mood_start`, `caller_mood_end`, `outcome`, `required_next_step`, `key_facts` (facts the call must contain), and `constraints`. |
| `transcript` | The transcript as the model should see it. Includes injected ASR-style noise where applied. |
| `transcript_clean` | The same call before noise injection. Use this as the reference for what was actually said. |
| `expected_output` | The labels the model should produce: `intent`, `secondary_intents`, `summary`, `outcome`, `next_step`, `sentiment`, `disposition_code`. |
| `meta` | Generation details: `template_id`, `seed`, `generator_model`, `validator_model`, `prompt_version`, `noise_level`, `noise_log`, and `validation` results. |
| `accepted` | Always `true` in this file. |

Every record in this file has a non-empty transcript and an `expected_output` (checked on all 2,071 lines).

## How the records were produced

- **Scenario sampling:** scenarios were drawn from a taxonomy (`taxonomy.yaml`) with a fixed seed (42). Each scenario defines intent, sub-intent, difficulty, outcome, and next step.
- **Generator:** `accounts/fireworks/models/deepseek-v4p1-flash`, temperature 0.9. It writes the call from the scenario.
- **Summarizer:** `accounts/fireworks/models/deepseek-v4p1-flash`, temperature 0.3. It writes `expected_output.summary` from the clean transcript, checked for clinic name, two entities, the date of birth where present, and a 75-word limit.
- **Blind validator:** `accounts/fireworks/models/gpt-oss-120b`, temperature 0.0. It reads only the transcript and predicts intent, outcome, next step, and sentiment. A record must match the expected labels to be accepted.
- **Fidelity validator:** checks that the transcript covers the scenario's `key_facts`.
- **Acceptance:** a record is kept only if both validators pass. Records that fail after retries are dropped.
- **Prompt version:** `gen-v1.3`. The generator and blind validator use the same outcome and next-step definitions.

## Known caveats (please keep in mind when verifying)

1. **Labels are the generator's targets, checked by one validator.** `expected_output` labels were written to match the scenario. The blind validator agreed on the labels for every accepted record. A second pass with a different model is exactly the check that would catch errors.
2. **Blind validator is noisy.** In an earlier re-run on accepted records, about 19% failed the blind check again. Some accepted labels may be debatable, especially at the boundary between `callback_needed`, `patient_action_required`, and `clarify_with_patient`.
3. **Summaries were regenerated (Nov 22, 2026).** All accepted `gen-v1` and `gen-v1.1` summaries (1,603 IDs) were rewritten with the current transcript-based summarizer (`prompts/summary.md`). One ID (`HC-2240`) kept its prior summary after retries failed the coverage check; that prior summary already passes the current coverage rules.
4. **Date of birth in summaries.** Where a DOB is a key fact, the current summarizer is required to state it.
5. **Noise is synthetic.** Transcript noise (ASR-style confusions) is generated from a confusion table. It is not real ASR output.
6. **test_iid is 16 records over its target of 180** and train is 26 under its target of 1,440. This is because whole templates are assigned to one split.

## Suggested verification checks

For each record, check whether:

- `expected_output.intent` and `secondary_intents` match the call content.
- `expected_output.outcome` and `next_step` match the last few turns of the call, using the definitions in `taxonomy.yaml` (`outcome_definitions` and `next_step_definitions`).
- `expected_output.sentiment` matches the patient's tone at the end of the call.
- `summary` only states facts that appear in `transcript_clean`, and includes the clinic, the key entities, and the DOB where relevant.
- `scenario.key_facts` are all present in `transcript_clean`.
- `transcript` and `transcript_clean` differ only by noise, not by content.

Record any disagreement by `id` and field, so it can be traced back to the scenario and the generation settings in `meta`.
