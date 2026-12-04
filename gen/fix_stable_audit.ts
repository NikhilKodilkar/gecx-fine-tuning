import fs from "node:fs";
import pLimit from "p-limit";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, ScenarioRecord, Turn } from "./lib/types.js";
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
  consensus?: string;
  meta: FullRecord["meta"] & { audit_changes?: AuditChange[] };
};

type RelabelNext = {
  next_step: string;
  evidence_turn: number;
  confidence: "high" | "low";
  rationale?: string;
};

type RelabelSent = {
  sentiment: "positive" | "neutral" | "negative";
  confidence: "high" | "low";
  rationale?: string;
};

type ReviewItem = {
  id: string;
  split: string;
  check_id: string;
  field: string;
  old: string;
  new: string;
  confidence?: string;
  rationale?: string;
  note?: string;
};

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

function lastCallerTurns(turns: Turn[], n = 4): Turn[] {
  const caller = turns.filter((t) => t.speaker !== "agent");
  return caller.slice(-n);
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
        message.includes("502");
      console.error(`[fix] retry ${i}/${attempts} ${label}: ${message.slice(0, 160)}`);
      if (!transient || i === attempts) break;
      await new Promise((r) => setTimeout(r, 1200 * i));
    }
  }
  throw last instanceof Error ? last : new Error(String(last));
}

async function relabelNextStep(row: Row): Promise<RelabelNext> {
  const taxonomy = loadTaxonomy();
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: 0,
    json: true,
    max_tokens: 512,
    messages: [
      { role: "system", content: readPrompt("relabel_next_step.md") },
      {
        role: "user",
        content: JSON.stringify({
          current_next_step: row.expected_output.next_step,
          definitions: taxonomy.next_step_definitions,
          transcript: row.transcript_clean,
        }),
      },
    ],
  });
  const parsed = extractAndUnwrapJson(content) as RelabelNext;
  if (!parsed.next_step || !taxonomy.next_steps.includes(parsed.next_step)) {
    throw new Error(`invalid next_step ${parsed.next_step}`);
  }
  if (parsed.confidence !== "high" && parsed.confidence !== "low") {
    parsed.confidence = "low";
  }
  return parsed;
}

async function relabelSentiment(row: Row): Promise<RelabelSent> {
  const taxonomy = loadTaxonomy();
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: 0,
    json: true,
    max_tokens: 256,
    messages: [
      { role: "system", content: readPrompt("relabel_sentiment.md") },
      {
        role: "user",
        content: JSON.stringify({
          definitions: taxonomy.sentiment_definitions,
          last_turns: lastCallerTurns(row.transcript_clean, 4),
        }),
      },
    ],
  });
  const parsed = extractAndUnwrapJson(content) as RelabelSent;
  if (!["positive", "neutral", "negative"].includes(parsed.sentiment)) {
    throw new Error(`invalid sentiment ${parsed.sentiment}`);
  }
  if (parsed.confidence !== "high" && parsed.confidence !== "low") {
    parsed.confidence = "low";
  }
  return parsed;
}

function loadIssueIds(path: string, key: string): Set<string> {
  const issues = JSON.parse(fs.readFileSync(path, "utf8")) as Record<string, string[]>;
  return new Set(issues[key] ?? []);
}

function expectedOutcomeForNext(next: string): string | null {
  if (next === "clinic_to_call_back" || next === "call_patient_when_slot_opens") {
    return "callback_needed";
  }
  if (
    next === "patient_to_call_back_with_info" ||
    next === "patient_to_contact_insurer" ||
    next === "patient_to_contact_other_party"
  ) {
    return "patient_action_required";
  }
  return null;
}

