import { faker } from "@faker-js/faker";
import { dispositionCode, assertValidCombo } from "./lib/disposition.js";
import { buildFactBundle, secondaryIntentPool } from "./lib/factTemplates.js";
import { writeJsonl } from "./lib/jsonl.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import {
  buildAcceptedQuotaCells,
  oversampleCells,
  sumCounts,
} from "./lib/quotas.js";
import { SeededRng } from "./lib/rng.js";
import type {
  CallerRole,
  Difficulty,
  Outcome,
  ScenarioRecord,
  Sentiment,
  Taxonomy,
} from "./lib/types.js";

function padId(n: number): string {
  return `HC-${String(n).padStart(4, "0")}`;
}

function moodForDifficulty(
  difficulty: Difficulty,
  rng: SeededRng,
): { start: Sentiment; end: Sentiment } {
  if (difficulty === "frustrated_caller") {
    // Frustrated calls should sound irritated at the start; neutral->neutral reads wrong.
    const start = rng.chance(0.75) ? "negative" : "neutral";
    const end = rng.pick(["negative", "neutral"] as const);
    return { start, end };
  }
  if (difficulty === "incomplete_resolution") {
    // Incomplete calls rarely end cheerful; prefer flat closings over coded negative
    // (polite wrap-ups often read neutral to the blind validator).
    return {
      start: rng.pick(["neutral", "negative"] as const),
      end: rng.chance(0.75) ? "neutral" : "negative",
    };
  }
  if (difficulty === "straightforward") {
    return {
      start: "neutral",
      end: rng.pick(["positive", "neutral"] as const),
    };
  }
  return {
    start: rng.pick(["positive", "neutral", "negative"] as const),
    end: rng.pick(["positive", "neutral", "negative"] as const),
  };
}

function callerRole(rng: SeededRng): CallerRole {
  if (rng.chance(0.8)) return "patient";
  return rng.pick(["caregiver", "family_member"] as const);
}

