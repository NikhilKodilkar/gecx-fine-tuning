/**
 * Export GECX stable to chat JSONL for training (MLX / Unsloth / Axolotl).
 * Usage: npx tsx gen/export_sft.ts [--src reports/gecx_stable_v4_2.jsonl]
 */
import fs from "node:fs";
import { dispositionCode } from "./lib/disposition.js";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { loadTaxonomy } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import { assertNoQuarantine } from "./split.js";
import type { FullRecord, Outcome, Turn } from "./lib/types.js";

type Row = FullRecord & { accepted?: boolean };

const ASSISTANT_KEYS = [
  "intent",
  "secondary_intents",
  "outcome",
  "next_step",
  "next_step_clear",
  "sentiment",
  "disposition_code",
  "summary",
] as const;

function allDispositionCodes(taxonomy: ReturnType<typeof loadTaxonomy>): string[] {
  const codes: string[] = [];
  for (const intent of Object.keys(taxonomy.intents)) {
    for (const outcome of taxonomy.outcomes) {
      codes.push(dispositionCode(taxonomy, intent, outcome));
    }
  }
  return codes;
}

function buildSystemPrompt(): string {
  const taxonomy = loadTaxonomy();
  const intents = Object.keys(taxonomy.intents).join(", ");
  const outcomes = taxonomy.outcomes.join(", ");
  const nextSteps = taxonomy.next_steps.join(", ");
  const sentiments = taxonomy.sentiments.join(", ");
  return [
    "You extract post-call labels from a clinic phone transcript.",
    "Return one compact JSON object with keys in this exact order:",
    "intent, secondary_intents, outcome, next_step, next_step_clear, sentiment, disposition_code, summary.",
    "disposition_code = intent prefix (APPT, RX, BILL, REF, INS) + \"_\" + outcome in upper case, e.g. APPT_CALLBACK_NEEDED.",
    `intent enum: ${intents}`,
    `outcome enum: ${outcomes}`,
    `next_step enum: ${nextSteps}`,
    `sentiment enum: ${sentiments}`,
    "next_step_clear: boolean. false ONLY when the agent explicitly leaves next-step ownership uncertain AND makes no concrete commitment; otherwise true. Always still fill next_step with the best guess.",
    "secondary_intents: array of secondary intent strings (may be empty).",
    "summary: short factual summary of what was said and how the call ended. Do not invent amounts, payers, meds, or providers not said on the call.",
    "Rules:",
    "- D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).",
    "- D9: When both sides have a next move, outcome follows who must act first (patient supplies info first → patient_action_required; clinic acts first → callback_needed).",
    "- R1: An agent asking for one specific missing detail (question or 'I need X') is a valid ending → clarify_with_patient.",
    "- Sentiment from the caller's last turns only.",
  ].join("\n");
}

function buildLabelSchema(): Record<string, unknown> {
  const taxonomy = loadTaxonomy();
  return {
    type: "object",
    required: [...ASSISTANT_KEYS],
    additionalProperties: false,
    properties: {
      intent: { type: "string", enum: Object.keys(taxonomy.intents) },
      secondary_intents: {
        type: "array",
        items: { type: "string", enum: Object.keys(taxonomy.intents) },
      },
      outcome: { type: "string", enum: taxonomy.outcomes },
      next_step: { type: "string", enum: taxonomy.next_steps },
      next_step_clear: { type: "boolean" },
      sentiment: { type: "string", enum: taxonomy.sentiments },
      disposition_code: { type: "string", enum: allDispositionCodes(taxonomy) },
      summary: { type: "string", minLength: 1 },
    },
  };
}

function formatTranscript(turns: Turn[]): string {
  const lines = turns.map((t) => {
    const who = t.speaker === "agent" ? "Agent" : "Caller";
    return `${who}: ${t.text}`;
  });
  return `Transcript:\n${lines.join("\n")}`;
}

