import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, ScenarioRecord } from "./lib/types.js";
import { writeSummaryForScenario } from "./write_summaries.js";

type RawAttempt = FullRecord & {
  accepted: boolean;
  rejection_reasons?: string[];
};

function parseIds(argv: string[]): string[] {
  const idx = argv.indexOf("--ids");
  if (idx < 0 || !argv[idx + 1]) {
    throw new Error("Usage: tsx gen/resummarize.ts --ids HC-0001,HC-0002");
  }
  return argv[idx + 1]
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

/**
 * Rewrite expected_output.summary for existing raw rows using the current
 * summarizer, which reads the clean transcript.
 */
async function main(): Promise<void> {
  const ids = parseIds(process.argv.slice(2));
  const rawPath = rootJoin("data", "raw", "attempts.jsonl");
  const rows = readJsonl<RawAttempt>(rawPath);

  let updated = 0;
  for (const row of rows) {
    if (!ids.includes(row.id)) continue;

    const asScenario: ScenarioRecord = {
      id: row.id,
      scenario: row.scenario,
      expected_output: row.expected_output,
      meta: {
        template_id: row.meta.template_id,
        seed: row.meta.seed,
        prompt_version: row.meta.prompt_version,
      },
    };

    const before = row.expected_output.summary;
    const after = await writeSummaryForScenario(asScenario, row.transcript_clean);
    row.expected_output.summary = after;
    updated += 1;
    console.log(`[resummarize] ${row.id}\n  before: ${before}\n  after:  ${after}`);
  }

  if (updated !== ids.length) {
    throw new Error(`Expected to update ${ids.length} rows, updated ${updated}. Nothing written.`);
  }

  writeJsonl(rawPath, rows);
  console.log(`[resummarize] wrote ${updated} updated rows to ${rawPath}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
