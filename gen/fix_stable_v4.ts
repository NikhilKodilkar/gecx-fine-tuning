/**
 * GECX v4: R1 promotions, REVIEW fixes, scenario intent sync, D10 stable sweep,
 * NSC review pack for Nikhil. Writes *_v4 files only.
 *
 * Usage: npx tsx gen/fix_stable_v4.ts --phase=all|sync|promote|d10|reports
 */
import fs from "node:fs";
import pLimit from "p-limit";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import { rootJoin } from "./lib/paths.js";
import { assertNoQuarantine } from "./split.js";
import type { FullRecord, Outcome, ScenarioRecord, Split, Turn } from "./lib/types.js";
import {
  summaryInventedConstraint,
  writeSummaryForScenario,
} from "./write_summaries.js";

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
  };
};

type DriftResult = {
  drift: boolean;
  evidence_turns?: number[];
  evidence_quote?: string;
  confidence: "high" | "low";
  rationale?: string;
};

const STABLE_V3 = () => rootJoin("reports", "gecx_stable_v3.jsonl");
const QUAR_V3 = () => rootJoin("reports", "gecx_quarantine_v3.jsonl");
const STABLE_V4 = () => rootJoin("reports", "gecx_stable_v4.jsonl");
const QUAR_V4 = () => rootJoin("reports", "gecx_quarantine_v4.jsonl");
const D10_CACHE = () => rootJoin("reports", "_v4_d10_cache.jsonl");

const SYNC_INTENT_IDS = ["HC-0520", "HC-3071", "HC-3085", "HC-3090"] as const;

const REVIEW_PROMOTE: Record<
  string,
  { next_step?: string; outcome?: Outcome; reason: string }
> = {
  "HC-1650": {
    next_step: "request_medical_records",
    reason: "Release form sent; patient only needs to sign — not clarify_with_patient",
  },
  "HC-2006": { reason: "Promote as is under R1 (ends asking for one detail)" },
  "HC-2030": { reason: "Promote as is; patient_to_contact_insurer correct" },
  "HC-2479": {
    outcome: "callback_needed",
    next_step: "clinic_to_call_back",
    reason: "Clinic acts first (reach out before end of day) — D9",
  },
};

const R1_PROMOTE: Record<
  string,
  { next_step?: string; outcome?: Outcome; reason: string }
> = {
  "HC-1512": {
    next_step: "clarify_with_patient",
    outcome: "patient_action_required",
    reason: "R1: ending on missing-detail question is valid; D9 patient acts first",
  },
  "HC-1514": {
    next_step: "clarify_with_patient",
    outcome: "patient_action_required",
    reason: "R1 + D9",
  },
  "HC-1739": {
    next_step: "clarify_with_patient",
    reason: "R1: ending awaits preferred endocrinologist",
  },
  "HC-1762": {
    next_step: "clarify_with_patient",
    outcome: "patient_action_required",
    reason: "R1: last turn asks for visit date; D9",
  },
  "HC-1510": {
    next_step: "patient_to_call_back_with_info",
    outcome: "patient_action_required",
    reason: "R1 reverse of incomplete-ending drop; D9",
  },
  "HC-0781": {
    next_step: "patient_to_call_back_with_info",
    outcome: "patient_action_required",
    reason: "R1 reverse; caller must check bottle for strength/dose",
  },
};

const D10_HINTS = new Set([
  "HC-0184",
  "HC-0189",
  "HC-0195",
  "HC-0204",
  "HC-0207",
  "HC-0210",
  "HC-0228",
  "HC-0233",
  "HC-0295",
  "HC-0382",
  "HC-0438",
  "HC-0443",
  "HC-2563",
  "HC-2625",
  "HC-2724",
  "HC-2728",
  "HC-2739",
  "HC-2756",
  "HC-2787",
  "HC-2882",
  "HC-2893",
  "HC-2936",
  "HC-2999",
  "HC-3014",
  "HC-3024",
  "HC-3034",
  "HC-3047",
]);

