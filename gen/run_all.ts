import fs from "node:fs";
import pLimit from "p-limit";
import { generateCall } from "./generate_calls.js";
import { injectNoise, shouldApplyLightNoise } from "./inject_noise.js";
import { appendJsonl, existingIdsFromJsonl, readJsonl, writeJsonl } from "./lib/jsonl.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, ScenarioRecord } from "./lib/types.js";
import { sampleScenarios } from "./sample_scenarios.js";
import { dedupeAndSplit, writeFinalSplits, writeSftFiles } from "./split.js";
import { validateRecord } from "./validate.js";
import { writeSummaryForScenario } from "./write_summaries.js";

type RawAttempt = FullRecord & {
  accepted: boolean;
  rejection_reasons?: string[];
};

function parseArgs(argv: string[]): {
  dryRun?: number;
  limit?: number;
  target?: number;
  skipSplit?: boolean;
  retryUnaccepted?: boolean;
  round?: number;
  cell?: string;
  maxScenarios?: number;
  excludeHeldOut?: boolean;
} {
  const out: {
    dryRun?: number;
    limit?: number;
    target?: number;
    skipSplit?: boolean;
    retryUnaccepted?: boolean;
    round?: number;
    cell?: string;
    maxScenarios?: number;
    excludeHeldOut?: boolean;
  } = {};
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--dry-run") {
      out.dryRun = Number(argv[i + 1] ?? 20);
      i += 1;
    } else if (argv[i] === "--limit") {
      out.limit = Number(argv[i + 1]);
      i += 1;
    } else if (argv[i] === "--target") {
      out.target = Number(argv[i + 1]);
      i += 1;
    } else if (argv[i] === "--skip-split") {
      out.skipSplit = true;
    } else if (argv[i] === "--retry-unaccepted") {
      // Process scenarios that have no accepted record yet (attempted but dropped, or never attempted).
      out.retryUnaccepted = true;
    } else if (argv[i] === "--round") {
      // Retry round number; shifts seeds so retries do not repeat earlier attempts.
      out.round = Number(argv[i + 1] ?? 1);
      i += 1;
    } else if (argv[i] === "--cell") {
      // Only process one cell, written as intent|difficulty (for targeted calibration batches).
      out.cell = argv[i + 1];
      i += 1;
    } else if (argv[i] === "--max-scenarios") {
      // Cap how many scenarios this run processes.
      out.maxScenarios = Number(argv[i + 1]);
      i += 1;
    } else if (argv[i] === "--exclude-held-out") {
      // Skip held-out sub-intents (they only belong in test_novel, which is already full).
      out.excludeHeldOut = true;
    }
  }
  return out;
}

function rejectionRateGuard(rawPath: string, stopRate: number): void {
  const rows = readJsonl<RawAttempt>(rawPath);
  if (rows.length < 20) return;

  const config = loadConfig();
  const currentPrompt = config.prompt_version;

  // Only enforce the cell of the latest append, and only count attempts from the
  // current prompt_version so pre-fix rejects do not permanently block resume.
  const latest = rows[rows.length - 1];
  const latestKey = `${latest.scenario.intent}|${latest.scenario.difficulty}`;

  let total = 0;
  let rejected = 0;
  for (const row of rows) {
    const key = `${row.scenario.intent}|${row.scenario.difficulty}`;
    if (key !== latestKey) continue;
    if ((row.meta?.prompt_version ?? "") !== currentPrompt) continue;
    total += 1;
    if (!row.accepted) rejected += 1;
  }

  if (total < 10) return;

  const rate = rejected / total;
  if (rate > stopRate) {
    throw new Error(
      `Rejection-rate bias: cell ${latestKey} rejected ${(rate * 100).toFixed(1)}% (>${stopRate * 100}%) under ${currentPrompt}. Fix generator prompt before continuing.`,
    );
  }
}

