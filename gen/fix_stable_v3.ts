/**
 * GECX v3: mark quarantine, small stable fixes, next_step_clear labelling,
 * scenario sync, quarantine judge/promote. Writes *_v3 files only (never edits v2).
 *
 * Usage:
 *   npx tsx gen/fix_stable_v3.ts --phase all
 *   npx tsx gen/fix_stable_v3.ts --phase mark|stable|nsc|sync|judge|reports
 */
import fs from "node:fs";
import pLimit from "p-limit";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import { rootJoin } from "./lib/paths.js";
import { assertNoQuarantine } from "./split.js";
import type { FullRecord, Outcome, Sentiment, Split, Turn } from "./lib/types.js";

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
  consensus?: string;
  meta: FullRecord["meta"] & {
    quarantine?: boolean;
    drop_reason?: string;
    audit_changes?: AuditChange[];
  };
};

type NscResult = {
  next_step_clear: boolean;
  next_step: string;
  changed_next_step: boolean;
  evidence_turn: number;
  evidence_quote: string;
  confidence: "high" | "low";
};

type FieldJudge = {
  label: string;
  ok: boolean;
  suggested: string;
  evidence_turn: number;
};

type QuarantineJudge = {
  intent: FieldJudge;
  outcome: FieldJudge;
  next_step: FieldJudge;
  next_step_clear: boolean;
  sentiment: FieldJudge;
  summary_ok: boolean;
  call_quality_ok: boolean;
  issues: string[];
  confidence: "high" | "low";
};

const STABLE_V2 = () => rootJoin("reports", "gecx_stable_v2.jsonl");
const QUAR_V2 = () => rootJoin("reports", "gecx_quarantine_v2.jsonl");
const STABLE_V3 = () => rootJoin("reports", "gecx_stable_v3.jsonl");
const QUAR_V3 = () => rootJoin("reports", "gecx_quarantine_v3.jsonl");
const NSC_CACHE = () => rootJoin("reports", "_v3_nsc_cache.jsonl");
const JUDGE_CACHE = () => rootJoin("reports", "_v3_quarantine_judge_cache.jsonl");

const OUTCOME_ACCEPT_PAR = new Set([
  "HC-1951",
  "HC-2568",
  "HC-2572",
  "HC-2635",
  "HC-2636",
  "HC-2707",
]);
const OUTCOME_ACCEPT_CB = new Set(["HC-0482", "HC-0487", "HC-0490"]);
const NEXT_TO_PATIENT_CB = new Set(["HC-0046", "HC-0488", "HC-3062"]);
const SENTIMENT_NEUTRAL = new Map<string, Sentiment>([
  ["HC-0654", "neutral"],
  ["HC-1947", "neutral"],
]);

const LOW_CONF_NSC_PRIORITY = new Set([
  "HC-0046",
  "HC-0433",
  "HC-0434",
  "HC-0449",
  "HC-0450",
  "HC-0455",
  "HC-0459",
  "HC-0654",
  "HC-0933",
  "HC-0943",
  "HC-1456",
  "HC-1457",
  "HC-1469",
  "HC-1919",
  "HC-1933",
  "HC-1934",
  "HC-1935",
  "HC-1947",
  "HC-1955",
  "HC-2533",
  "HC-2535",
  "HC-2568",
]);

const C1_ALLOWLIST = new Set(["HC-2780"]);

/** Phrase hints for unclear next-step ownership (no regex). */
const UNCLEAR_PHRASES = [
  "not sure who",
  "not sure which",
  "not sure whether",
  "not sure yet",
  "can't say who",
  "cant say who",
  "can't tell you who",
  "cant tell you who",
  "can't promise who",
  "cant promise who",
  "can't say which",
  "cant say which",
  "isn't fully clear who",
  "isnt fully clear who",
  "isn't entirely clear who",
  "isnt entirely clear who",
  "not fully clear who",
  "not entirely clear who",
  "either one could work",
  "either could work",
  "could go a couple",
  "could go either",
  "don't know who",
  "dont know who",
  "it may be a different person",
  "honestly, i'm not sure",
  "honestly i'm not sure",
];

function recordChange(row: Row, change: AuditChange): void {
  row.meta.audit_changes = [...(row.meta.audit_changes ?? []), change];
}

function lastTurns(turns: Turn[], n: number): Turn[] {
  return turns.slice(-n);
}