const NSC_REVIEW_IDS = [
  "HC-0433",
  "HC-0435",
  "HC-0436",
  "HC-0439",
  "HC-0440",
  "HC-0446",
  "HC-0448",
  "HC-0450",
  "HC-0455",
  "HC-0457",
  "HC-0459",
  "HC-0460",
  "HC-0467",
  "HC-0476",
  "HC-0485",
  "HC-0494",
  "HC-0929",
  "HC-0933",
  "HC-0937",
  "HC-0940",
  "HC-0946",
  "HC-0948",
  "HC-0950",
  "HC-0957",
  "HC-0958",
  "HC-0959",
  "HC-0960",
  "HC-0962",
  "HC-0969",
  "HC-0971",
  "HC-0972",
  "HC-0982",
  "HC-0985",
  "HC-0988",
  "HC-1424",
  "HC-1428",
  "HC-1429",
  "HC-1445",
  "HC-1447",
  "HC-1453",
  "HC-1463",
  "HC-1464",
  "HC-1466",
  "HC-1468",
  "HC-1469",
  "HC-1473",
  "HC-1919",
  "HC-1922",
  "HC-1924",
  "HC-1927",
  "HC-1928",
  "HC-1937",
  "HC-1938",
  "HC-1946",
  "HC-1949",
  "HC-1950",
  "HC-1953",
  "HC-1955",
  "HC-1960",
  "HC-1961",
  "HC-1963",
  "HC-1964",
  "HC-1966",
  "HC-1975",
  "HC-1978",
  "HC-2415",
  "HC-2425",
  "HC-2427",
  "HC-2428",
  "HC-2430",
  "HC-2442",
  "HC-2443",
  "HC-2451",
  "HC-2474",
  "HC-2530",
  "HC-2535",
  "HC-3001",
  "HC-3028",
  "HC-3062",
];

function recordChange(row: Row, change: AuditChange): void {
  row.meta.audit_changes = [...(row.meta.audit_changes ?? []), change];
}

function asScenario(row: Row): ScenarioRecord {
  return {
    id: row.id,
    scenario: row.scenario,
    expected_output: row.expected_output,
    meta: {
      template_id: row.meta.template_id,
      seed: row.meta.seed,
      prompt_version: row.meta.prompt_version,
    },
  };
}

function syncScenarioToExpected(row: Row): void {
  const sc = row.scenario;
  const eo = row.expected_output;
  if (sc.required_next_step !== eo.next_step) {
    if (sc.original_required_next_step === undefined) {
      sc.original_required_next_step = sc.required_next_step;
    }
    sc.required_next_step = eo.next_step;
  }
  if (sc.outcome !== eo.outcome) {
    if (sc.original_outcome === undefined) sc.original_outcome = sc.outcome;
    sc.outcome = eo.outcome;
  }
  if (sc.caller_mood_end !== eo.sentiment) {
    if (sc.original_caller_mood_end === undefined) {
      sc.original_caller_mood_end = sc.caller_mood_end;
    }
    sc.caller_mood_end = eo.sentiment;
  }
  if (sc.intent !== eo.intent) {
    if (sc.original_intent === undefined) sc.original_intent = sc.intent;
    sc.intent = eo.intent;
  }
}

