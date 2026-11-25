/**
 * GECX v4.1: D10R re-judge (14 calls) → gecx_stable_v4_1.jsonl + audit.
 * Usage: npx tsx gen/fix_stable_v4_1.ts
 */
import fs from "node:fs";
import pLimit from "p-limit";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import { rootJoin } from "./lib/paths.js";
import { assertNoQuarantine } from "./split.js";
import type { FullRecord, Split, Turn } from "./lib/types.js";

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
  meta: FullRecord["meta"] & {
    quarantine?: boolean;
    drop_reason?: string;
    audit_changes?: AuditChange[];
    original_split?: Split;
  };
};

type DriftResult = {
  drift: boolean;
  evidence_turns?: number[];
  evidence_quote?: string;
  confidence: "high" | "low";
  rationale?: string;
};

/** Removed in v4; re-judge — restore if no drift. */
const RESTORE_CANDIDATES = [
  "HC-0054",
  "HC-0058",
  "HC-0073",
  "HC-0104",
  "HC-2485",
  "HC-2600",
  "HC-2780",
  "HC-2921",
  "HC-2933",
] as const;

/** Kept in v4 stable; re-judge — quarantine if drift. */
const DROP_CANDIDATES = [
  "HC-0424",
  "HC-3053",
  "HC-3034",
  "HC-3038",
  "HC-0480",
] as const;

function recordChange(row: Row, change: AuditChange): void {
  row.meta.audit_changes = [...(row.meta.audit_changes ?? []), change];
}

function tokenize(text: string): string[] {
  const lower = text.toLowerCase();
  const parts: string[] = [];
  let buf = "";
  for (const ch of lower) {
    const ok = (ch >= "a" && ch <= "z") || (ch >= "0" && ch <= "9");
    if (ok) buf += ch;
    else if (buf) {
      parts.push(buf);
      buf = "";
    }
  }
  if (buf) parts.push(buf);
  return parts;
}

function shingleJaccard(a: string, b: string, size = 3): number {
  const ta = tokenize(a);
  const tb = tokenize(b);
  if (!ta.length || !tb.length) return 0;
  const sa = new Set<string>();
  const sb = new Set<string>();
  const add = (tokens: string[], set: Set<string>) => {
    if (tokens.length < size) {
      set.add(tokens.join(" "));
      return;
    }
    for (let i = 0; i <= tokens.length - size; i += 1) {
      set.add(tokens.slice(i, i + size).join(" "));
    }
  };
  add(ta, sa);
  add(tb, sb);
  let inter = 0;
  for (const x of sa) if (sb.has(x)) inter += 1;
  const union = sa.size + sb.size - inter;
  return union === 0 ? 0 : inter / union;
}

function transcriptText(r: Row): string {
  return r.transcript_clean.map((t) => t.text).join(" ");
}

async function withRetry<T>(label: string, fn: () => Promise<T>, attempts = 4): Promise<T> {
  let last: unknown;
  for (let i = 1; i <= attempts; i += 1) {
    try {
      return await fn();
    } catch (err) {
      last = err;
      const message = err instanceof Error ? err.message : String(err);
      const fatal =
        message.includes("402") ||
        message.includes("PAYMENT_REQUIRED") ||
        message.includes("used up its serverless credit");
      const transient =
        !fatal &&
        (message.includes("fetch failed") ||
          message.includes("Timeout") ||
          message.includes("429") ||
          message.includes("503") ||
          message.includes("502") ||
          message.includes("412"));
      console.error(`[v4.1] retry ${i}/${attempts} ${label}: ${message.slice(0, 160)}`);
      if (fatal || !transient || i === attempts) break;
      await new Promise((r) => setTimeout(r, 1500 * i));
    }
  }
  throw last instanceof Error ? last : new Error(String(last));
}