function agentBlob(turns: Turn[]): string {
  return turns
    .filter((t) => t.speaker === "agent")
    .map((t) => t.text.toLowerCase())
    .join(" ");
}

function pretagUnclear(turns: Turn[]): boolean {
  const blob = agentBlob(turns);
  return UNCLEAR_PHRASES.some((p) => blob.includes(p));
}

async function withRetry<T>(label: string, fn: () => Promise<T>, attempts = 4): Promise<T> {
  let last: unknown;
  for (let i = 1; i <= attempts; i += 1) {
    try {
      return await fn();
    } catch (err) {
      last = err;
      const message = err instanceof Error ? err.message : String(err);
      const transient =
        message.includes("fetch failed") ||
        message.includes("Timeout") ||
        message.includes("429") ||
        message.includes("503") ||
        message.includes("502") ||
        message.includes("412");
      console.error(`[v3] retry ${i}/${attempts} ${label}: ${message.slice(0, 160)}`);
      if (!transient || i === attempts) break;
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

/** 3-gram Jaccard — same spirit as minhash dedupe (threshold 0.8), not bag-of-words cosine. */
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
  for (const x of sa) {
    if (sb.has(x)) inter += 1;
  }
  const union = sa.size + sb.size - inter;
  return union === 0 ? 0 : inter / union;
}

function transcriptText(r: Row): string {
  return r.transcript_clean.map((t) => t.text).join(" ");
}

/** Phase 5.1 — mark quarantine, write gecx_quarantine_v3.jsonl */
function phaseMark(): Row[] {
  const rows = readJsonl<Row>(QUAR_V2());
  for (const row of rows) {
    row.meta = row.meta ?? ({} as Row["meta"]);
    row.meta.quarantine = true;
    row.accepted = false;
  }
  writeJsonl(QUAR_V3(), rows);
  const marked = rows.filter((r) => r.meta.quarantine === true && r.accepted === false);
  if (marked.length !== 289) {
    throw new Error(`Expected 289 quarantined, got ${marked.length}`);
  }
  assertNoQuarantine(
    rows.filter((r) => r.meta.quarantine !== true),
    "phaseMark empty-check",
  );
  console.log(`[v3] marked quarantine: ${marked.length} → ${QUAR_V3()}`);
  return rows;
}

/** Phase 3.1–3.3 — deterministic stable fixes from v2 */
function phaseStableFixes(): Row[] {
  const rows = readJsonl<Row>(STABLE_V2());
  for (const row of rows) {
    if (OUTCOME_ACCEPT_PAR.has(row.id)) {
      const old = row.expected_output.outcome;
      if (old !== "patient_action_required") {
        row.expected_output.outcome = "patient_action_required";
        recordChange(row, {
          field: "outcome",
          old,
          new: "patient_action_required",
          reason: "D9: patient must supply info first",
          check_id: "3.1",
          confidence: "high",
        });
      }
    }
    if (OUTCOME_ACCEPT_CB.has(row.id)) {
      const old = row.expected_output.outcome;
      if (old !== "callback_needed") {
        row.expected_output.outcome = "callback_needed";
        recordChange(row, {
          field: "outcome",
          old,
          new: "callback_needed",
          reason: "D9: main request waits on clinic cancellation list",
          check_id: "3.1",
          confidence: "high",
        });
      }
    }
    if (NEXT_TO_PATIENT_CB.has(row.id)) {
      const old = row.expected_output.next_step;
      if (old !== "patient_to_call_back_with_info") {
        row.expected_output.next_step = "patient_to_call_back_with_info";
        recordChange(row, {
          field: "next_step",
          old,
          new: "patient_to_call_back_with_info",
          reason: "Patient told to follow up / keep calling back",
          check_id: "3.1",
          confidence: "high",
        });
      }
    }
    const sent = SENTIMENT_NEUTRAL.get(row.id);
    if (sent) {
      const old = row.expected_output.sentiment;
      if (old !== sent) {
        row.expected_output.sentiment = sent;
        recordChange(row, {
          field: "sentiment",
          old,
          new: sent,
          reason: "Overturn v2 sentiment to plain politeness (neutral)",
          check_id: "3.2",
          confidence: "high",
        });
      }
    }
    // 3.3 HC-2780 stays clarify_with_patient (allowlisted in audit)
    if (row.id === "HC-2780" && row.expected_output.next_step !== "clarify_with_patient") {
      console.warn(`[v3] HC-2780 unexpected next_step=${row.expected_output.next_step}`);
    }
  }
  writeJsonl(STABLE_V3(), rows);
  console.log(`[v3] stable fixes applied → ${STABLE_V3()} (${rows.length})`);
  return rows;
}

async function labelNsc(row: Row): Promise<NscResult> {
  const taxonomy = loadTaxonomy();
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: 0,
    json: true,
    max_tokens: 512,
    messages: [
      { role: "system", content: readPrompt("relabel_next_step_clear.md") },
      {
        role: "user",
        content: JSON.stringify({
          id: row.id,
          current_next_step: row.expected_output.next_step,
          label_guide: readPrompt("label_guide_v3.md"),
          next_step_clear_definition: taxonomy.next_step_clear_definition,
          next_step_definitions: taxonomy.next_step_definitions,
          next_steps: taxonomy.next_steps,
          pretag_unclear_hint: pretagUnclear(row.transcript_clean),
          priority_recheck: LOW_CONF_NSC_PRIORITY.has(row.id),
          last_turns: lastTurns(row.transcript_clean, 6),
        }),
      },
    ],
  });
  const parsed = extractAndUnwrapJson(content) as NscResult;
  if (typeof parsed.next_step_clear !== "boolean") {
    throw new Error(`bad next_step_clear for ${row.id}`);
  }
  if (!parsed.next_step || !taxonomy.next_steps.includes(parsed.next_step)) {
    throw new Error(`bad next_step ${parsed.next_step} for ${row.id}`);
  }
  if (parsed.confidence !== "high" && parsed.confidence !== "low") {
    parsed.confidence = "low";
  }
  parsed.changed_next_step = parsed.next_step !== row.expected_output.next_step;
  return parsed;
}