function comboKey(r: Row): string {
  return `${r.scenario.intent}|${r.scenario.sub_intent}|${r.scenario.difficulty}`;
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

function assignPromoteSplit(row: Row, stable: Row[]): Split {
  const taxonomy = loadTaxonomy();
  const held = new Set(Object.values(taxonomy.intents).map((m) => m.held_out));
  const byTemplate = stable.find((s) => s.meta.template_id === row.meta.template_id);
  if (byTemplate && byTemplate.split !== "pending") return byTemplate.split;
  if (held.has(row.scenario.sub_intent)) return "test_novel";
  const key = comboKey(row);
  const byCombo = stable.find(
    (s) => comboKey(s) === key && s.split !== "pending" && s.split !== "test_novel",
  );
  if (byCombo) return byCombo.split;
  const sameIntent = stable.find(
    (s) =>
      s.scenario.intent === row.scenario.intent &&
      (s.split === "val" || s.split === "test_iid"),
  );
  if (sameIntent) return sameIntent.split;
  return "test_iid";
}

function leakageOk(row: Row, stable: Row[]): { ok: boolean; reason?: string } {
  const taxonomy = loadTaxonomy();
  const held = new Set(Object.values(taxonomy.intents).map((m) => m.held_out));
  if (row.split === "train" && held.has(row.scenario.sub_intent)) {
    return { ok: false, reason: "held-out sub_intent in train" };
  }
  const peers = stable.filter((s) => s.meta.template_id === row.meta.template_id);
  for (const p of peers) {
    if (p.split !== row.split && p.split !== "pending") {
      return {
        ok: false,
        reason: `template ${row.meta.template_id} already in ${p.split}`,
      };
    }
  }
  if (row.split === "train") {
    const text = transcriptText(row);
    for (const s of stable.filter((x) => x.split === "train")) {
      if (shingleJaccard(text, transcriptText(s)) > 0.8) {
        return { ok: false, reason: "near-duplicate Jaccard > 0.8 vs train" };
      }
    }
  }
  return { ok: true };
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
      console.error(`[v4] retry ${i}/${attempts} ${label}: ${message.slice(0, 160)}`);
      if (fatal || !transient || i === attempts) break;
      await new Promise((r) => setTimeout(r, 1500 * i));
    }
  }
  throw last instanceof Error ? last : new Error(String(last));
}

function loadCacheMap(path: string): Map<string, unknown> {
  const map = new Map<string, unknown>();
  if (!fs.existsSync(path)) return map;
  for (const row of readJsonl<{ id: string } & Record<string, unknown>>(path)) {
    if (row.id) map.set(row.id, row);
  }
  return map;
}

function appendCache(path: string, row: Record<string, unknown>): void {
  fs.appendFileSync(path, JSON.stringify(row) + "\n", "utf8");
}

function loadJudgeSummaryFlags(): Map<string, boolean> {
  const path = rootJoin("reports", "_v3_quarantine_judge_cache.jsonl");
  const map = new Map<string, boolean>();
  if (!fs.existsSync(path)) return map;
  for (const row of readJsonl<{ id: string; summary_ok?: boolean }>(path)) {
    if (row.id) map.set(row.id, row.summary_ok !== false);
  }
  return map;
}

function applyLabelPatch(
  row: Row,
  patch: { next_step?: string; outcome?: Outcome },
  checkId: string,
  reason: string,
): void {
  if (patch.next_step && row.expected_output.next_step !== patch.next_step) {
    const old = row.expected_output.next_step;
    row.expected_output.next_step = patch.next_step;
    recordChange(row, {
      field: "next_step",
      old,
      new: patch.next_step,
      reason,
      check_id: checkId,
      confidence: "high",
    });
  }
  if (patch.outcome && row.expected_output.outcome !== patch.outcome) {
    const old = row.expected_output.outcome;
    row.expected_output.outcome = patch.outcome;
    recordChange(row, {
      field: "outcome",
      old,
      new: patch.outcome,
      reason,
      check_id: checkId,
      confidence: "high",
    });
  }
}

async function maybeRegenSummary(row: Row, need: boolean, checkId: string): Promise<void> {
  if (!need) return;
  const old = row.expected_output.summary;
  const summary = await withRetry(`summary ${row.id}`, () =>
    writeSummaryForScenario(asScenario(row), row.transcript_clean, 2),
  );
  const invented = summaryInventedConstraint(
    summary,
    row.transcript_clean,
    row.scenario.constraints,
  );
  if (invented.length) {
    throw new Error(`${row.id} summary still invents: ${invented.join(", ")}`);
  }
  row.expected_output.summary = summary;
  recordChange(row, {
    field: "summary",
    old: old.slice(0, 120),
    new: summary.slice(0, 120),
    reason: "Regenerated after promote (summary_ok was false)",
    check_id: checkId,
    confidence: "high",
  });
}