async function judgeDrift(row: Row): Promise<DriftResult> {
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: 0,
    json: true,
    max_tokens: 384,
    messages: [
      { role: "system", content: readPrompt("d10_drift_judge.md") },
      {
        role: "user",
        content: JSON.stringify({
          id: row.id,
          intent: row.expected_output.intent,
          sub_intent: row.scenario.sub_intent,
          label_guide_d10: readPrompt("label_guide_v3.md"),
          transcript: row.transcript_clean,
        }),
      },
    ],
  });
  const parsed = extractAndUnwrapJson(content) as DriftResult;
  if (typeof parsed.drift !== "boolean") throw new Error(`bad drift for ${row.id}`);
  if (parsed.confidence !== "high" && parsed.confidence !== "low") {
    parsed.confidence = "low";
  }
  return parsed;
}

function loadOriginalSplits(): Map<string, Split> {
  const map = new Map<string, Split>();
  const v3 = readJsonl<Row>(rootJoin("reports", "gecx_stable_v3.jsonl"));
  for (const r of v3) map.set(r.id, r.split);
  return map;
}

function countLabels(rows: Row[]): {
  bySplit: Record<string, Record<string, Record<string, number>>>;
  lowSupportNext: string[];
} {
  const fields = ["intent", "outcome", "next_step", "sentiment", "next_step_clear"] as const;
  const bySplit: Record<string, Record<string, Record<string, number>>> = {};
  for (const r of rows) {
    const split = r.split;
    if (!bySplit[split]) bySplit[split] = {};
    for (const f of fields) {
      if (!bySplit[split]![f]) bySplit[split]![f] = {};
      const val =
        f === "next_step_clear"
          ? String(r.expected_output.next_step_clear)
          : String((r.expected_output as Record<string, unknown>)[f] ?? "");
      bySplit[split]![f]![val] = (bySplit[split]![f]![val] ?? 0) + 1;
    }
  }
  const trainNext = bySplit.train?.next_step ?? {};
  const lowSupportNext = Object.entries(trainNext)
    .filter(([, n]) => n < 20)
    .map(([k]) => k)
    .sort();
  return { bySplit, lowSupportNext };
}

function formatCountTable(
  title: string,
  counts: Record<string, number> | undefined,
): string {
  if (!counts) return `### ${title}\n\n_none_\n`;
  const rows = Object.entries(counts).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  return [
    `### ${title}`,
    ``,
    `| Label | Count |`,
    `|---|---|`,
    ...rows.map(([k, v]) => `| \`${k}\` | ${v} |`),
    ``,
  ].join("\n");
}