function assistantPayload(row: Row): Record<string, unknown> {
  const eo = row.expected_output;
  return {
    intent: eo.intent,
    secondary_intents: eo.secondary_intents ?? [],
    outcome: eo.outcome,
    next_step: eo.next_step,
    next_step_clear: eo.next_step_clear === true,
    sentiment: eo.sentiment,
    disposition_code: eo.disposition_code,
    summary: eo.summary,
  };
}

function validateAgainstSchema(
  obj: Record<string, unknown>,
  schema: ReturnType<typeof buildLabelSchema>,
): string | null {
  const props = schema.properties as Record<string, { enum?: string[]; type?: string | string[] }>;
  for (const key of ASSISTANT_KEYS) {
    if (!Object.prototype.hasOwnProperty.call(obj, key)) return `missing key ${key}`;
  }
  for (const key of Object.keys(obj)) {
    if (!ASSISTANT_KEYS.includes(key as (typeof ASSISTANT_KEYS)[number])) {
      return `extra key ${key}`;
    }
  }
  if (typeof obj.next_step_clear !== "boolean") return "next_step_clear not boolean";
  if (!Array.isArray(obj.secondary_intents)) return "secondary_intents not array";
  for (const f of ["intent", "outcome", "next_step", "sentiment"] as const) {
    const allowed = props[f]?.enum ?? [];
    if (!allowed.includes(String(obj[f]))) return `${f} not in enum: ${obj[f]}`;
  }
  if (typeof obj.summary !== "string" || !obj.summary.trim()) return "empty summary";
  const dispEnum = props.disposition_code?.enum ?? [];
  if (!dispEnum.includes(String(obj.disposition_code))) {
    return `disposition_code not in enum: ${obj.disposition_code}`;
  }
  const taxonomy = loadTaxonomy();
  const want = dispositionCode(
    taxonomy,
    String(obj.intent),
    obj.outcome as Outcome,
  );
  if (obj.disposition_code !== want) {
    return `disposition_code mismatch: got ${obj.disposition_code} want ${want}`;
  }
  return null;
}

/** Rough whitespace/punctuation token count (no model tokenizer required). */
function roughTokenCount(text: string): number {
  const parts: string[] = [];
  let buf = "";
  for (const ch of text) {
    const ok =
      (ch >= "a" && ch <= "z") ||
      (ch >= "A" && ch <= "Z") ||
      (ch >= "0" && ch <= "9") ||
      ch === "'" ||
      ch === "-";
    if (ok) buf += ch;
    else if (buf) {
      parts.push(buf);
      buf = "";
    }
  }
  if (buf) parts.push(buf);
  return Math.max(parts.length, Math.ceil(text.length / 4));
}

function percentile(sorted: number[], p: number): number {
  if (!sorted.length) return 0;
  const idx = Math.min(sorted.length - 1, Math.floor((p / 100) * sorted.length));
  return sorted[idx]!;
}