/** Phase 4.2–4.3 next_step_clear labelling on stable + quarantine */
async function phaseNsc(): Promise<void> {
  const config = loadConfig();
  const limit = pLimit(Math.min(config.concurrency, 3));
  let stable = readJsonl<Row>(STABLE_V3());
  let quar = readJsonl<Row>(QUAR_V3());
  if (!stable.length) stable = phaseStableFixes();
  if (!quar.length) quar = phaseMark();

  const cache = loadCacheMap(NSC_CACHE()) as Map<string, NscResult & { id: string }>;
  const all = [...stable, ...quar];
  let done = 0;
  const lowConf: string[] = [];

  await Promise.all(
    all.map((row) =>
      limit(async () => {
        let result = cache.get(row.id) as (NscResult & { id: string }) | undefined;
        if (!result) {
          result = {
            id: row.id,
            ...(await withRetry(`nsc ${row.id}`, () => labelNsc(row))),
          };
          appendCache(NSC_CACHE(), result);
          cache.set(row.id, result);
        }
        row.expected_output.next_step_clear = result.next_step_clear;
        if (result.confidence === "low") lowConf.push(row.id);
        if (result.changed_next_step && result.next_step !== row.expected_output.next_step) {
          const old = row.expected_output.next_step;
          row.expected_output.next_step = result.next_step;
          recordChange(row, {
            field: "next_step",
            old,
            new: result.next_step,
            reason: `NSC labelling: ${result.evidence_quote ?? ""}`.slice(0, 200),
            check_id: "NSC",
            confidence: result.confidence,
          });
        }
        done += 1;
        if (done % 50 === 0) {
          console.log(`[v3] nsc progress ${done}/${all.length}`);
        }
      }),
    ),
  );

  writeJsonl(STABLE_V3(), stable);
  writeJsonl(QUAR_V3(), quar);

  const stableUnclear = stable.filter((r) => r.expected_output.next_step_clear === false).length;
  const share = stableUnclear / stable.length;
  console.log(
    `[v3] nsc done: stable unclear ${stableUnclear}/${stable.length} (${(share * 100).toFixed(1)}%); low_conf=${lowConf.length}`,
  );
  if (share > 0.12) {
    console.warn(`[v3] WARNING: next_step_clear=false share ${(share * 100).toFixed(1)}% > 12%`);
  }
  fs.writeFileSync(
    rootJoin("reports", "_v3_nsc_low_confidence.json"),
    JSON.stringify({ low_confidence_ids: lowConf.sort(), stable_unclear_share: share }, null, 2),
    "utf8",
  );
}

