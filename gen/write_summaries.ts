import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import type { ScenarioRecord, Turn } from "./lib/types.js";

function normalizeText(value: string): string {
  return value.toLowerCase().trim();
}

function containsLoose(haystack: string, needle: string): boolean {
  const h = normalizeText(haystack);
  const n = normalizeText(needle);
  if (!n) return true;
  if (h.includes(n)) return true;

  // Allow last-name-only match for "Dr. Smith"
  if (n.startsWith("dr ") || n.startsWith("dr.")) {
    const parts = n.replaceAll(".", " ").split(" ").filter(Boolean);
    const last = parts[parts.length - 1] ?? "";
    if (last.length >= 3 && h.includes(last)) return true;
  }

  // Allow ISO date <-> spoken date by checking year if present
  const year = n.split("-").find((p) => p.length === 4 && p.split("").every((c) => c >= "0" && c <= "9"));
  if (year && h.includes(year)) return true;

  return false;
}

const MONTH_NAMES = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

/** Pull an ISO yyyy-mm-dd value out of a key fact, if one is present. */
export function isoDateInFact(fact: string): string | undefined {
  for (const token of fact.split(" ")) {
    const t = token.replaceAll(",", "").replaceAll(".", "");
    if (t.length === 10 && t[4] === "-" && t[7] === "-") return t;
  }
  return undefined;
}

/** True when the summary states the given ISO date in any common written form. */
export function summaryStatesDate(summary: string, iso: string): boolean {
  const s = summary.toLowerCase();
  if (s.includes(iso)) return true;

  const [year, month, day] = iso.split("-");
  const monthName = MONTH_NAMES[Number(month) - 1] ?? "";
  const dayNum = String(Number(day));
  if (!monthName) return false;

  const forms = [
    `${monthName} ${dayNum}, ${year}`,
    `${monthName} ${dayNum} ${year}`,
    `${monthName.slice(0, 3)} ${dayNum}, ${year}`,
    `${dayNum} ${monthName} ${year}`,
    `${Number(month)}/${dayNum}/${year}`,
    `${month}/${day}/${year}`,
  ];
  return forms.some((f) => s.includes(f.toLowerCase()));
}

/**
 * Require core entities that were actually said on the call.
 * When spokenText is provided, only require clinic / optional entities / DOBs
 * that appear in the transcript — never force unspoken constraint values into the summary.
 */
export function summaryCoversFacts(
  summary: string,
  keyFacts: string[],
  constraints?: ScenarioRecord["scenario"]["constraints"],
  spokenText?: string,
): boolean {
  if (!summary.trim()) return false;

  const spoken = (spokenText ?? "").toLowerCase();
  const hasSpoken = spoken.length > 0;

  // DOB key facts: require in summary only when the date is spoken on the call (or no spoken filter).
  for (const fact of keyFacts) {
    if (!fact.toLowerCase().includes("birth")) continue;
    const iso = isoDateInFact(fact);
    if (!iso) continue;
    if (hasSpoken && !spoken.includes(iso) && !summaryStatesDate(spoken, iso)) continue;
    if (!summaryStatesDate(summary, iso)) return false;
  }

  if (constraints?.clinic) {
    const clinicSpoken = !hasSpoken || containsLoose(spoken, constraints.clinic);
    if (clinicSpoken && !containsLoose(summary, constraints.clinic)) {
      return false;
    }
  }

  const optional: string[] = [];
  for (const value of [
    constraints?.provider,
    constraints?.medication,
    constraints?.payer,
    constraints?.date,
    constraints?.amount,
  ]) {
    if (!value || !value.trim()) continue;
    if (hasSpoken && !containsLoose(spoken, value)) continue;
    optional.push(value);
  }

  // Fallback when constraints are sparse: pull a few entities from key facts
  if (optional.length < 2 && !hasSpoken) {
    for (const fact of keyFacts) {
      for (const token of fact.split(" ")) {
        const cleaned = token.replaceAll(",", "").replaceAll(".", "").replaceAll('"', "");
        if (!cleaned || cleaned.length < 4) continue;
        const hasDigit = cleaned.split("").some((c) => c >= "0" && c <= "9");
        const isMoney = cleaned.startsWith("$");
        const isTitle =
          cleaned[0] === cleaned[0]?.toUpperCase() &&
          cleaned.slice(1) === cleaned.slice(1).toLowerCase();
        if (hasDigit || isMoney || isTitle) optional.push(cleaned);
      }
    }
  }

  if (optional.length === 0) return true;
  const optionalHits = optional.filter((e) => containsLoose(summary, e));
  const need = Math.min(2, optional.length);
  return optionalHits.length >= need;
}