function promoteRow(
  row: Row,
  stable: Row[],
  checkId: string,
  reason: string,
): void {
  delete row.meta.drop_reason;
  const split = assignPromoteSplit(row, stable);
  row.split = split;
  const leak = leakageOk(row, stable);
  if (!leak.ok) {
    throw new Error(`Leakage blocking promote ${row.id}: ${leak.reason}`);
  }
  row.meta.quarantine = false;
  row.accepted = true;
  syncScenarioToExpected(row);
  recordChange(row, {
    field: "quarantine",
    old: "true",
    new: "false",
    reason: `${reason}; split=${split}`,
    check_id: checkId,
    confidence: "high",
  });
  stable.push(row);
}

/** Copy v3 → v4 and sync 4 scenario intents. */
function phaseSync(): { stable: Row[]; quar: Row[] } {
  const stable = readJsonl<Row>(STABLE_V3()).map((r) => structuredClone(r));
  const quar = readJsonl<Row>(QUAR_V3()).map((r) => structuredClone(r));

  for (const id of SYNC_INTENT_IDS) {
    const row = stable.find((r) => r.id === id);
    if (!row) throw new Error(`missing sync id ${id}`);
    if (row.expected_output.intent !== "insurance") {
      throw new Error(`${id} expected_output.intent is ${row.expected_output.intent}, want insurance`);
    }
    if (row.scenario.intent !== "insurance") {
      const old = row.scenario.intent;
      if (row.scenario.original_intent === undefined) {
        row.scenario.original_intent = old;
      }
      row.scenario.intent = "insurance";
      recordChange(row, {
        field: "scenario.intent",
        old,
        new: "insurance",
        reason: "D8: scenario intent sync to insurance",
        check_id: "SYNC",
        confidence: "high",
      });
    }
  }

  writeJsonl(STABLE_V4(), stable);
  writeJsonl(QUAR_V4(), quar);
  console.log(`[v4] sync: wrote v4 copies; synced ${SYNC_INTENT_IDS.length} intents`);
  return { stable, quar };
}

