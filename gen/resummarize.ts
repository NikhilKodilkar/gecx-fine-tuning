import fs from "node:fs";
import pLimit from "p-limit";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { loadConfig } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, ScenarioRecord, Split } from "./lib/types.js";
import { writeSftFiles } from "./split.js";
import {
  summaryCoversFacts,
  summaryWithinLength,
  writeSummaryForScenario,
} from "./write_summaries.js";

type RawAttempt = FullRecord & {
  accepted: boolean;
  rejection_reasons?: string[];
};

/**
 * Usage:
 *   tsx gen/resummarize.ts --ids HC-0001,HC-0002
 *   tsx gen/resummarize.ts --failing
 *   tsx gen/resummarize.ts --prompt-versions gen-v1,gen-v1.1
 *
 * Rewrites expected_output.summary from the clean transcript using the current
 * summarizer prompt. A row whose new summary still fails after retries keeps
 * its old summary and is reported. With --sync-final (default on), also patches
 * data/final, rebuilds data/sft, and refreshes the combined export.
 */
function parseArgs(argv: string[]): {
  ids?: string[];
  failing: boolean;
  promptVersions?: string[];
  syncFinal: boolean;
} {
  const syncFinal = !argv.includes("--no-sync-final");
  if (argv.includes("--failing")) {
    return { failing: true, syncFinal };
  }
  const pvIdx = argv.indexOf("--prompt-versions");
  if (pvIdx >= 0 && argv[pvIdx + 1]) {
    return {
      failing: false,
      syncFinal,
      promptVersions: argv[pvIdx + 1]
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
    };
  }
  const idx = argv.indexOf("--ids");
  if (idx < 0 || !argv[idx + 1]) {
    throw new Error(
      "Usage: tsx gen/resummarize.ts --ids HC-0001,HC-0002 | --failing | --prompt-versions gen-v1,gen-v1.1 [--no-sync-final]",
    );
  }
  return {
    failing: false,
    syncFinal,
    ids: argv[idx + 1]
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean),
  };
}

async function syncFinalAndExport(summaryById: Map<string, string>): Promise<void> {
  const splits: Split[] = ["train", "val", "test_iid", "test_novel"];
  const allFinal: FullRecord[] = [];
  let patched = 0;

  for (const split of splits) {
    const path = rootJoin("data", "final", `${split}.jsonl`);
    if (!fs.existsSync(path)) continue;
    const rows = readJsonl<FullRecord>(path);
    for (const row of rows) {
      const next = summaryById.get(row.id);
      if (next && next !== row.expected_output.summary) {
        row.expected_output.summary = next;
        patched += 1;
      }
      allFinal.push(row);
    }
    writeJsonl(path, rows);
  }

  writeSftFiles(allFinal);
  console.log(`[resummarize] synced final/sft: patched ${patched} final row(s)`);

  // Refresh the combined export from unique accepted + current split labels.
  const rawPath = rootJoin("data", "raw", "attempts.jsonl");
  const splitOf = new Map<string, string>();
  for (const row of allFinal) {
    if (row.split) splitOf.set(row.id, row.split);
  }
  const unique = new Map<string, RawAttempt>();
  for (const row of readJsonl<RawAttempt>(rawPath)) {
    if (row.accepted) unique.set(row.id, row);
  }
  const exportDir = rootJoin("data", "export");
  fs.mkdirSync(exportDir, { recursive: true });
  const exportRows = [...unique.values()].map((row) => {
    const split = splitOf.get(row.id) ?? "unassigned_held_out";
    const { rejection_reasons: _r, ...rest } = row;
    return { ...rest, split };
  });
  const exportPath = rootJoin("data", "export", "gecx_dataset_2071.jsonl");
  const tmpPath = `${exportPath}.tmp`;
  writeJsonl(tmpPath, exportRows);
  fs.renameSync(tmpPath, exportPath);
  console.log(`[resummarize] refreshed export with ${exportRows.length} row(s)`);
}

async function main(): Promise<void> {
  const args = parseArgs(process.argv.slice(2));
  const config = loadConfig();
  const rawPath = rootJoin("data", "raw", "attempts.jsonl");
  const rows = readJsonl<RawAttempt>(rawPath);

  const matches = (row: RawAttempt): boolean => {
    if (!row.accepted) return false;
    if (args.failing) {
      return (
        !summaryCoversFacts(
          row.expected_output.summary,
          row.scenario.key_facts,
          row.scenario.constraints,
        ) || !summaryWithinLength(row.expected_output.summary)
      );
    }
    if (args.promptVersions) {
      return args.promptVersions.includes(row.meta.prompt_version);
    }
    return Boolean(args.ids?.includes(row.id));
  };

  const targets = rows.filter(matches);

  if (args.ids) {
    const found = new Set(targets.map((r) => r.id));
    const missing = args.ids.filter((id) => !found.has(id));
    if (missing.length) {
      throw new Error(`IDs not found as accepted in raw store: ${missing.join(", ")}. Nothing written.`);
    }
  }

  // One work item per unique ID (latest matching accepted row index).
  const latestIndexById = new Map<string, number>();
  for (let i = 0; i < rows.length; i += 1) {
    if (matches(rows[i]!)) latestIndexById.set(rows[i]!.id, i);
  }
  const workIndexes = [...latestIndexById.values()];

  const modeLabel = args.failing
    ? "failing check"
    : args.promptVersions
      ? `prompt versions ${args.promptVersions.join(",")}`
      : "by id";
  console.log(
    `[resummarize] ${workIndexes.length} unique id(s) to rewrite (${modeLabel}); concurrency=${config.concurrency}`,
  );

  const limit = pLimit(config.concurrency);
  let updated = 0;
  const kept: string[] = [];
  const summaryById = new Map<string, string>();

  await Promise.all(
    workIndexes.map((idx) =>
      limit(async () => {
        const row = rows[idx]!;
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
          // Patch every accepted row for this id so duplicates stay consistent.
          for (const r of rows) {
            if (r.id === row.id && r.accepted) {
              r.expected_output.summary = after;
            }
          }
          summaryById.set(row.id, after);
          updated += 1;
          console.log(`[resummarize] ${row.id}\n  before: ${before}\n  after:  ${after}`);
        } catch (err) {
          kept.push(row.id);
          summaryById.set(row.id, before);
          const message = err instanceof Error ? err.message : String(err);
          console.error(`[resummarize] KEPT OLD ${row.id}: ${message}`);
        }
      }),
    ),
  );

  writeJsonl(rawPath, rows);
  console.log(
    `[resummarize] wrote ${updated} updated id(s) to ${rawPath}; kept old summary for ${kept.length}`,
  );
  if (kept.length) console.log(`[resummarize] kept: ${kept.join(", ")}`);

  if (args.syncFinal) {
    await syncFinalAndExport(summaryById);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
