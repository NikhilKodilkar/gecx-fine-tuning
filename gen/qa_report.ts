import fs from "node:fs";
import { readJsonl } from "./lib/jsonl.js";
import { loadTaxonomy } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord } from "./lib/types.js";

type RawAttempt = FullRecord & { accepted?: boolean; rejection_reasons?: string[] };

function histogram(values: number[], bucket = 5): string {
  if (values.length === 0) return "(none)";
  const min = Math.min(...values);
  const max = Math.max(...values);
  const lines: string[] = [];
  for (let start = min; start <= max; start += bucket) {
    const end = start + bucket - 1;
    const count = values.filter((v) => v >= start && v <= end).length;
    lines.push(`  ${start}-${end}: ${count}`);
  }
  return lines.join("\n");
}

function main(): void {
  const taxonomy = loadTaxonomy();
  const splits = ["train", "val", "test_iid", "test_novel"] as const;
  const bySplit: Record<string, FullRecord[]> = {};
  for (const split of splits) {
    bySplit[split] = readJsonl<FullRecord>(
      rootJoin("data", "final", `${split}.jsonl`),
    );
  }
  const all = splits.flatMap((s) => bySplit[s] ?? []);
  const raw = readJsonl<RawAttempt>(rootJoin("data", "raw", "attempts.jsonl"));

  const lines: string[] = [];
  lines.push("# QA Report — GECX Post-Call Dataset");
  lines.push("");
  lines.push(`Generated: ${new Date().toISOString()}`);
  lines.push(`Total final records: ${all.length}`);
  lines.push("");

  lines.push("## Split counts");
  for (const split of splits) {
    lines.push(`- ${split}: ${(bySplit[split] ?? []).length}`);
  }
  lines.push("");

  lines.push("## Counts by split × category × sub_intent × difficulty");
  lines.push("");
  for (const split of splits) {
    lines.push(`### ${split}`);
    const rows = bySplit[split] ?? [];
    const map = new Map<string, number>();
    for (const row of rows) {
      const key = [
        row.scenario.intent,
        row.scenario.sub_intent,
        row.scenario.difficulty,
      ].join(" | ");
      map.set(key, (map.get(key) ?? 0) + 1);
    }
    for (const [key, n] of [...map.entries()].sort()) {
      lines.push(`- ${key}: ${n}`);
    }
    lines.push("");
  }

  lines.push("## Rejection stats (raw attempts)");
  const cell = new Map<string, { total: number; rejected: number }>();
  const reasonCounts = new Map<string, number>();
  for (const row of raw) {
    const key = `${row.scenario.intent}|${row.scenario.difficulty}`;
    const c = cell.get(key) ?? { total: 0, rejected: 0 };
    c.total += 1;
    if (row.accepted === false) c.rejected += 1;
    cell.set(key, c);
    for (const reason of row.rejection_reasons ?? row.meta.validation.rejection_reasons ?? []) {
      reasonCounts.set(reason, (reasonCounts.get(reason) ?? 0) + 1);
    }
  }
  for (const [key, c] of [...cell.entries()].sort()) {
    const rate = c.total ? ((c.rejected / c.total) * 100).toFixed(1) : "0";
    lines.push(`- ${key}: ${c.rejected}/${c.total} rejected (${rate}%)`);
  }
  lines.push("");
  lines.push("### Top rejection reasons");
  for (const [reason, n] of [...reasonCounts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 20)) {
    lines.push(`- ${reason}: ${n}`);
  }
  lines.push("");

  const turns = all.map((r) => r.transcript.length);
  const words = all.map((r) =>
    r.transcript.reduce((acc, t) => acc + t.text.split(" ").length, 0),
  );
  lines.push("## Turn-length histogram");
  lines.push(histogram(turns, 2));
  lines.push("");
  lines.push("## Word-count histogram");
  lines.push(histogram(words, 50));
  lines.push("");

  const agents = new Set<string>();
  const openings = new Set<string>();
  for (const row of all) {
    const firstAgent = row.transcript_clean.find((t) => t.speaker === "agent");
    if (firstAgent) {
      openings.add(firstAgent.text.slice(0, 80));
      const parts = firstAgent.text.split(" ");
      // crude name grab: token after "this is"
      const lower = firstAgent.text.toLowerCase();
      const marker = "this is ";
      const idx = lower.indexOf(marker);
      if (idx >= 0) {
        const after = firstAgent.text.slice(idx + marker.length).split(" ")[0] ?? "";
        const name = after.replaceAll(",", "").replaceAll(".", "");
        if (name) agents.add(name);
      }
    }
  }
  lines.push(`## Distinct agent names (heuristic): ${agents.size}`);
  lines.push(`## Distinct openings (first 80 chars): ${openings.size}`);
  lines.push("");

  lines.push("## Noise stats");
  const byLevel = new Map<string, number[]>();
  for (const row of all) {
    const level = row.meta.noise_level;
    const list = byLevel.get(level) ?? [];
    list.push(row.meta.noise_log?.length ?? 0);
    byLevel.set(level, list);
  }
  for (const [level, counts] of byLevel) {
    const avg = counts.length
      ? counts.reduce((a, b) => a + b, 0) / counts.length
      : 0;
    lines.push(`- ${level}: n=${counts.length}, avg_errors=${avg.toFixed(2)}`);
  }
  lines.push("");

  lines.push("## Random examples (10 per category)");
  for (const intent of Object.keys(taxonomy.intents)) {
    lines.push(`### ${intent}`);
    const pool = all.filter((r) => r.scenario.intent === intent);
    const sample = pool.slice(0, 10);
    for (const row of sample) {
      lines.push("");
      lines.push(`#### ${row.id} (${row.split})`);
      lines.push("```json");
      lines.push(JSON.stringify(row, null, 2));
      lines.push("```");
    }
    lines.push("");
  }

  const outPath = rootJoin("reports", "qa_report.md");
  fs.mkdirSync(rootJoin("reports"), { recursive: true });
  fs.writeFileSync(outPath, lines.join("\n"), "utf8");
  console.log(`Wrote ${outPath}`);
}

main();
