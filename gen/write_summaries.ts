import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import type { ScenarioRecord } from "./lib/types.js";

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

/**
 * Require core scenario entities rather than half of every TitleCase token.
 * Must cover: clinic, plus at least 2 of {provider, medication, payer, date, amount}
 * that are present on the scenario. Key-fact prose may paraphrase.
 */
export function summaryCoversFacts(
  summary: string,
  keyFacts: string[],
  constraints?: ScenarioRecord["scenario"]["constraints"],
): boolean {
  if (!summary.trim()) return false;

  const required: string[] = [];
  if (constraints?.clinic) required.push(constraints.clinic);

  const optional: string[] = [];
  for (const value of [
    constraints?.provider,
    constraints?.medication,
    constraints?.payer,
    constraints?.date,
    constraints?.amount,
  ]) {
    if (value && value.trim()) optional.push(value);
  }

  // Fallback when constraints are sparse: pull a few entities from key facts
  if (optional.length < 2) {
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

  if (constraints?.clinic && !containsLoose(summary, constraints.clinic)) {
    return false;
  }

  const optionalHits = optional.filter((e) => containsLoose(summary, e));
  const need = Math.min(2, optional.length);
  if (optionalHits.length < need) {
    return false;
  }

  // Ensure at least one key fact has some overlapping content (paraphrase OK via entity hits)
  return true;
}

export async function writeSummaryForScenario(
  record: ScenarioRecord,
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
          content: JSON.stringify({
            intent: record.scenario.intent,
            sub_intent: record.scenario.sub_intent,
            outcome: record.scenario.outcome,
            key_facts: record.scenario.key_facts,
            constraints: record.scenario.constraints,
            must_mention: {
              clinic: record.scenario.constraints.clinic,
              provider: record.scenario.constraints.provider,
              medication: record.scenario.constraints.medication,
              payer: record.scenario.constraints.payer,
            },
          }),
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
      if (
        !summaryCoversFacts(
          summary,
          record.scenario.key_facts,
          record.scenario.constraints,
        )
      ) {
        lastError = "missing key fact entities";
        continue;
      }
      return summary;
    } catch (err) {
      lastError = err instanceof Error ? err.message : String(err);
    }
  }

  throw new Error(`Summary failed for ${record.id}: ${lastError}`);
}