function pickCombo(
  taxonomy: Taxonomy,
  subIntent: string,
  difficulty: Difficulty,
  rng: SeededRng,
): { outcome: Outcome; next_step: string } {
  let combos = taxonomy.valid_combos[subIntent];
  if (!combos || combos.length === 0) {
    throw new Error(`Missing combos for ${subIntent}`);
  }

  if (difficulty === "incomplete_resolution") {
    combos = combos.filter((c) => c.outcome !== "resolved");
    if (combos.length === 0) {
      throw new Error(`No non-resolved combos for ${subIntent}`);
    }
    // Prefer naturally incomplete endings (missing info / pending callback) over
    // escalated/transferred, which the generator often blurs into callback_needed.
    const natural = combos.filter(
      (c) =>
        c.outcome === "callback_needed" ||
        c.outcome === "patient_action_required",
    );
    if (natural.length > 0 && rng.chance(0.85)) {
      const chosen = rng.pick(natural);
      // Target ~8–12% clarify_with_patient overall: prefer it often on incomplete calls.
      const next =
        chosen.next_steps.includes("clarify_with_patient") && rng.chance(0.6)
          ? "clarify_with_patient"
          : rng.pick(chosen.next_steps);
      return { outcome: chosen.outcome, next_step: next };
    }
  }

  if (difficulty === "ambiguous_next_step") {
    // Unclear ownership — pick a plausible next_step; next_step_clear is set false on the record.
    const nonResolved = combos.filter((c) => c.outcome !== "resolved");
    const pool = nonResolved.length > 0 ? nonResolved : combos;
    const chosen = rng.pick(pool);
    return { outcome: chosen.outcome, next_step: rng.pick(chosen.next_steps) };
  }

  // Prior-auth dialogues almost always end as callback (submit PA), not escalation.
  if (
    (subIntent === "prior_auth_needed" || subIntent === "preauth_status") &&
    difficulty !== "incomplete_resolution" &&
    difficulty !== "ambiguous_next_step"
  ) {
    const callbackCombos = combos.filter((c) => c.outcome === "callback_needed");
    if (callbackCombos.length > 0 && rng.chance(0.85)) {
      const chosenCb = rng.pick(callbackCombos);
      const nextCb = chosenCb.next_steps.includes("submit_prior_auth")
        ? "submit_prior_auth"
        : rng.pick(chosenCb.next_steps);
      return { outcome: chosenCb.outcome, next_step: nextCb };
    }
  }

  // Waitlist calls are callbacks by nature — never "resolved" via booking a slot.
  if (subIntent === "waitlist") {
    const waitCombos = combos.filter((c) => c.outcome === "callback_needed");
    if (waitCombos.length > 0) {
      const chosenW = rng.pick(waitCombos);
      const nextW = chosenW.next_steps.includes("call_patient_when_slot_opens")
        ? "call_patient_when_slot_opens"
        : rng.pick(chosenW.next_steps);
      return { outcome: chosenW.outcome, next_step: nextW };
    }
  }

  // Referral status checks usually end resolved or callback — escalation is rare in natural dialogue.
  if (
    subIntent === "referral_status" &&
    difficulty === "straightforward"
  ) {
    const preferred = combos.filter(
      (c) => c.outcome === "resolved" || c.outcome === "callback_needed",
    );
    if (preferred.length > 0 && rng.chance(0.9)) {
      const chosenR = rng.pick(preferred);
      return {
        outcome: chosenR.outcome,
        next_step: rng.pick(chosenR.next_steps),
      };
    }
  }

  // Specialist change / new referral: prefer callback or provider_review over vague escalations
  // that the generator realizes as a soft callback.
  if (
    (subIntent === "specialist_change" || subIntent === "new_referral_request") &&
    difficulty !== "ambiguous_next_step"
  ) {
    const preferred = combos.filter(
      (c) =>
        c.outcome === "callback_needed" ||
        c.outcome === "resolved" ||
        (difficulty === "incomplete_resolution" && c.outcome !== "resolved"),
    );
    if (preferred.length > 0 && rng.chance(0.8)) {
      const chosenS = rng.pick(preferred);
      let nextS = rng.pick(chosenS.next_steps);
      if (
        chosenS.outcome === "callback_needed" &&
        chosenS.next_steps.includes("follow_up_with_specialist_office") &&
        difficulty !== "incomplete_resolution"
      ) {
        nextS = "follow_up_with_specialist_office";
      }
      if (
        difficulty === "incomplete_resolution" &&
        chosenS.next_steps.includes("clarify_with_patient")
      ) {
        nextS = "clarify_with_patient";
      }
      return { outcome: chosenS.outcome, next_step: nextS };
    }
  }

  const chosen = rng.pick(combos);
  const next = rng.pick(chosen.next_steps);
  return { outcome: chosen.outcome, next_step: next };
}

function templateId(
  intent: string,
  subIntent: string,
  difficulty: Difficulty,
  index: number,
): string {
  const intentShort = intent.split("_")[0] ?? intent;
  return `${intentShort}-${subIntent}-${difficulty}-${String(index).padStart(3, "0")}`;
}