/** Phase 3.4 — sync scenario fields to expected_output */
function phaseSync(): void {
  const syncOne = (row: Row): void => {
    const sc = row.scenario;
    const eo = row.expected_output;
    if (sc.required_next_step !== eo.next_step) {
      if (sc.original_required_next_step === undefined) {
        sc.original_required_next_step = sc.required_next_step;
      }
      sc.required_next_step = eo.next_step;
    }
    if (sc.outcome !== eo.outcome) {
      if (sc.original_outcome === undefined) {
        sc.original_outcome = sc.outcome;
      }
      sc.outcome = eo.outcome;
    }
    if (sc.caller_mood_end !== eo.sentiment) {
      if (sc.original_caller_mood_end === undefined) {
        sc.original_caller_mood_end = sc.caller_mood_end;
      }
      sc.caller_mood_end = eo.sentiment;
    }
  };

  const stable = readJsonl<Row>(STABLE_V3());
  const quar = readJsonl<Row>(QUAR_V3());
  for (const row of stable) syncOne(row);
  for (const row of quar) syncOne(row);

  const badStable = stable.filter(
    (r) =>
      r.scenario.required_next_step !== r.expected_output.next_step ||
      r.scenario.caller_mood_end !== r.expected_output.sentiment,
  );
  if (badStable.length) {
    throw new Error(`scenario sync left ${badStable.length} mismatches`);
  }
  writeJsonl(STABLE_V3(), stable);
  writeJsonl(QUAR_V3(), quar);
  console.log(`[v3] scenario sync ok (stable ${stable.length}, quar ${quar.length})`);
}

async function judgeQuarantine(row: Row): Promise<QuarantineJudge> {
  const taxonomy = loadTaxonomy();
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: 0,
    json: true,
    max_tokens: 1024,
    messages: [
      { role: "system", content: readPrompt("quarantine_judge.md") },
      {
        role: "user",
        content: JSON.stringify({
          id: row.id,
          label_guide: readPrompt("label_guide_v3.md"),
          decision_rules: taxonomy.label_decision_rules,
          enums: {
            intents: Object.keys(taxonomy.intents),
            outcomes: taxonomy.outcomes,
            next_steps: taxonomy.next_steps,
            sentiments: taxonomy.sentiments,
          },
          current: {
            intent: row.expected_output.intent,
            outcome: row.expected_output.outcome,
            next_step: row.expected_output.next_step,
            next_step_clear: row.expected_output.next_step_clear,
            sentiment: row.expected_output.sentiment,
            summary: row.expected_output.summary,
            scenario_intent: row.scenario.intent,
            sub_intent: row.scenario.sub_intent,
          },
          transcript: row.transcript_clean,
        }),
      },
    ],
  });
  const parsed = extractAndUnwrapJson(content) as QuarantineJudge;
  if (parsed.confidence !== "high" && parsed.confidence !== "low") {
    parsed.confidence = "low";
  }
  return parsed;
}

function applyFieldFix(
  row: Row,
  field: "intent" | "outcome" | "next_step" | "sentiment",
  suggested: string,
  confidence: string,
): void {
  const eo = row.expected_output as Record<string, unknown>;
  const old = String(eo[field] ?? "");
  if (old === suggested) return;
  if (field === "outcome") {
    row.expected_output.outcome = suggested as Outcome;
  } else if (field === "sentiment") {
    row.expected_output.sentiment = suggested as Sentiment;
  } else if (field === "next_step") {
    row.expected_output.next_step = suggested;
  } else {
    row.expected_output.intent = suggested;
  }
  recordChange(row, {
    field,
    old,
    new: suggested,
    reason: "quarantine judge fix",
    check_id: "QJ",
    confidence,
  });
}

function assignPromoteSplit(row: Row, stable: Row[]): Split {
  const taxonomy = loadTaxonomy();
  const held = new Set(Object.values(taxonomy.intents).map((m) => m.held_out));
  // Prefer existing template split first (avoids template leakage across splits).
  const byTemplate = stable.find((s) => s.meta.template_id === row.meta.template_id);
  if (byTemplate && byTemplate.split !== "pending") {
    return byTemplate.split;
  }
  if (held.has(row.scenario.sub_intent)) {
    return "test_novel";
  }
  const key = comboKey(row);
  const byCombo = stable.find(
    (s) => comboKey(s) === key && s.split !== "pending" && s.split !== "test_novel",
  );
  if (byCombo) return byCombo.split;
  // Never put held-out-style novel combos into train via default.
  const sameIntent = stable.find(
    (s) =>
      s.scenario.intent === row.scenario.intent &&
      (s.split === "val" || s.split === "test_iid"),
  );
  if (sameIntent) return sameIntent.split;
  return "test_iid";
}