async function main(): Promise<void> {
  const config = loadConfig();
  const limit = pLimit(Math.min(config.concurrency, 3));
  const originalSplits = loadOriginalSplits();

  const stable = readJsonl<Row>(rootJoin("reports", "gecx_stable_v4.jsonl")).map((r) =>
    structuredClone(r),
  );
  const quar = readJsonl<Row>(rootJoin("reports", "gecx_quarantine_v4.jsonl")).map((r) =>
    structuredClone(r),
  );
  const byStable = new Map(stable.map((r) => [r.id, r]));
  const byQuar = new Map(quar.map((r) => [r.id, r]));

  const restored: string[] = [];
  const newlyDropped: string[] = [];
  const lowConf: Array<{ id: string; group: string; drift: boolean; rationale?: string }> = [];
  const keptV4: string[] = [];

  const allIds = [...RESTORE_CANDIDATES, ...DROP_CANDIDATES];
  const results = new Map<string, DriftResult>();

  await Promise.all(
    allIds.map((id) =>
      limit(async () => {
        const row = byStable.get(id) ?? byQuar.get(id);
        if (!row) throw new Error(`missing ${id}`);
        const judged = await withRetry(`d10r ${id}`, () => judgeDrift(row));
        results.set(id, judged);
        console.log(
          `[v4.1] ${id} drift=${judged.drift} conf=${judged.confidence} ${judged.rationale?.slice(0, 80) ?? ""}`,
        );
      }),
    ),
  );

  for (const id of RESTORE_CANDIDATES) {
    const judged = results.get(id)!;
    const row = byQuar.get(id);
    if (!row) throw new Error(`restore candidate not in quarantine: ${id}`);

    if (judged.confidence === "low") {
      lowConf.push({
        id,
        group: "restore_candidate",
        drift: judged.drift,
        rationale: judged.rationale,
      });
      keptV4.push(id);
      continue;
    }

    if (judged.drift === false) {
      let split = originalSplits.get(id);
      if (!split || split === "pending") {
        throw new Error(`no original split for ${id}`);
      }
      // Prefer an existing template peer's split so restore does not create new leakage.
      const peers = stable.filter((s) => s.meta.template_id === row.meta.template_id);
      if (peers.length && peers[0]!.split !== split) {
        console.warn(
          `[v4.1] ${id}: original split ${split} → ${peers[0]!.split} to match template peer ${peers[0]!.id}`,
        );
        split = peers[0]!.split;
      }
      if (split === "train") {
        const text = transcriptText(row);
        for (const s of stable.filter((x) => x.split === "train")) {
          if (shingleJaccard(text, transcriptText(s)) > 0.8) {
            throw new Error(`leakage restoring ${id} into train`);
          }
        }
        const taxonomy = loadTaxonomy();
        const held = new Set(Object.values(taxonomy.intents).map((m) => m.held_out));
        if (held.has(row.scenario.sub_intent)) {
          throw new Error(`cannot restore held-out sub_intent ${id} into train`);
        }
      }

      row.split = split;
      row.meta.quarantine = false;
      row.accepted = true;
      delete row.meta.drop_reason;
      if (id === "HC-2780") {
        row.expected_output.next_step = "clarify_with_patient";
        row.scenario.required_next_step = "clarify_with_patient";
      }
      recordChange(row, {
        field: "quarantine",
        old: "true",
        new: "false",
        reason: `D10R: not drift under updated rule; restore split=${split}`,
        check_id: "D10R",
        confidence: "high",
      });
      stable.push(row);
      restored.push(id);
    } else {
      keptV4.push(id);
    }
  }

  for (const id of DROP_CANDIDATES) {
    const judged = results.get(id)!;
    const row = byStable.get(id);
    if (!row) throw new Error(`drop candidate not in stable: ${id}`);

    if (judged.confidence === "low") {
      lowConf.push({
        id,
        group: "drop_candidate",
        drift: judged.drift,
        rationale: judged.rationale,
      });
      keptV4.push(id);
      continue;
    }

    if (judged.drift === true) {
      const idx = stable.findIndex((r) => r.id === id);
      if (idx < 0) throw new Error(`stable missing ${id}`);
      const [removed] = stable.splice(idx, 1);
      removed!.meta.quarantine = true;
      removed!.accepted = false;
      removed!.meta.drop_reason = "D10";
      removed!.meta.original_split = removed!.split;
      removed!.split = "pending";
      recordChange(removed!, {
        field: "quarantine",
        old: "false",
        new: "true",
        reason: "D10R: billing is main topic / charge dispute under updated rule",
        check_id: "D10R",
        confidence: "high",
      });
      const existing = byQuar.get(id);
      if (existing) Object.assign(existing, removed);
      else quar.push(removed!);
      newlyDropped.push(id);
    } else {
      keptV4.push(id);
    }
  }

  // Dedup stable
  const stableById = new Map(stable.map((r) => [r.id, r]));
  const stableOut = [...stableById.values()];
  writeJsonl(rootJoin("reports", "gecx_stable_v4_1.jsonl"), stableOut);
  writeJsonl(rootJoin("reports", "gecx_quarantine_v4_1.jsonl"), quar);

  const taxonomy = loadTaxonomy();
  const held = new Set(Object.values(taxonomy.intents).map((m) => m.held_out));
  const heldInTrain = stableOut.filter(
    (r) => r.split === "train" && held.has(r.scenario.sub_intent),
  ).length;
  const mismatch = stableOut.filter(
    (r) =>
      r.scenario.required_next_step !== r.expected_output.next_step ||
      r.scenario.caller_mood_end !== r.expected_output.sentiment ||
      r.scenario.outcome !== r.expected_output.outcome ||
      r.scenario.intent !== r.expected_output.intent,
  ).length;

  const splits: Record<string, number> = {};
  for (const r of stableOut) splits[r.split] = (splits[r.split] ?? 0) + 1;

  const { bySplit, lowSupportNext } = countLabels(stableOut);
  const unclear = stableOut.filter((r) => r.expected_output.next_step_clear === false).length;

  const eligible = stableOut.filter((r) => {
    if (r.meta.quarantine === true) return false;
    if (r.accepted === false) return false;
    return true;
  });
  assertNoQuarantine(eligible, "v4.1 audit");

  const auditParts: string[] = [
    `# Stable audit v4.1`,
    ``,
    `Date: 2026-11-25`,
    ``,
    `## Dataset size (train + eval — not train-only)`,
    ``,
    `| Split | Count |`,
    `|---|---|`,
    ...Object.entries(splits)
      .sort((a, b) => a[0].localeCompare(b[0]))
      .map(([k, v]) => `| ${k} | ${v} |`),
    `| **Total stable** | **${stableOut.length}** |`,
    ``,
    `| Check | v4 | v4.1 | Target |`,
    `|---|---|---|---|`,
    `| Stable records | 1935 | **${stableOut.length}** | — |`,
    `| Scenario mismatches | 0 | **${mismatch}** | 0 |`,
    `| Held-out in train | 0 | **${heldInTrain}** | 0 |`,
    `| next_step_clear=false | 3.2% | **${((unclear / stableOut.length) * 100).toFixed(1)}%** (${unclear}) | ≤12% |`,
    `| D10R restored | — | **${restored.length}** | listed |`,
    `| D10R newly dropped | — | **${newlyDropped.length}** | listed |`,
    `| D10R low-confidence (kept v4) | — | **${lowConf.length}** | listed |`,
    ``,
    `## D10R results`,
    ``,
    `### Restored to stable`,
    restored.length
      ? restored
          .map((id) => {
            const row = stableById.get(id);
            return `- ${id} → ${row?.split ?? originalSplits.get(id)}`;
          })
          .join("\n")
      : "_none_",
    ``,
    `### Newly moved to quarantine`,
    newlyDropped.length ? newlyDropped.map((id) => `- ${id}`).join("\n") : "_none_",
    ``,
    `### Low-confidence (v4 decision kept)`,
    lowConf.length
      ? lowConf
          .map(
            (x) =>
              `- ${x.id} (${x.group}): drift=${x.drift} — ${x.rationale ?? ""}`,
          )
          .join("\n")
      : "_none_",
    ``,
    `### Re-judged but unchanged vs v4`,
    keptV4.filter((id) => !lowConf.some((l) => l.id === id)).length
      ? keptV4
          .filter((id) => !lowConf.some((l) => l.id === id))
          .map((id) => `- ${id}`)
          .join("\n")
      : "_none_",
    ``,
    `## Label support by split`,
    ``,
  ];

  for (const split of ["train", "val", "test_iid", "test_novel", "unassigned_held_out"]) {
    if (!bySplit[split]) continue;
    auditParts.push(`## Split: \`${split}\` (n=${splits[split] ?? 0})`, ``);
    for (const f of ["intent", "outcome", "next_step", "sentiment", "next_step_clear"]) {
      auditParts.push(formatCountTable(f, bySplit[split]![f]));
    }
  }

  auditParts.push(
    `## Low-support next_step in train (< 20 examples)`,
    ``,
    lowSupportNext.length
      ? lowSupportNext.map((k) => `- \`${k}\` (${bySplit.train?.next_step?.[k] ?? 0})`).join("\n")
      : "_none under threshold_",
    ``,
    `## Leakage`,
    `- Held-out sub_intent in train: **${heldInTrain}**`,
    `- Scenario vs label mismatches: **${mismatch}**`,
    ``,
  );

  fs.writeFileSync(
    rootJoin("reports", "stable_audit_v4_1.md"),
    auditParts.join("\n"),
    "utf8",
  );
  fs.writeFileSync(
    rootJoin("reports", "_v4_1_d10r.json"),
    JSON.stringify(
      {
        restored,
        newly_dropped: newlyDropped,
        low_confidence: lowConf,
        kept_v4: keptV4,
        results: Object.fromEntries(results),
      },
      null,
      2,
    ),
    "utf8",
  );

  console.log(
    `[v4.1] done stable=${stableOut.length} restored=${restored.length} dropped=${newlyDropped.length} low=${lowConf.length}`,
  );
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
