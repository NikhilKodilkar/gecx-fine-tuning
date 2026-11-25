/**
 * GECX v4.2: recompute disposition_code from intent+outcome (DISP).
 * Deterministic only. Usage: npx tsx gen/fix_stable_v4_2.ts
 */
import fs from "node:fs";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { dispositionCode } from "./lib/disposition.js";
import { loadTaxonomy } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, Outcome } from "./lib/types.js";

type AuditChange = {
  field: string;
  old: string;
  new: string;
  reason: string;
  check_id: string;
  confidence?: string;
};

type Row = FullRecord & {
  accepted?: boolean;
  meta: FullRecord["meta"] & { audit_changes?: AuditChange[] };
};

function recordChange(row: Row, change: AuditChange): void {
  row.meta.audit_changes = [...(row.meta.audit_changes ?? []), change];
}

function fixFile(
  src: string,
  dest: string,
  taxonomy: ReturnType<typeof loadTaxonomy>,
): { total: number; changed: number; bySplit: Record<string, number> } {
  const rows = readJsonl<Row>(src).map((r) => structuredClone(r));
  let changed = 0;
  const bySplit: Record<string, number> = {};
  for (const row of rows) {
    const intent = row.expected_output.intent;
    const outcome = row.expected_output.outcome as Outcome;
    const want = dispositionCode(taxonomy, intent, outcome);
    const old = row.expected_output.disposition_code;
    if (old !== want) {
      row.expected_output.disposition_code = want;
      recordChange(row, {
        field: "disposition_code",
        old,
        new: want,
        reason: "recomputed from intent+outcome",
        check_id: "DISP",
        confidence: "high",
      });
      changed += 1;
      const split = row.split || "pending";
      bySplit[split] = (bySplit[split] ?? 0) + 1;
    }
  }
  writeJsonl(dest, rows);
  return { total: rows.length, changed, bySplit };
}

function countMismatches(path: string, taxonomy: ReturnType<typeof loadTaxonomy>): number {
  const rows = readJsonl<Row>(path);
  let n = 0;
  for (const row of rows) {
    const want = dispositionCode(
      taxonomy,
      row.expected_output.intent,
      row.expected_output.outcome as Outcome,
    );
    if (row.expected_output.disposition_code !== want) n += 1;
  }
  return n;
}

function main(): void {
  const taxonomy = loadTaxonomy();
  const stable = fixFile(
    rootJoin("reports", "gecx_stable_v4_1.jsonl"),
    rootJoin("reports", "gecx_stable_v4_2.jsonl"),
    taxonomy,
  );
  const quar = fixFile(
    rootJoin("reports", "gecx_quarantine_v4_1.jsonl"),
    rootJoin("reports", "gecx_quarantine_v4_2.jsonl"),
    taxonomy,
  );

  const stableMismatch = countMismatches(
    rootJoin("reports", "gecx_stable_v4_2.jsonl"),
    taxonomy,
  );
  const quarMismatch = countMismatches(
    rootJoin("reports", "gecx_quarantine_v4_2.jsonl"),
    taxonomy,
  );
  if (stableMismatch || quarMismatch) {
    throw new Error(`DISP left mismatches stable=${stableMismatch} quar=${quarMismatch}`);
  }

  const report = { stable, quarantine: quar, stable_mismatch: 0, quarantine_mismatch: 0 };
  fs.writeFileSync(
    rootJoin("reports", "_v4_2_disp.json"),
    JSON.stringify(report, null, 2),
    "utf8",
  );
  console.log(JSON.stringify(report, null, 2));
}

main();