async function processOne(
  scenario: ScenarioRecord,
  attemptsSoFar: number,
): Promise<RawAttempt> {
  const config = loadConfig();
  const generated = await generateCall(scenario);
  // Summarize from the clean transcript so the summary reflects what happened on the call.
  const summary = await writeSummaryForScenario(scenario, generated.turns);

  const light =
    scenario.scenario.difficulty !== "asr_errors" &&
    shouldApplyLightNoise(scenario.meta.seed);
  const noisy = injectNoise({
    turns: generated.turns,
    difficulty: scenario.scenario.difficulty,
    keyFacts: scenario.scenario.key_facts,
    seed: scenario.meta.seed + 17,
    forceLightOnNonAsr: light,
  });

  const validation = await validateRecord({
    scenario: scenario.scenario,
    turns: noisy.turns,
  });

  const record: RawAttempt = {
    id: scenario.id,
    split: "pending",
    scenario: scenario.scenario,
    transcript_clean: generated.turns,
    transcript: noisy.turns,
    expected_output: {
      intent: scenario.expected_output.intent,
      secondary_intents: scenario.expected_output.secondary_intents,
      summary,
      outcome: scenario.expected_output.outcome,
      next_step: scenario.expected_output.next_step,
      sentiment: scenario.expected_output.sentiment,
      disposition_code: scenario.expected_output.disposition_code,
    },
    meta: {
      template_id: scenario.meta.template_id,
      seed: scenario.meta.seed,
      generator_model: generated.generator_model,
      validator_model: config.validator.model,
      prompt_version: scenario.meta.prompt_version,
      noise_level: noisy.noise_level,
      noise_log: noisy.noise_log,
      validation: {
        blind_match: validation.blind_match,
        fidelity_pass: validation.fidelity_pass,
        attempts: attemptsSoFar,
        rejection_reasons: validation.reasons,
        blind_prediction: validation.blind,
      },
    },
    accepted: validation.accept,
    rejection_reasons: validation.reasons,
  };

  return record;
}

