import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, ScenarioRecord } from "./lib/types.js";
import { summaryCoversFacts, writeSummaryForScenario } from "./write_summaries.js";

type RawAttempt = FullRecord & {
  accepted: boolean;
  rejection_reasons?: string[];
};

/**
 * Usage:
 *   tsx gen/resummarize.ts --ids HC-0001,HC-0002
 *   tsx gen/resummarize.ts --failing      (accepted rows whose summary fails the current coverage check)
 *
 * Rewrites expected_output.summary from the clean transcript. A row whose new
 * summary still fails after retries keeps its old summary and is reported.
 */
function parseMode(argv: string[]): { ids?: string[]; failing: boolean } {
  if (argv.includes("--failing")) return { failing: true };
  const idx = argv.indexOf("--ids");
  if (idx < 0 || !argv[idx + 1]) {
    throw new Error("Usage: tsx gen/resummarize.ts --ids HC-0001,HC-0002 | --failing");
  }
  const ids = argv[idx + 1]
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  return { ids, failing: false };
}

function isFailing(row: RawAttempt): boolean {
  return !summaryCoversFacts(
    row.expected_output.summary,
    row.scenario.key_facts,
    row.scenario.constraints,
  );
}

async function main(): Promise<void> {
  const mode = parseMode(process.argv.slice(2));
  const rawPath = rootJoin("data", "raw", "attempts.jsonl");
  const rows = readJsonl<RawAttempt>(rawPath);

  const targets = mode.failing
    ? rows.filter((r) => r.accepted && isFailing(r))
    : rows.filter((r) => mode.ids?.includes(r.id));

  if (!mode.failing) {
    const found = new Set(targets.map((r) => r.id));
    const missing = (mode.ids ?? []).filter((id) => !found.has(id));
    if (missing.length) {
      throw new Error(`IDs not found in raw store: ${missing.join(", ")}. Nothing written.`);
    }
  }

  console.log(`[resummarize] ${targets.length} row(s) to rewrite (${mode.failing ? "failing check" : "by id"})`);

  let updated = 0;
  const kept: string[] = [];
  for (const row of targets) {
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
    try {
      const after = await writeSummaryForScenario(asScenario, row.transcript_clean);
      row.expected_output.summary = after;
      updated += 1;
      console.log(`[resummarize] ${row.id}\n  before: ${before}\n  after:  ${after}`);
    } catch (err) {
      kept.push(row.id);
      const message = err instanceof Error ? err.message : String(err);
      console.error(`[resummarize] KEPT OLD ${row.id}: ${message}`);
    }
  }

  writeJsonl(rawPath, rows);
  console.log(`[resummarize] wrote ${updated} updated row(s) to ${rawPath}; kept old summary for ${kept.length}`);
  if (kept.length) console.log(`[resummarize] kept: ${kept.join(", ")}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