function main(): void {
  const srcArg = process.argv.find((a) => a.startsWith("--src="))?.slice(6);
  const resolved = srcArg ?? rootJoin("reports", "gecx_stable_v4_2.jsonl");
  const rows = readJsonl<Row>(resolved);
  if (!rows.length) throw new Error(`empty ${resolved}`);

  const systemPrompt = buildSystemPrompt();
  const schema = buildLabelSchema();
  const sftDir = rootJoin("data", "sft");
  fs.mkdirSync(sftDir, { recursive: true });
  fs.writeFileSync(rootJoin("data", "sft", "system_prompt.txt"), systemPrompt, "utf8");
  fs.writeFileSync(
    rootJoin("data", "sft", "label_schema.json"),
    JSON.stringify(schema, null, 2),
    "utf8",
  );

  const forSft = rows.filter((r) => {
    if (r.meta?.quarantine === true) return false;
    if (r.accepted === false) return false;
    if (r.split === "unassigned_held_out" || r.split === "pending") return false;
    return true;
  });
  assertNoQuarantine(forSft, "export_sft");

  const bySplit: Record<string, Row[]> = {
    train: [],
    val: [],
    test_iid: [],
    test_novel: [],
  };
  for (const r of forSft) {
    if (!bySplit[r.split]) continue;
    bySplit[r.split]!.push(r);
  }

  const idToSplit = new Map<string, string>();
  const tokenLens: number[] = [];
  const over4096: string[] = [];

  for (const [split, list] of Object.entries(bySplit)) {
    const examples = list.map((row) => {
      if (idToSplit.has(row.id)) {
        throw new Error(`ID ${row.id} already in ${idToSplit.get(row.id)}, also ${split}`);
      }
      idToSplit.set(row.id, split);

      const payload = assistantPayload(row);
      const err = validateAgainstSchema(payload, schema);
      if (err) throw new Error(`${row.id} schema: ${err}`);

      // Fixed key order via JSON.stringify on ordered object
      const assistant = JSON.stringify(payload);
      const user = formatTranscript(row.transcript);
      const messages = [
        { role: "system", content: systemPrompt },
        { role: "user", content: user },
        { role: "assistant", content: assistant },
      ];
      const blob = messages.map((m) => m.content).join("\n");
      const tokens = roughTokenCount(blob);
      tokenLens.push(tokens);
      if (tokens > 4096) over4096.push(`${row.id}:${tokens}`);

      return { id: row.id, messages };
    });
    writeJsonl(rootJoin("data", "sft", `${split}.jsonl`), examples);
  }

  // Re-read and verify quarantine + JSON
  for (const split of Object.keys(bySplit)) {
    const exported = readJsonl<{ id: string; messages: Array<{ role: string; content: string }> }>(
      rootJoin("data", "sft", `${split}.jsonl`),
    );
    if (exported.length !== bySplit[split]!.length) {
      throw new Error(`count mismatch ${split}: file ${exported.length} vs ${bySplit[split]!.length}`);
    }
    for (const ex of exported) {
      const src = rows.find((r) => r.id === ex.id);
      if (src?.meta?.quarantine === true) throw new Error(`quarantined in sft: ${ex.id}`);
      const asst = ex.messages.find((m) => m.role === "assistant");
      if (!asst) throw new Error(`no assistant ${ex.id}`);
      const parsed = JSON.parse(asst.content) as Record<string, unknown>;
      const err = validateAgainstSchema(parsed, schema);
      if (err) throw new Error(`parse/schema fail ${ex.id}: ${err}`);
    }
  }

  tokenLens.sort((a, b) => a - b);
  const report = {
    source: resolved.replace(/\\/g, "/"),
    counts: {
      train: bySplit.train!.length,
      val: bySplit.val!.length,
      test_iid: bySplit.test_iid!.length,
      test_novel: bySplit.test_novel!.length,
      total_exported: forSft.filter((r) =>
        ["train", "val", "test_iid", "test_novel"].includes(r.split),
      ).length,
      unassigned_held_out_excluded: rows.filter((r) => r.split === "unassigned_held_out").length,
    },
    tokens_rough: {
      max: tokenLens[tokenLens.length - 1] ?? 0,
      p95: percentile(tokenLens, 95),
      over_4096: over4096.length,
      over_4096_ids: over4096.slice(0, 20),
    },
    checks: {
      quarantined_in_sft: 0,
      duplicate_ids_across_splits: 0,
      schema_pass: "100%",
    },
  };

  fs.writeFileSync(
    rootJoin("data", "sft", "export_report.json"),
    JSON.stringify(report, null, 2),
    "utf8",
  );
  console.log(JSON.stringify(report, null, 2));
  if (over4096.length) {
    console.warn(`[export_sft] WARNING: ${over4096.length} examples over 4096 rough tokens`);
  }
}

main();