async function main(): Promise<void> {
  const args = parseArgs(process.argv.slice(2));
  const config = loadConfig();
  const taxonomy = loadTaxonomy();

  const scenarioLimit = args.dryRun ?? args.limit;
  const scenarios = sampleScenarios({
    limit: scenarioLimit,
  });
  writeJsonl(rootJoin("data", "scenarios.jsonl"), scenarios);
  console.log(`Sampled ${scenarios.length} scenarios`);

  const rawPath = rootJoin("data", "raw", "attempts.jsonl");
  fs.mkdirSync(rootJoin("data", "raw"), { recursive: true });
  const doneIds = existingIdsFromJsonl(rawPath);
  const limit = pLimit(config.concurrency);

  const accepted: FullRecord[] = [];
  // Load prior accepts for resume
  for (const row of readJsonl<RawAttempt>(rawPath)) {
    if (row.accepted) {
      accepted.push(row);
    }
  }

  const target = args.dryRun ?? args.target ?? config.target_accepted;
  const maxRetries = config.max_retries;

  // Normal run: skip anything already attempted (resume).
  // Retry run: skip only scenarios that already have an accepted record, and
  // shift seeds by round so the retries are not repeats of earlier attempts.
  const acceptedIds = new Set(accepted.map((r) => r.id));
  // Expanded samples can repeat scenario content already in the raw store under a new ID; skip those.
  const contentKey = (s: ScenarioRecord) => JSON.stringify([s.scenario.key_facts, s.scenario.constraints]);
  const seenContent = new Set(readJsonl<RawAttempt>(rawPath).map((r) => contentKey(r)));
  const baseWork = args.retryUnaccepted
    ? scenarios.filter((s) => !acceptedIds.has(s.id))
    : scenarios.filter((s) => !doneIds.has(s.id) && !seenContent.has(contentKey(s)));
  const heldOutSubIntents = new Set(Object.values(taxonomy.intents).map((meta) => meta.held_out));
  const eligibleWork = args.excludeHeldOut
    ? baseWork.filter((s) => !heldOutSubIntents.has(s.scenario.sub_intent))
    : baseWork;
  const cellWork = args.cell
    ? eligibleWork.filter((s) => `${s.scenario.intent}|${s.scenario.difficulty}` === args.cell)
    : eligibleWork;
  // With a cap, take evenly spaced scenarios so the batch spans every sub-intent/combo in the cell.
  const step = args.maxScenarios ? Math.max(1, Math.floor(cellWork.length / args.maxScenarios)) : 1;
  const work = args.maxScenarios
    ? cellWork.filter((_, i) => i % step === 0).slice(0, args.maxScenarios)
    : cellWork;
  const seedOffset = args.retryUnaccepted ? (args.round ?? 1) * 7919 : 0;
  console.log(
    `Processing ${work.length} scenarios (${args.retryUnaccepted ? `retry round ${args.round ?? 1}, ${acceptedIds.size} already accepted` : `${doneIds.size} already in raw`})`,
  );

  await Promise.all(
    work.map((scenario) =>
      limit(async () => {
        if (accepted.length >= target && !args.dryRun) {
          return;
        }

        let attempt = 1;
        let last: RawAttempt | null = null;
        while (attempt <= maxRetries + 1) {
          try {
            const mutated: ScenarioRecord = {
              ...scenario,
              meta: {
                ...scenario.meta,
                seed: scenario.meta.seed + attempt * 1009 + seedOffset,
              },
            };
            last = await processOne(mutated, attempt);
            appendJsonl(rawPath, last);
            rejectionRateGuard(rawPath, config.rejection_rate_stop);

            if (last.accepted) {
              accepted.push(last);
              console.log(`ACCEPT ${last.id} (attempt ${attempt})`);
              break;
            }
            console.log(
              `REJECT ${scenario.id} attempt ${attempt}: ${(last.rejection_reasons ?? []).join(",")}`,
            );
          } catch (err) {
            const message = err instanceof Error ? err.message : String(err);
            console.error(`ERROR ${scenario.id} attempt ${attempt}: ${message}`);
            if (message.includes("Rejection-rate bias")) {
              throw err;
            }
          }
          attempt += 1;
        }

        if (last && !last.accepted) {
          console.log(`DROP ${scenario.id} after retries`);
        }
      }),
    ),
  );

  if (args.dryRun) {
    const dryRows = readJsonl<RawAttempt>(rawPath).slice(-args.dryRun);
    console.log("\n=== DRY RUN PREVIEW ===\n");
    for (const row of dryRows) {
      console.log(JSON.stringify(row, null, 2));
      console.log("\n---\n");
    }
    console.log(
      `Dry run complete. Accepted in this raw file: ${readJsonl<RawAttempt>(rawPath).filter((r) => r.accepted).length}`,
    );
    console.log("STOP for Nikhil review before a full paid run.");
    return;
  }

  const uniqueAccepted = new Map<string, FullRecord>();
  for (const row of readJsonl<RawAttempt>(rawPath)) {
    if (row.accepted) uniqueAccepted.set(row.id, row);
  }
  const list = [...uniqueAccepted.values()];
  console.log(
    `Pilot/full complete. Accepted unique=${list.length}. Run target=${target}. Config target=${config.target_accepted}.`,
  );

  if (args.skipSplit || list.length < config.target_accepted) {
    console.log(
      `Skipping dedupe/split/SFT (skipSplit=${Boolean(args.skipSplit)} or accepted ${list.length} < ${config.target_accepted}). Inspect data/raw/attempts.jsonl.`,
    );
    return;
  }

  const splitRows = dedupeAndSplit(list);
  writeFinalSplits(splitRows);
  writeSftFiles(splitRows);
  console.log(
    `Wrote final splits. Accepted unique=${list.length}. Categories=${Object.keys(taxonomy.intents).length}`,
  );
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