async function main(): Promise<void> {
  const config = loadConfig();
  const limit = pLimit(Math.min(config.concurrency, 3));
  const issuesPath = rootJoin("reports", "issues_baseline.json");
  const stablePath = rootJoin("reports", "gecx_stable_1782.jsonl");
  const quarantinePath = rootJoin("data", "quarantine", "blind_unstable.jsonl");

  const c2Ids = loadIssueIds(issuesPath, "C2_summary_value_not_in_call");
  const c3a = loadIssueIds(issuesPath, "C3a_grudging_end_not_negative");
  const c3b = loadIssueIds(issuesPath, "C3b_warm_end_labelled_neutral");
  const c3c = loadIssueIds(issuesPath, "C3c_warm_end_labelled_negative");
  const c3Ids = new Set([...c3a, ...c3b, ...c3c]);

  const rows = readJsonl<Row>(stablePath);
  const byId = new Map(rows.map((r) => [r.id, r]));
  const reviewQueue: ReviewItem[] = [];
  const dropped: string[] = [];
  const outcomeFlags: Array<{ id: string; next_step: string; outcome: string; expected_outcome: string }> = [];

  console.log(`[fix] loaded ${rows.length}; C2=${c2Ids.size} C3=${c3Ids.size}`);

  // --- P0 summaries ---
  let c2Done = 0;
  await Promise.all(
    [...c2Ids].map((id) =>
      limit(async () => {
        const row = byId.get(id);
        if (!row) return;
        const before = row.expected_output.summary;
        try {
          const after = await withRetry(`summary ${id}`, () =>
            writeSummaryForScenario(asScenario(row), row.transcript_clean, 2),
          );
          const stillBad = summaryInventedConstraint(
            after,
            row.transcript_clean,
            row.scenario.constraints,
          );
          if (stillBad.length) {
            dropped.push(id);
            console.log(`[fix] DROP ${id} summary still invents: ${stillBad.join(", ")}`);
            return;
          }
          row.expected_output.summary = after;
          recordChange(row, {
            field: "summary",
            old: before,
            new: after,
            reason: "C2 regenerate transcript-only",
            check_id: "C2",
          });
          c2Done += 1;
          console.log(`[fix] summary ${id} ok (${c2Done}/${c2Ids.size})`);
        } catch (err) {
          dropped.push(id);
          const message = err instanceof Error ? err.message : String(err);
          console.error(`[fix] DROP ${id} summary failed: ${message}`);
        }
      }),
    ),
  );

  // --- P0 next_step relabel all clarify_with_patient ---
  const clarifyRows = rows.filter((r) => r.expected_output.next_step === "clarify_with_patient");
  console.log(`[fix] relabeling next_step for ${clarifyRows.length} clarify_with_patient`);
  let nsDone = 0;
  await Promise.all(
    clarifyRows.map((row) =>
      limit(async () => {
        const before = row.expected_output.next_step;
        try {
          const result = await withRetry(`next ${row.id}`, () => relabelNextStep(row));
          if (result.next_step !== before) {
            row.expected_output.next_step = result.next_step;
            recordChange(row, {
              field: "next_step",
              old: before,
              new: result.next_step,
              reason: result.rationale ?? "clarify relabel",
              check_id: "C1",
              confidence: result.confidence,
            });
            const wantOutcome = expectedOutcomeForNext(result.next_step);
            if (wantOutcome && row.expected_output.outcome !== wantOutcome) {
              outcomeFlags.push({
                id: row.id,
                next_step: result.next_step,
                outcome: row.expected_output.outcome,
                expected_outcome: wantOutcome,
              });
            }
            if (
              result.confidence === "low" ||
              row.split === "val" ||
              row.split === "test_iid" ||
              row.split === "test_novel"
            ) {
              reviewQueue.push({
                id: row.id,
                split: row.split,
                check_id: "C1",
                field: "next_step",
                old: before,
                new: result.next_step,
                confidence: result.confidence,
                rationale: result.rationale,
              });
            }
          } else if (result.confidence === "low") {
            reviewQueue.push({
              id: row.id,
              split: row.split,
              check_id: "C1",
              field: "next_step",
              old: before,
              new: before,
              confidence: "low",
              rationale: result.rationale,
              note: "kept clarify_with_patient at low confidence",
            });
          }
        } catch (err) {
          const message = err instanceof Error ? err.message : String(err);
          reviewQueue.push({
            id: row.id,
            split: row.split,
            check_id: "C1",
            field: "next_step",
            old: before,
            new: before,
            confidence: "low",
            note: `relabel failed: ${message.slice(0, 120)}`,
          });
        }
        nsDone += 1;
        if (nsDone % 25 === 0 || nsDone === clarifyRows.length) {
          console.log(`[fix] next_step ${nsDone}/${clarifyRows.length}`);
        }
      }),
    ),
  );

  // --- P1 sentiment ---
  const sentRows = rows.filter((r) => c3Ids.has(r.id));
  console.log(`[fix] relabeling sentiment for ${sentRows.length}`);
  let sDone = 0;
  await Promise.all(
    sentRows.map((row) =>
      limit(async () => {
        const before = row.expected_output.sentiment;
        try {
          const result = await withRetry(`sent ${row.id}`, () => relabelSentiment(row));
          if (result.sentiment !== before) {
            row.expected_output.sentiment = result.sentiment;
            recordChange(row, {
              field: "sentiment",
              old: before,
              new: result.sentiment,
              reason: result.rationale ?? "end-of-call sentiment",
              check_id: c3a.has(row.id) ? "C3a" : c3c.has(row.id) ? "C3c" : "C3b",
              confidence: result.confidence,
            });
            if (
              result.confidence === "low" ||
              row.split === "val" ||
              row.split === "test_iid" ||
              row.split === "test_novel"
            ) {
              reviewQueue.push({
                id: row.id,
                split: row.split,
                check_id: c3a.has(row.id) ? "C3a" : c3c.has(row.id) ? "C3c" : "C3b",
                field: "sentiment",
                old: before,
                new: result.sentiment,
                confidence: result.confidence,
                rationale: result.rationale,
              });
            }
          }
        } catch (err) {
          const message = err instanceof Error ? err.message : String(err);
          reviewQueue.push({
            id: row.id,
            split: row.split,
            check_id: "C3",
            field: "sentiment",
            old: before,
            new: before,
            confidence: "low",
            note: `relabel failed: ${message.slice(0, 120)}`,
          });
        }
        sDone += 1;
        if (sDone % 25 === 0 || sDone === sentRows.length) {
          console.log(`[fix] sentiment ${sDone}/${sentRows.length}`);
        }
      }),
    ),
  );

  const kept = rows.filter((r) => !dropped.includes(r.id));
  const v2Path = rootJoin("reports", "gecx_stable_v2.jsonl");
  writeJsonl(v2Path, kept);
  console.log(`[fix] wrote ${v2Path} rows=${kept.length} dropped=${dropped.length}`);

  // --- Quarantine 289: same next_step + sentiment rules on clarify / all for sentiment heuristics ---
  // Load full records for quarantine IDs from raw.
  const qMeta = readJsonl<{ id: string }>(quarantinePath);
  const qIds = new Set(qMeta.map((r) => r.id));
  const rawAccepted = new Map<string, Row>();
  for (const row of readJsonl<Row>(rootJoin("data", "raw", "attempts.jsonl"))) {
    if (row.accepted && qIds.has(row.id)) rawAccepted.set(row.id, row);
  }
  const qRows = [...rawAccepted.values()];
  console.log(`[fix] quarantine rows with transcripts: ${qRows.length}`);

  const qClarify = qRows.filter((r) => r.expected_output.next_step === "clarify_with_patient");
  await Promise.all(
    qClarify.map((row) =>
      limit(async () => {
        const before = row.expected_output.next_step;
        try {
          const result = await withRetry(`q-next ${row.id}`, () => relabelNextStep(row));
          if (result.next_step !== before) {
            row.expected_output.next_step = result.next_step;
            recordChange(row, {
              field: "next_step",
              old: before,
              new: result.next_step,
              reason: result.rationale ?? "quarantine clarify relabel",
              check_id: "C1",
              confidence: result.confidence,
            });
          }
        } catch (err) {
          console.error(`[fix] quarantine next failed ${row.id}`);
        }
      }),
    ),
  );

  // Sentiment on all quarantine: cheap enough (~289)
  await Promise.all(
    qRows.map((row) =>
      limit(async () => {
        const before = row.expected_output.sentiment;
        try {
          const result = await withRetry(`q-sent ${row.id}`, () => relabelSentiment(row));
          if (result.sentiment !== before) {
            row.expected_output.sentiment = result.sentiment;
            recordChange(row, {
              field: "sentiment",
              old: before,
              new: result.sentiment,
              reason: result.rationale ?? "quarantine sentiment",
              check_id: "C3",
              confidence: result.confidence,
            });
          }
        } catch {
          /* keep */
        }
      }),
    ),
  );

  // Quarantine summary C2 using invented check
  for (const row of qRows) {
    const bad = summaryInventedConstraint(
      row.expected_output.summary,
      row.transcript_clean,
      row.scenario.constraints,
    );
    if (!bad.length) continue;
    try {
      const after = await withRetry(`q-sum ${row.id}`, () =>
        writeSummaryForScenario(asScenario(row), row.transcript_clean, 2),
      );
      const still = summaryInventedConstraint(after, row.transcript_clean, row.scenario.constraints);
      if (!still.length) {
        const before = row.expected_output.summary;
        row.expected_output.summary = after;
        recordChange(row, {
          field: "summary",
          old: before,
          new: after,
          reason: "quarantine C2 regenerate",
          check_id: "C2",
        });
      }
    } catch {
      /* keep old */
    }
  }

  const qOut = rootJoin("reports", "gecx_quarantine_v2.jsonl");
  writeJsonl(qOut, qRows);

  fs.writeFileSync(
    rootJoin("reports", "review_queue_v2.json"),
    JSON.stringify(
      {
        dropped_summary_ids: dropped,
        outcome_mismatch_flags: outcomeFlags,
        review_queue: reviewQueue,
      },
      null,
      2,
    ),
    "utf8",
  );

  // Markdown review queue
  const md: string[] = [
    "# Review queue v2",
    "",
    `Dropped after summary regen (still inventing): ${dropped.length}`,
    ...dropped.map((id) => `- ${id}`),
    "",
    `Outcome mismatch flags (not auto-changed): ${outcomeFlags.length}`,
    "",
    "| ID | next_step | current outcome | expected outcome |",
    "|---|---|---|---|",
    ...outcomeFlags.map(
      (f) => `| ${f.id} | ${f.next_step} | ${f.outcome} | ${f.expected_outcome} |`,
    ),
    "",
    `Relabel review items: ${reviewQueue.length}`,
    "",
    "| ID | Split | Check | Field | Old | New | Confidence | Notes |",
    "|---|---|---|---|---|---|---|---|",
    ...reviewQueue.map(
      (r) =>
        `| ${r.id} | ${r.split} | ${r.check_id} | ${r.field} | ${r.old} | ${r.new} | ${r.confidence ?? ""} | ${(r.rationale ?? r.note ?? "").replaceAll("|", "/")} |`,
    ),
    "",
  ];
  fs.writeFileSync(rootJoin("reports", "review_queue_v2.md"), md.join("\n"), "utf8");

  console.log(`[fix] done. stable_v2=${kept.length} quarantine_v2=${qRows.length} review=${reviewQueue.length}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