/** Phase 5.2–5.5 quarantine judge, bucket, promote */
async function phaseJudge(): Promise<void> {
  const config = loadConfig();
  const limit = pLimit(Math.min(config.concurrency, 3));
  const quar = readJsonl<Row>(QUAR_V3());
  const quarIds = new Set(quar.map((r) => r.id));
  // Stable base = v3 stable without any quarantine-origin IDs (safe to re-run).
  const stable = readJsonl<Row>(STABLE_V3()).filter((r) => !quarIds.has(r.id));
  for (const row of quar) {
    delete row.meta.drop_reason;
    row.meta.quarantine = true;
    row.accepted = false;
    row.split = "pending";
    // Strip prior QJ audit changes so re-runs do not duplicate them.
    row.meta.audit_changes = (row.meta.audit_changes ?? []).filter((c) => c.check_id !== "QJ");
  }
  const cache = loadCacheMap(JUDGE_CACHE()) as Map<string, QuarantineJudge & { id: string }>;

  const promote: string[] = [];
  const review: string[] = [];
  const drop: string[] = [];
  const fixCounts: Record<string, number> = {};
  const promotedSplits: Record<string, number> = {};

  // Fetch/judge in parallel; apply promotions sequentially to avoid template-split races.
  const judgedById = new Map<string, QuarantineJudge>();
  let fetched = 0;
  await Promise.all(
    quar.map((row) =>
      limit(async () => {
        let judged = cache.get(row.id) as (QuarantineJudge & { id: string }) | undefined;
        if (!judged) {
          judged = {
            id: row.id,
            ...(await withRetry(`qj ${row.id}`, () => judgeQuarantine(row))),
          };
          appendCache(JUDGE_CACHE(), judged);
          cache.set(row.id, judged);
        }
        judgedById.set(row.id, judged);
        fetched += 1;
        if (fetched % 25 === 0) {
          console.log(`[v3] judge fetch ${fetched}/${quar.length}`);
        }
      }),
    ),
  );

  for (const row of quar) {
    const judged = judgedById.get(row.id)!;

    if (judged.call_quality_ok === false) {
      row.meta.quarantine = true;
      row.accepted = false;
      row.meta.drop_reason = (judged.issues ?? []).join("; ") || "call_quality_ok=false";
      drop.push(row.id);
      continue;
    }

    const fields: Array<"intent" | "outcome" | "next_step" | "sentiment"> = [
      "intent",
      "outcome",
      "next_step",
      "sentiment",
    ];
    let needsReview = judged.confidence === "low" || judged.summary_ok === false;
    for (const f of fields) {
      const j = judged[f];
      if (!j) {
        needsReview = true;
        continue;
      }
      if (j.ok === false) {
        if (judged.confidence === "high" && j.suggested) {
          applyFieldFix(row, f, j.suggested, judged.confidence);
          fixCounts[f] = (fixCounts[f] ?? 0) + 1;
        } else {
          needsReview = true;
        }
      }
    }
    if (typeof judged.next_step_clear === "boolean") {
      row.expected_output.next_step_clear = judged.next_step_clear;
    }

    if (row.scenario.required_next_step !== row.expected_output.next_step) {
      if (row.scenario.original_required_next_step === undefined) {
        row.scenario.original_required_next_step = row.scenario.required_next_step;
      }
      row.scenario.required_next_step = row.expected_output.next_step;
    }
    if (row.scenario.outcome !== row.expected_output.outcome) {
      if (row.scenario.original_outcome === undefined) {
        row.scenario.original_outcome = row.scenario.outcome;
      }
      row.scenario.outcome = row.expected_output.outcome;
    }
    if (row.scenario.caller_mood_end !== row.expected_output.sentiment) {
      if (row.scenario.original_caller_mood_end === undefined) {
        row.scenario.original_caller_mood_end = row.scenario.caller_mood_end;
      }
      row.scenario.caller_mood_end = row.expected_output.sentiment;
    }

    if (needsReview) {
      row.meta.quarantine = true;
      row.accepted = false;
      review.push(row.id);
      continue;
    }

    const split = assignPromoteSplit(row, stable);
    if (split === "train") {
      const trainTexts = stable
        .filter((s) => s.split === "train")
        .map((s) => transcriptText(s));
      const text = transcriptText(row);
      let leak = false;
      for (const t of trainTexts) {
        if (shingleJaccard(text, t) > 0.8) {
          leak = true;
          break;
        }
      }
      if (leak) {
        row.meta.quarantine = true;
        row.accepted = false;
        row.meta.drop_reason = "near-duplicate shingle Jaccard > 0.8 vs train";
        drop.push(row.id);
        continue;
      }
    }
    row.split = split;
    row.meta.quarantine = false;
    row.accepted = true;
    promote.push(row.id);
    promotedSplits[split] = (promotedSplits[split] ?? 0) + 1;
    stable.push(row);
  }
  console.log(`[v3] judge applied ${quar.length} rows`);

  // Quarantine file keeps all 289 (promoted ones marked quarantine=false for audit trail)
  writeJsonl(QUAR_V3(), quar);
  // Stable = original stable + promoted (dedupe by id)
  const byId = new Map<string, Row>();
  for (const r of stable) byId.set(r.id, r);
  writeJsonl(STABLE_V3(), [...byId.values()]);

  const report = {
    promote_count: promote.length,
    review_count: review.length,
    drop_count: drop.length,
    promote_ids: promote.sort(),
    review_ids: review.sort(),
    drop_ids: drop.sort(),
    fix_counts: fixCounts,
    promoted_splits: promotedSplits,
  };
  fs.writeFileSync(
    rootJoin("reports", "_v3_quarantine_buckets.json"),
    JSON.stringify(report, null, 2),
    "utf8",
  );
  console.log(
    `[v3] quarantine buckets: promote=${promote.length} review=${review.length} drop=${drop.length}`,
  );
}