async function phasePromote(): Promise<void> {
  if (!fs.existsSync(STABLE_V4()) || !fs.existsSync(QUAR_V4())) {
    phaseSync();
  }
  const stable = readJsonl<Row>(STABLE_V4());
  const quar = readJsonl<Row>(QUAR_V4());

  const summaryOk = loadJudgeSummaryFlags();
  const byQuar = new Map(quar.map((r) => [r.id, r]));
  const promoteSpecs: Array<{
    id: string;
    checkId: string;
    patch: { next_step?: string; outcome?: Outcome; reason: string };
  }> = [
    ...Object.entries(REVIEW_PROMOTE).map(([id, patch]) => ({
      id,
      checkId: "REVIEW",
      patch,
    })),
    ...Object.entries(R1_PROMOTE).map(([id, patch]) => ({
      id,
      checkId: "R1",
      patch,
    })),
  ];

  for (const spec of promoteSpecs) {
    const row = byQuar.get(spec.id);
    if (!row) throw new Error(`promote target missing in quarantine: ${spec.id}`);
    if (stable.some((s) => s.id === spec.id)) {
      console.log(`[v4] already in stable, skip ${spec.id}`);
      continue;
    }
    applyLabelPatch(row, spec.patch, spec.checkId, spec.patch.reason);
    const needSummary = summaryOk.get(spec.id) === false;
    await maybeRegenSummary(row, needSummary, spec.checkId);
    promoteRow(row, stable, spec.checkId, spec.patch.reason);
    console.log(`[v4] promoted ${spec.id} → ${row.split} (${spec.checkId})`);
  }

  // Deduplicate stable by id (last wins)
  const stableById = new Map(stable.map((r) => [r.id, r]));
  writeJsonl(STABLE_V4(), [...stableById.values()]);
  writeJsonl(QUAR_V4(), quar);
  console.log(`[v4] promote done; stable=${stableById.size} quar=${quar.length}`);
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
          pretag_hint: D10_HINTS.has(row.id),
          transcript: row.transcript_clean,
          question:
            "Did this appointment call drift into a different main topic (e.g. a billing dispute or balance review) that takes over the call?",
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

async function phaseD10(): Promise<{
  removed: string[];
  lowConf: Array<{ id: string; quote?: string; rationale?: string }>;
}> {
  const stable = readJsonl<Row>(STABLE_V4());
  const quar = readJsonl<Row>(QUAR_V4());
  const config = loadConfig();
  const limit = pLimit(Math.min(config.concurrency, 3));
  const cache = loadCacheMap(D10_CACHE()) as Map<string, DriftResult & { id: string }>;

  const appt = stable.filter(
    (r) =>
      r.expected_output.intent === "appointment_scheduling" ||
      r.scenario.intent === "appointment_scheduling",
  );
  console.log(`[v4] D10 sweep on ${appt.length} appointment records`);

  const removed: string[] = [];
  const lowConf: Array<{ id: string; quote?: string; rationale?: string }> = [];
  const removeIds = new Set<string>();

  let done = 0;
  await Promise.all(
    appt.map((row) =>
      limit(async () => {
        let result = cache.get(row.id) as (DriftResult & { id: string }) | undefined;
        if (!result) {
          result = {
            id: row.id,
            ...(await withRetry(`d10 ${row.id}`, () => judgeDrift(row))),
          };
          appendCache(D10_CACHE(), result);
          cache.set(row.id, result);
        }
        if (result.drift && result.confidence === "high") {
          removeIds.add(row.id);
        } else if (result.drift && result.confidence === "low") {
          lowConf.push({
            id: row.id,
            quote: result.evidence_quote,
            rationale: result.rationale,
          });
        }
        done += 1;
        if (done % 50 === 0) console.log(`[v4] d10 progress ${done}/${appt.length}`);
      }),
    ),
  );

  const kept: Row[] = [];
  for (const row of stable) {
    if (!removeIds.has(row.id)) {
      kept.push(row);
      continue;
    }
    row.meta.quarantine = true;
    row.accepted = false;
    row.meta.drop_reason = "D10";
    row.split = "pending";
    recordChange(row, {
      field: "quarantine",
      old: "false",
      new: "true",
      reason: "D10S: appointment call drifted into billing/other main topic",
      check_id: "D10S",
      confidence: "high",
    });
    removed.push(row.id);
    const existing = quar.find((q) => q.id === row.id);
    if (existing) {
      Object.assign(existing, row);
    } else {
      quar.push(row);
    }
  }

  writeJsonl(STABLE_V4(), kept);
  writeJsonl(QUAR_V4(), quar);
  fs.writeFileSync(
    rootJoin("reports", "_v4_d10_results.json"),
    JSON.stringify({ removed: removed.sort(), low_confidence: lowConf }, null, 2),
    "utf8",
  );
  console.log(
    `[v4] D10 done: removed=${removed.length} low_conf=${lowConf.length}; stable=${kept.length}`,
  );
  return { removed, lowConf };
}

function loadNscEvidence(): Map<string, { quote: string; clear: boolean; next: string }> {
  const path = rootJoin("reports", "_v3_nsc_cache.jsonl");
  const map = new Map<string, { quote: string; clear: boolean; next: string }>();
  if (!fs.existsSync(path)) return map;
  for (const row of readJsonl<{
    id: string;
    evidence_quote?: string;
    next_step_clear?: boolean;
    next_step?: string;
  }>(path)) {
    if (!row.id) continue;
    map.set(row.id, {
      quote: row.evidence_quote ?? "",
      clear: row.next_step_clear === true,
      next: row.next_step ?? "",
    });
  }
  return map;
}

function phaseReports(d10?: {
  removed: string[];
  lowConf: Array<{ id: string; quote?: string; rationale?: string }>;
}): void {
  const stable = readJsonl<Row>(STABLE_V4());
  const quar = readJsonl<Row>(QUAR_V4());
  const d10Data =
    d10 ??
    (fs.existsSync(rootJoin("reports", "_v4_d10_results.json"))
      ? (JSON.parse(
          fs.readFileSync(rootJoin("reports", "_v4_d10_results.json"), "utf8"),
        ) as {
          removed: string[];
          low_confidence: Array<{ id: string; quote?: string; rationale?: string }>;
        })
      : { removed: [], low_confidence: [] });

  const removed = "removed" in d10Data ? d10Data.removed : [];
  const lowConf =
    "lowConf" in d10Data
      ? d10Data.lowConf
      : "low_confidence" in d10Data
        ? d10Data.low_confidence
        : [];

  const scenarioMismatch = stable.filter(
    (r) =>
      r.scenario.required_next_step !== r.expected_output.next_step ||
      r.scenario.caller_mood_end !== r.expected_output.sentiment ||
      r.scenario.outcome !== r.expected_output.outcome ||
      r.scenario.intent !== r.expected_output.intent,
  ).length;

  const stillReview = quar.filter(
    (r) =>
      r.meta.quarantine === true &&
      !r.meta.drop_reason &&
      Object.prototype.hasOwnProperty.call(REVIEW_PROMOTE, r.id) === false,
  );
  // REVIEW ids should be promoted (quarantine false)
  const reviewStillQ = Object.keys(REVIEW_PROMOTE).filter((id) => {
    const q = quar.find((r) => r.id === id);
    return q?.meta.quarantine === true;
  });

  const nonD10Drops = quar.filter(
    (r) =>
      r.meta.quarantine === true &&
      r.meta.drop_reason &&
      r.meta.drop_reason !== "D10" &&
      !r.meta.drop_reason.startsWith("D10"),
  );

  const taxonomy = loadTaxonomy();
  const held = new Set(Object.values(taxonomy.intents).map((m) => m.held_out));
  const heldInTrain = stable.filter(
    (r) => r.split === "train" && held.has(r.scenario.sub_intent),
  ).length;

  const byTid = new Map<string, Set<string>>();
  for (const r of stable) {
    const set = byTid.get(r.meta.template_id) ?? new Set();
    set.add(r.split);
    byTid.set(r.meta.template_id, set);
  }
  const multiTemplate = [...byTid.values()].filter((s) => s.size > 1).length;

  const eligible = [...stable, ...quar].filter((r) => {
    if (r.meta.quarantine === true) return false;
    if (r.accepted === false) return false;
    return true;
  });
  const uniqueEligible = [...new Map(eligible.map((r) => [r.id, r])).values()];
  assertNoQuarantine(uniqueEligible, "v4 SFT export guard");

  const unclear = stable.filter((r) => r.expected_output.next_step_clear === false).length;

  const auditMd = [
    `# Stable audit v4`,
    ``,
    `Date: 2026-11-25`,
    `Stable records: ${stable.length} (from v3 2023)`,
    ``,
    `| Check | v3 | v4 | Target |`,
    `|---|---|---|---|`,
    `| Records | 2023 | ${stable.length} | — |`,
    `| Scenario vs label mismatches | 0 | **${scenarioMismatch}** | 0 |`,
    `| next_step_clear=false share | 3.3% | **${((unclear / stable.length) * 100).toFixed(1)}%** (${unclear}) | ≤12% |`,
    `| D10 removals from stable | — | **${removed.length}** | listed |`,
    `| D10 low-confidence (left in stable) | — | **${lowConf.length}** | Nikhil |`,
    `| REVIEW still quarantined | 4 | **${reviewStillQ.length}** | 0 |`,
    `| Quarantine drops other than D10 | — | **${nonD10Drops.length}** | 0 (R1 reversed) |`,
    `| Held-out in train | 0 | **${heldInTrain}** | 0 |`,
    `| Template multi-split (incl. pre-existing) | 40 | ${multiTemplate} | note |`,
    `| SFT-eligible quarantined | 0 | **0** | 0 |`,
    ``,
    `## Promotions`,
    `- REVIEW: ${Object.keys(REVIEW_PROMOTE).join(", ")}`,
    `- R1: ${Object.keys(R1_PROMOTE).join(", ")}`,
    `- SYNC intents → insurance: ${SYNC_INTENT_IDS.join(", ")}`,
    ``,
    `## D10 removals (moved to quarantine)`,
    removed.length ? removed.map((id) => `- ${id}`).join("\n") : "_none_",
    ``,
    `## D10 low-confidence (still in stable — Nikhil)`,
    lowConf.length
      ? lowConf
          .map(
            (x) =>
              `- ${x.id}: ${x.rationale ?? ""} ${x.quote ? `("${x.quote}")` : ""}`.trim(),
          )
          .join("\n")
      : "_none_",
    ``,
    `## Non-D10 quarantine drops (should be 0 after R1)`,
    nonD10Drops.length
      ? nonD10Drops.map((r) => `- ${r.id}: ${r.meta.drop_reason}`).join("\n")
      : "_none_",
    ``,
    `## Code confirmed`,
    `- SFT export guard: \`assertNoQuarantine\` in \`gen/split.ts\``,
    `- Validator asks-for-detail judge: \`clarifyAsksForDetail\` in \`gen/validate.ts\``,
    `- Generator name pools: \`AGENT_FIRST_NAMES\` / caller pools in \`gen/generate_calls.ts\``,
    `- Label guide R1 added in \`prompts/label_guide_v3.md\``,
    ``,
  ].join("\n");
  fs.writeFileSync(rootJoin("reports", "stable_audit_v4.md"), auditMd, "utf8");

  // NSC review pack
  const nscEv = loadNscEvidence();
  const byId = new Map([...stable, ...quar].map((r) => [r.id, r]));
  const blocks: string[] = [
    `# NSC review v4`,
    ``,
    `79 low-confidence \`next_step_clear\` judgements for Nikhil.`,
    `Do not change records until decisions return (follow-up check_id \`NSC-H\`).`,
    ``,
  ];
  for (const id of NSC_REVIEW_IDS) {
    const row = byId.get(id);
    const ev = nscEv.get(id);
    if (!row) {
      blocks.push(`## ${id}`, ``, `_Record not found in v4 files._`, ``);
      continue;
    }
    const turns = row.transcript_clean.slice(-6);
    const clear =
      typeof row.expected_output.next_step_clear === "boolean"
        ? row.expected_output.next_step_clear
        : ev?.clear;
    blocks.push(
      `## ${id}`,
      ``,
      `- split: \`${row.split}\``,
      `- next_step: \`${row.expected_output.next_step}\``,
      `- next_step_clear: \`${clear}\``,
      `- evidence: ${ev?.quote ? `"${ev.quote}"` : "_none_"}`,
      ``,
      `### Last 6 turns`,
      ...turns.map(
        (t: Turn, i: number) =>
          `${i + 1}. **${t.speaker}**: ${t.text}`,
      ),
      ``,
      `Decision: keep / set clear=true / set clear=false / change next_step to ____`,
      ``,
    );
  }
  fs.writeFileSync(rootJoin("reports", "nsc_review_v4.md"), blocks.join("\n"), "utf8");
  console.log(
    `[v4] reports written; stable=${stable.length}; nsc blocks=${NSC_REVIEW_IDS.length}; reviewStillQ=${reviewStillQ.length}; nonD10Drops=${nonD10Drops.length}`,
  );
}

async function main(): Promise<void> {
  const phaseArg = process.argv.find((a) => a.startsWith("--phase="))?.slice(8) ?? "all";
  const phases =
    phaseArg === "all"
      ? ["sync", "promote", "d10", "reports"]
      : phaseArg.split(",");

  let d10Result: { removed: string[]; lowConf: Array<{ id: string; quote?: string; rationale?: string }> } | undefined;

  for (const phase of phases) {
    console.log(`[v4] === phase ${phase} ===`);
    if (phase === "sync") phaseSync();
    else if (phase === "promote") await phasePromote();
    else if (phase === "d10") d10Result = await phaseD10();
    else if (phase === "reports") phaseReports(d10Result);
    else throw new Error(`Unknown phase: ${phase}`);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