export function sampleScenarios(options?: {
  seed?: number;
  oversample?: number;
  limit?: number;
}): ScenarioRecord[] {
  const config = loadConfig();
  const taxonomy = loadTaxonomy();
  const seed = options?.seed ?? config.seed;
  const oversample = options?.oversample ?? config.oversample;
  const rng = new SeededRng(seed);
  faker.seed(seed);

  const acceptedCells = buildAcceptedQuotaCells(taxonomy);
  const cells = oversampleCells(acceptedCells, oversample);

  type WorkItem = (typeof cells)[number] & { cellIndex: number };
  const work: WorkItem[] = [];
  for (const cell of cells) {
    for (let i = 0; i < cell.count; i += 1) {
      work.push({ ...cell, cellIndex: i });
    }
  }
  const ordered = options?.limit ? rng.shuffle(work) : work;

  const intentNames = Object.keys(taxonomy.intents);
  const records: ScenarioRecord[] = [];
  // Start after the configured offset so new scenarios never reuse an existing HC-ID.
  let idNum = (config.id_offset ?? 0) + 1;

  for (const cell of ordered) {
    {
      if (options?.limit && records.length >= options.limit) {
        return records;
      }
      const i = cell.cellIndex;

      const rowSeed = rng.int(1, 2_000_000_000);
      const rowRng = new SeededRng(rowSeed);
      faker.seed(rowSeed);

      const moods = moodForDifficulty(cell.difficulty, rowRng);
      let { outcome, next_step } = pickCombo(
        taxonomy,
        cell.sub_intent,
        cell.difficulty,
        rowRng,
      );

      // For incomplete_resolution, outcome must not be resolved
      if (cell.difficulty === "incomplete_resolution" && outcome === "resolved") {
        const alt = pickCombo(
          taxonomy,
          cell.sub_intent,
          "incomplete_resolution",
          rowRng,
        );
        outcome = alt.outcome;
        next_step = alt.next_step;
      }

      assertValidCombo(taxonomy, cell.sub_intent, outcome, next_step);

      const facts = buildFactBundle(cell.sub_intent, rowRng);
      const secondary =
        cell.difficulty === "multi_issue"
          ? secondaryIntentPool(cell.intent, intentNames, rowRng)
          : [];

      // Substantial minimum with a wide band — end eval does not score turn count.
      const turnLo = 10;
      const turnHi = 20;

      const disposition = dispositionCode(taxonomy, cell.intent, outcome);
      const tid = templateId(cell.intent, cell.sub_intent, cell.difficulty, i + 1);

      // Only attach amount for billing/insurance. ~5% of appointment calls get a deliberate
      // "balance hold blocks booking" storyline so the model still sees that pattern.
      const wantsAmount =
        cell.intent === "billing" ||
        cell.intent === "insurance" ||
        (cell.intent === "appointment_scheduling" && rowRng.chance(0.05));
      const wantsPayer =
        cell.intent === "insurance" ||
        cell.intent === "billing" ||
        cell.sub_intent === "preauth_status" ||
        cell.sub_intent === "prior_auth_needed" ||
        cell.sub_intent === "coverage_verification" ||
        cell.sub_intent === "update_insurance_info" ||
        cell.sub_intent === "out_of_network_question" ||
        cell.sub_intent === "eob_explanation" ||
        cell.sub_intent === "insurance_not_applied" ||
        cell.sub_intent === "referral_denied";
      const wantsMedication =
        cell.intent === "prescription_refill" ||
        cell.sub_intent === "preauth_status" ||
        cell.sub_intent === "prior_auth_needed";

      let keyFacts = [...facts.key_facts];
      if (
        cell.intent === "appointment_scheduling" &&
        wantsAmount &&
        !keyFacts.some((f) => f.toLowerCase().includes("balance"))
      ) {
        keyFacts = [
          ...keyFacts,
          `A balance of ${facts.amount} is holding the booking until it is cleared`,
        ].slice(0, 6);
      }

      const record: ScenarioRecord = {
        id: padId(idNum),
        scenario: {
          intent: cell.intent,
          sub_intent: cell.sub_intent,
          secondary_intents: secondary,
          difficulty: cell.difficulty,
          caller_role: callerRole(rowRng),
          caller_mood_start: moods.start,
          caller_mood_end: moods.end,
          outcome,
          required_next_step: next_step,
          key_facts: keyFacts,
          constraints: {
            target_turns: [turnLo, turnHi],
            clinic: facts.clinic,
            provider: facts.provider,
            date: facts.date,
            ...(wantsPayer ? { payer: facts.payer } : {}),
            ...(wantsMedication ? { medication: facts.medication } : {}),
            ...(wantsAmount ? { amount: facts.amount } : {}),
          },
        },
        expected_output: {
          intent: cell.intent,
          secondary_intents: secondary,
          outcome,
          next_step,
          next_step_clear: cell.difficulty !== "ambiguous_next_step",
          sentiment: moods.end,
          disposition_code: disposition,
        },
        meta: {
          template_id: tid,
          seed: rowSeed,
          prompt_version: config.prompt_version,
        },
      };

      records.push(record);
      idNum += 1;
    }
  }

  return records;
}

function main(): void {
  const args = process.argv.slice(2);
  let limit: number | undefined;
  const limitIdx = args.indexOf("--limit");
  if (limitIdx >= 0) {
    limit = Number(args[limitIdx + 1]);
  }

  const records = sampleScenarios({ limit });
  const outPath = rootJoin("data", "scenarios.jsonl");
  writeJsonl(outPath, records);
  console.log(
    `Wrote ${records.length} scenarios to ${outPath} (sum check target oversample ~${sumCounts(oversampleCells(buildAcceptedQuotaCells(loadTaxonomy()), loadConfig().oversample))})`,
  );
}

const entry = process.argv[1] ?? "";
if (entry.endsWith("sample_scenarios.ts") || entry.endsWith("sample_scenarios.js")) {
  main();
}