// Existing accepted summaries run 24-72 words (median 41); keep new ones in the same band.
export const MAX_SUMMARY_WORDS = 75;

export function summaryWithinLength(summary: string, maxWords = MAX_SUMMARY_WORDS): boolean {
  const words = summary.split(" ").filter((w) => w.trim().length > 0);
  return words.length > 0 && words.length <= maxWords;
}

/**
 * Build the factual input for the summarizer. The transcript is the source of
 * truth for what happened; participants lists who actually spoke on the call,
 * so named people who were only discussed (providers, pharmacies, payers) can
 * be told apart from people on the call.
 */
export function buildSummaryPayload(record: ScenarioRecord, turns: Turn[]) {
  const speakers: string[] = [];
  for (const turn of turns) {
    if (!speakers.includes(turn.speaker)) speakers.push(turn.speaker);
  }

  // Transcript-only payload: do not pass constraints/must_mention, or the model pads
  // the summary with scenario values that were never spoken on the call.
  return {
    intent: record.scenario.intent,
    sub_intent: record.scenario.sub_intent,
    outcome: record.scenario.outcome,
    key_facts: record.scenario.key_facts,
    caller_role: record.scenario.caller_role,
    participants: speakers,
    transcript: turns.map((t) => ({ speaker: t.speaker, text: t.text })),
  };
}

/** True when a constraint value appears in the summary but not in the transcript text. */
export function summaryInventedConstraint(
  summary: string,
  turns: Turn[],
  constraints?: ScenarioRecord["scenario"]["constraints"],
): string[] {
  if (!constraints) return [];
  const hay = turns.map((t) => t.text).join(" ").toLowerCase();
  const sum = summary.toLowerCase();
  const bad: string[] = [];
  for (const [key, value] of Object.entries(constraints)) {
    if (key === "target_turns" || value == null) continue;
    const v = String(value);
    if (!v.trim()) continue;
    if (sum.includes(v.toLowerCase()) && !hay.includes(v.toLowerCase())) {
      // Allow last-name match for Dr. X
      if (v.toLowerCase().startsWith("dr.")) {
        const parts = v.split(" ");
        const last = parts[parts.length - 1] ?? "";
        if (last.length >= 3 && hay.includes(last.toLowerCase())) continue;
      }
      // Allow short payer form (first two words)
      const words = v.toLowerCase().split(" ").filter(Boolean);
      if (words.length >= 3 && hay.includes(words.slice(0, 2).join(" "))) continue;
      bad.push(`${key}=${v}`);
    }
  }
  return bad;
}

export async function writeSummaryForScenario(
  record: ScenarioRecord,
  turns: Turn[],
  attempts = 3,
): Promise<string> {
  const config = loadConfig();
  const system = readPrompt("summary.md");
  let lastError = "unknown";

  for (let i = 0; i < attempts; i += 1) {
    const content = await chatCompletion({
      model: config.summarizer.model,
      temperature: config.summarizer.temperature,
      json: true,
      max_tokens: 512,
      messages: [
        { role: "system", content: system },
        {
          role: "user",
          content: JSON.stringify(buildSummaryPayload(record, turns)),
        },
      ],
    });

    try {
      const parsed = extractAndUnwrapJson(content) as { summary?: string };
      const summary = (parsed.summary ?? "").trim();
      if (!summary) {
        lastError = "empty summary";
        continue;
      }
      if (!summaryWithinLength(summary)) {
        lastError = "summary too long";
        continue;
      }
      const spoken = turns.map((t) => t.text).join(" ");
      if (
        !summaryCoversFacts(
          summary,
          record.scenario.key_facts,
          record.scenario.constraints,
          spoken,
        )
      ) {
        lastError = "missing key fact entities";
        continue;
      }
      const invented = summaryInventedConstraint(
        summary,
        turns,
        record.scenario.constraints,
      );
      if (invented.length) {
        lastError = `invented constraints: ${invented.join(", ")}`;
        continue;
      }
      return summary;
    } catch (err) {
      lastError = err instanceof Error ? err.message : String(err);
    }
  }

  throw new Error(`Summary failed for ${record.id}: ${lastError}`);
}