function phaseReports(): void {
  const stable = readJsonl<Row>(STABLE_V3());
  const quar = readJsonl<Row>(QUAR_V3());
  const buckets = fs.existsSync(rootJoin("reports", "_v3_quarantine_buckets.json"))
    ? (JSON.parse(
        fs.readFileSync(rootJoin("reports", "_v3_quarantine_buckets.json"), "utf8"),
      ) as {
        promote_count: number;
        review_count: number;
        drop_count: number;
        promote_ids: string[];
        review_ids: string[];
        drop_ids: string[];
        fix_counts: Record<string, number>;
        promoted_splits: Record<string, number>;
      })
    : null;
  const nscLow = fs.existsSync(rootJoin("reports", "_v3_nsc_low_confidence.json"))
    ? (JSON.parse(
        fs.readFileSync(rootJoin("reports", "_v3_nsc_low_confidence.json"), "utf8"),
      ) as { low_confidence_ids: string[]; stable_unclear_share: number })
    : { low_confidence_ids: [], stable_unclear_share: 0 };

  const unclear = stable.filter((r) => r.expected_output.next_step_clear === false).length;
  const missingNsc = stable.filter((r) => typeof r.expected_output.next_step_clear !== "boolean").length;
  const scenarioMismatch = stable.filter(
    (r) =>
      r.scenario.required_next_step !== r.expected_output.next_step ||
      r.scenario.caller_mood_end !== r.expected_output.sentiment,
  ).length;
  const clarify = stable.filter((r) => r.expected_output.next_step === "clarify_with_patient");
  const c1Warn = clarify.filter((r) => {
    if (C1_ALLOWLIST.has(r.id)) return false;
    const agent = r.transcript_clean.filter((t) => t.speaker === "agent").map((t) => t.text);
    const lastTwo = agent.slice(-2);
    return !lastTwo.some((t) => t.includes("?"));
  });

  const auditMd = [
    `# Stable audit v3`,
    ``,
    `Date: 2026-11-25`,
    `Stable records: ${stable.length}`,
    ``,
    `| Check | v2 | v3 | Target |`,
    `|---|---|---|---|`,
    `| Records | 1771 | ${stable.length} | — |`,
    `| Scenario vs label mismatches | 774 next / 163 sent | **${scenarioMismatch}** | 0 |`,
    `| next_step_clear present | 0% | **${(((stable.length - missingNsc) / stable.length) * 100).toFixed(1)}%** | 100% |`,
    `| next_step_clear=false share | — | **${((unclear / stable.length) * 100).toFixed(1)}%** (${unclear}) | ≤12% |`,
    `| clarify_with_patient | 50 | ${clarify.length} | 8–12% next gen |`,
    `| C1 ? warning (excl. allowlist) | 1 (HC-2780) | **${c1Warn.length}** | allowlist only |`,
    `| NSC low-confidence | — | ${nscLow.low_confidence_ids.length} | Nikhil review |`,
    ``,
    `## C1 allowlist`,
    `- HC-2780 (statement-form clarify request)`,
    ``,
    `## NSC low-confidence IDs`,
    nscLow.low_confidence_ids.length
      ? nscLow.low_confidence_ids.map((id) => `- ${id}`).join("\n")
      : "_none_",
    ``,
  ].join("\n");
  fs.writeFileSync(rootJoin("reports", "stable_audit_v3.md"), auditMd, "utf8");

  const checkMd = [
    `# Quarantine check v3`,
    ``,
    `Total quarantined input: ${quar.length}`,
    `Still meta.quarantine=true: ${quar.filter((r) => r.meta.quarantine === true).length}`,
    ``,
    buckets
      ? [
          `| Bucket | Count |`,
          `|---|---|`,
          `| PROMOTE | ${buckets.promote_count} |`,
          `| REVIEW | ${buckets.review_count} |`,
          `| DROP | ${buckets.drop_count} |`,
          ``,
          `## Fix counts by field`,
          ...Object.entries(buckets.fix_counts).map(([k, v]) => `- ${k}: ${v}`),
          ``,
          `## Promoted split counts`,
          ...Object.entries(buckets.promoted_splits).map(([k, v]) => `- ${k}: ${v}`),
          ``,
          `## PROMOTE IDs`,
          buckets.promote_ids.map((id) => `- ${id}`).join("\n") || "_none_",
          ``,
          `## DROP IDs`,
          buckets.drop_ids.map((id) => `- ${id}`).join("\n") || "_none_",
        ].join("\n")
      : "_run --phase judge first_",
    ``,
  ].join("\n");
  fs.writeFileSync(rootJoin("reports", "quarantine_check_v3.md"), checkMd, "utf8");

  const reviewMd = [
    `# Quarantine review v3`,
    ``,
    `Items for Nikhil (stay quarantined until approved).`,
    ``,
    buckets
      ? [
          `## REVIEW (${buckets.review_count})`,
          buckets.review_ids.map((id) => `- ${id}`).join("\n") || "_none_",
          ``,
          `## DROP (${buckets.drop_count})`,
          buckets.drop_ids.map((id) => {
            const row = quar.find((r) => r.id === id);
            return `- ${id}: ${row?.meta.drop_reason ?? ""}`;
          }).join("\n") || "_none_",
        ].join("\n")
      : "_run --phase judge first_",
    ``,
    `## NSC low-confidence (stable + quarantine labelling)`,
    nscLow.low_confidence_ids.map((id) => `- ${id}`).join("\n") || "_none_",
    ``,
  ].join("\n");
  fs.writeFileSync(rootJoin("reports", "quarantine_review_v3.md"), reviewMd, "utf8");

  // Export guard smoke: SFT-eligible must have 0 quarantine
  const eligible = [...stable, ...quar].filter((r) => {
    if (r.meta.quarantine === true) return false;
    if (r.accepted === false) return false;
    return true;
  });
  const uniqueEligible = [...new Map(eligible.map((r) => [r.id, r])).values()];
  assertNoQuarantine(uniqueEligible, "v3 reports export guard");
  console.log(
    `[v3] reports written; SFT-eligible=${uniqueEligible.length} unique (0 quarantined)`,
  );
}

async function main(): Promise<void> {
  const phaseArg = process.argv.find((a) => a.startsWith("--phase="))?.slice(8) ?? "all";
  const phases =
    phaseArg === "all"
      ? ["mark", "stable", "nsc", "sync", "judge", "reports"]
      : phaseArg.split(",");

  for (const phase of phases) {
    console.log(`[v3] === phase ${phase} ===`);
    if (phase === "mark") phaseMark();
    else if (phase === "stable") phaseStableFixes();
    else if (phase === "nsc") await phaseNsc();
    else if (phase === "sync") phaseSync();
    else if (phase === "judge") await phaseJudge();
    else if (phase === "reports") phaseReports();
    else throw new Error(`Unknown phase: ${phase}`);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
