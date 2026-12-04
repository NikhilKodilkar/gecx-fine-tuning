import { dispositionCode } from "./lib/disposition.js";
import { chatCompletion, extractAndUnwrapJson } from "./lib/llm.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { readPrompt } from "./lib/prompts.js";
import type { Outcome, Scenario, Taxonomy, Turn } from "./lib/types.js";

export type BlindPrediction = {
  intent: string;
  outcome: string;
  next_step: string;
  sentiment: string;
};

export type FidelityResult = {
  key_facts: Array<{ fact: string; covered: boolean }>;
  outcome_happens: boolean;
  contradiction: boolean;
  real_pii: boolean;
  real_org: boolean;
  length_ok: boolean;
};

export type ValidationResult = {
  accept: boolean;
  blind_match: boolean;
  fidelity_pass: boolean;
  reasons: string[];
  blind: BlindPrediction;
  fidelity: FidelityResult;
};

function transcriptBlob(turns: Turn[]): string {
  return turns.map((t) => t.text).join("\n").toLowerCase();
}

function hasHardPiiSignal(turns: Turn[]): boolean {
  const blob = transcriptBlob(turns);
  const markers = [
    "ssn",
    "social security",
    "driver license",
    "driver's license",
    "passport number",
  ];
  for (const m of markers) {
    if (blob.includes(m)) return true;
  }
  // Long unbroken digit runs (likely account/SSN-like), ignoring dates like 1955-12-03
  for (const turn of turns) {
    let run = 0;
    for (const ch of turn.text) {
      if (ch >= "0" && ch <= "9") {
        run += 1;
        if (run >= 9) return true;
      } else if (ch === "-" || ch === "/") {
        // date separators — reset soft
        if (run > 0 && run <= 4) run = 0;
      } else {
        run = 0;
      }
    }
  }
  return false;
}

const KNOWN_REAL_ORGS = [
  "kaiser",
  "mayo clinic",
  "unitedhealthcare",
  "united health",
  "aetna",
  "cigna",
  "blue cross",
  "blue shield",
  "cvs",
  "walgreens",
  "humana",
  "anthem",
  "cleveland clinic",
  "johns hopkins",
];

function hasKnownRealOrg(turns: Turn[], scenario: Scenario): boolean {
  const blob = transcriptBlob(turns);
  const allowed = [
    scenario.constraints.clinic,
    scenario.constraints.payer,
  ]
    .filter(Boolean)
    .map((s) => String(s).toLowerCase());

  for (const org of KNOWN_REAL_ORGS) {
    if (!blob.includes(org)) continue;
    // If the "real" token is part of our fictional allowed names, ignore
    const inAllowed = allowed.some((a) => a.includes(org));
    if (!inAllowed) return true;
  }
  return false;
}

function formatTranscript(turns: Turn[]): string {
  return turns
    .map((t) => `${t.speaker === "agent" ? "Agent" : "Patient"}: ${t.text}`)
    .join("\n");
}

function requireString(
  obj: Record<string, unknown>,
  key: string,
  label: string,
): string {
  const value = obj[key];
  if (typeof value !== "string" || !value.trim()) {
    throw new Error(`${label} missing required string key: ${key}`);
  }
  return value.trim();
}

function requireBoolean(
  obj: Record<string, unknown>,
  key: string,
  label: string,
): boolean {
  const value = obj[key];
  if (typeof value !== "boolean") {
    throw new Error(`${label} missing required boolean key: ${key}`);
  }
  return value;
}

export function parseBlindPrediction(raw: unknown): BlindPrediction {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
    throw new Error("Blind prediction is not an object");
  }
  const obj = raw as Record<string, unknown>;
  const intent = requireString(obj, "intent", "Blind prediction");
  const outcome = requireString(obj, "outcome", "Blind prediction");
  const next_step = requireString(obj, "next_step", "Blind prediction");
  const sentiment = requireString(obj, "sentiment", "Blind prediction");
  return { intent, outcome, next_step, sentiment };
}

export function parseFidelityResult(raw: unknown): FidelityResult {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
    throw new Error("Fidelity result is not an object");
  }
  const obj = raw as Record<string, unknown>;
  if (!Array.isArray(obj.key_facts)) {
    throw new Error("Fidelity result missing key_facts array");
  }
  const key_facts: Array<{ fact: string; covered: boolean }> = [];
  for (const item of obj.key_facts) {
    if (!item || typeof item !== "object" || Array.isArray(item)) {
      throw new Error("Fidelity key_facts entry is invalid");
    }
    const row = item as Record<string, unknown>;
    const fact = requireString(row, "fact", "Fidelity key_facts entry");
    if (typeof row.covered !== "boolean") {
      throw new Error("Fidelity key_facts entry missing covered boolean");
    }
    key_facts.push({ fact, covered: row.covered });
  }
  return {
    key_facts,
    outcome_happens: requireBoolean(obj, "outcome_happens", "Fidelity result"),
    contradiction: requireBoolean(obj, "contradiction", "Fidelity result"),
    real_pii: requireBoolean(obj, "real_pii", "Fidelity result"),
    real_org: requireBoolean(obj, "real_org", "Fidelity result"),
    length_ok: requireBoolean(obj, "length_ok", "Fidelity result"),
  };
}

/**
 * Input for the blind labeler: the transcript, the allowed labels, and the label definitions
 * (the same ones the generator is given). Nothing about the scenario is included, so it stays blind.
 */
export function buildBlindPayload(turns: Turn[], taxonomy: Taxonomy = loadTaxonomy()) {
  return {
    enums: {
      intent: Object.keys(taxonomy.intents),
      outcome: taxonomy.outcomes,
      next_step: taxonomy.next_steps,
      sentiment: taxonomy.sentiments,
    },
    definitions: {
      outcome: taxonomy.outcome_definitions,
      next_step: taxonomy.next_step_definitions,
    },
    transcript: formatTranscript(turns),
    required_output_keys: ["intent", "outcome", "next_step", "sentiment"],
  };
}

export async function blindLabel(turns: Turn[]): Promise<BlindPrediction> {
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: config.validator.temperature,
    json: true,
    max_tokens: 1024,
    messages: [
      { role: "system", content: readPrompt("validator_blind.md") },
      {
        role: "user",
        content: JSON.stringify(buildBlindPayload(turns)),
      },
    ],
  });
  console.log(
    `[validate.blind] raw_preview=${JSON.stringify(content).slice(0, 400)}`,
  );
  const parsed = extractAndUnwrapJson(content);
  console.log(
    `[validate.blind] unwrapped=${JSON.stringify(parsed).slice(0, 400)}`,
  );
  return parseBlindPrediction(parsed);
}

export async function fidelityCheck(
  scenario: Scenario,
  turns: Turn[],
): Promise<FidelityResult> {
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: config.validator.temperature,
    json: true,
    max_tokens: 2048,
    messages: [
      { role: "system", content: readPrompt("validator_fidelity.md") },
      {
        role: "user",
        content: JSON.stringify({
          scenario,
          transcript: formatTranscript(turns),
          required_output_keys: [
            "key_facts",
            "outcome_happens",
            "contradiction",
            "real_pii",
            "real_org",
            "length_ok",
          ],
        }),
      },
    ],
  });
  console.log(
    `[validate.fidelity] raw_preview=${JSON.stringify(content).slice(0, 400)}`,
  );
  const parsed = extractAndUnwrapJson(content);
  console.log(
    `[validate.fidelity] unwrapped=${JSON.stringify(parsed).slice(0, 400)}`,
  );
  const fidelity = parseFidelityResult(parsed);
  // Authoritative length rule: substantiality floor only (upper target is soft).
  const minTurns = scenario.constraints.target_turns[0] ?? 10;
  fidelity.length_ok = turns.length >= minTurns;
  // Downgrade over-sensitive PII/org flags for synthetic Faker-style content.
  if (fidelity.real_pii && !hasHardPiiSignal(turns)) {
    fidelity.real_pii = false;
  }
  if (fidelity.real_org && !hasKnownRealOrg(turns, scenario)) {
    fidelity.real_org = false;
  }
  return fidelity;
}

/** Positive and neutral are compatible for cooperative calls; negative is strict. */
export function sentimentsCompatible(
  expected: string,
  predicted: string,
  difficulty: string,
): boolean {
  if (expected === predicted) return true;
  if (
    difficulty === "frustrated_caller" ||
    difficulty === "incomplete_resolution"
  ) {
    // Incomplete / frustrated calls often end flat or mildly annoyed; neg↔neu OK.
    const soft = new Set(["negative", "neutral"]);
    return soft.has(expected) && soft.has(predicted);
  }
  // Cooperative / other: polite closings often read positive vs coded neutral.
  const soft = new Set(["positive", "neutral"]);
  return soft.has(expected) && soft.has(predicted);
}

/** Optional expected_output targets for post-audit blind match (prefer over scenario). */
export type BlindTargets = {
  intent?: string;
  outcome?: string;
  next_step?: string;
  sentiment?: string;
  disposition_code?: string;
};

/** disposition_code must be PREFIX[intent] + "_" + outcome.upper(). */
export function dispositionMatches(
  intent: string,
  outcome: string,
  code: string,
): boolean {
  return dispositionCode(loadTaxonomy(), intent, outcome as Outcome) === code;
}

export function scoreValidation(options: {
  scenario: Scenario;
  blind: BlindPrediction;
  fidelity: FidelityResult;
  expected?: BlindTargets;
}): ValidationResult {
  const reasons: string[] = [];
  const { scenario, blind, fidelity } = options;
  const intentTarget = options.expected?.intent ?? scenario.intent;
  const outcomeTarget = options.expected?.outcome ?? scenario.outcome;
  const nextTarget = options.expected?.next_step ?? scenario.required_next_step;
  const sentTarget = options.expected?.sentiment ?? scenario.caller_mood_end;

  const intentOk = blind.intent === intentTarget;
  const outcomeOk = blind.outcome === outcomeTarget;
  const nextOk = blind.next_step === nextTarget;
  const sentExact = blind.sentiment === sentTarget;
  const sentOk = sentimentsCompatible(
    sentTarget,
    blind.sentiment,
    scenario.difficulty,
  );

  const hardBlind = intentOk && outcomeOk;
  let softBlindOk = hardBlind;
  if (
    scenario.difficulty === "ambiguous_next_step" ||
    scenario.difficulty === "asr_errors"
  ) {
    softBlindOk = hardBlind;
    if (!nextOk) reasons.push("soft:next_step_mismatch");
    if (!sentExact) reasons.push("soft:sentiment_mismatch");
  } else {
    softBlindOk = hardBlind && nextOk && sentOk;
    if (!nextOk) reasons.push("next_step_mismatch");
    if (!sentOk) reasons.push("sentiment_mismatch");
    else if (!sentExact) reasons.push("soft:sentiment_compatible");
  }

  if (!intentOk) reasons.push("intent_mismatch");
  if (!outcomeOk) reasons.push("outcome_mismatch");

  if (
    scenario.difficulty === "incomplete_resolution" &&
    (!intentOk || !outcomeOk || !nextOk || !sentOk)
  ) {
    console.log(
      `[incomplete_diag] ${scenario.intent}|${scenario.sub_intent} ` +
        `out ${outcomeTarget}->${blind.outcome} ` +
        `next ${nextTarget}->${blind.next_step} ` +
        `sent ${sentTarget}->${blind.sentiment} ` +
        `reasons=${reasons.join(",")}`,
    );
  }

  const allFactsCovered =
    Array.isArray(fidelity.key_facts) &&
    fidelity.key_facts.length > 0 &&
    fidelity.key_facts.every((f) => f.covered);

  const fidelity_pass =
    allFactsCovered &&
    fidelity.outcome_happens === true &&
    fidelity.contradiction === false &&
    fidelity.real_pii === false &&
    fidelity.real_org === false &&
    fidelity.length_ok === true;

  if (!allFactsCovered) reasons.push("key_fact_gap");
  if (!fidelity.outcome_happens) reasons.push("outcome_not_realized");
  if (fidelity.contradiction) reasons.push("contradiction");
  if (fidelity.real_pii) reasons.push("real_pii");
  if (fidelity.real_org) reasons.push("real_org");
  if (!fidelity.length_ok) reasons.push("length");

  const blind_match = softBlindOk;
  const accept = fidelity_pass && blind_match;

  return {
    accept,
    blind_match,
    fidelity_pass,
    reasons,
    blind,
    fidelity,
  };
}

/** Warning-only C1 helper: last two agent turns contain a '?'. */
export function clarifyHasQuestion(turns: Turn[]): boolean {
  const agent = turns.filter((t) => t.speaker === "agent").map((t) => t.text);
  const lastTwo = agent.slice(-2);
  return lastTwo.some((t) => t.includes("?"));
}

/** LLM judge: agent asks for one specific missing detail (question or request). */
export async function clarifyAsksForDetail(turns: Turn[]): Promise<boolean> {
  const agent = turns.filter((t) => t.speaker === "agent");
  const lastTwo = agent.slice(-2);
  const config = loadConfig();
  const content = await chatCompletion({
    model: config.validator.model,
    temperature: 0,
    json: true,
    max_tokens: 256,
    messages: [
      { role: "system", content: readPrompt("clarify_request_judge.md") },
      {
        role: "user",
        content: JSON.stringify({ last_two_agent_turns: lastTwo }),
      },
    ],
  });
  const parsed = extractAndUnwrapJson(content) as { asks_for_detail?: boolean };
  return parsed.asks_for_detail === true;
}

export async function validateRecord(options: {
  scenario: Scenario;
  turns: Turn[];
  expected?: BlindTargets;
}): Promise<ValidationResult> {
  const blind = await blindLabel(options.turns);
  const fidelity = await fidelityCheck(options.scenario, options.turns);
  const scored = scoreValidation({
    scenario: options.scenario,
    blind,
    fidelity,
    expected: options.expected,
  });

  const nextTarget =
    options.expected?.next_step ?? options.scenario.required_next_step;
  if (nextTarget === "clarify_with_patient") {
    const asks = await clarifyAsksForDetail(options.turns);
    if (!asks) {
      scored.reasons.push("clarify_without_detail_request");
      scored.accept = false;
    } else if (!clarifyHasQuestion(options.turns)) {
      // Statement-form requests are allowed; keep ? absence as a soft warning only.
      scored.reasons.push("soft:clarify_without_question_mark");
    }
  }

  if (options.expected?.disposition_code) {
    const intent = options.expected.intent ?? options.scenario.intent;
    const outcome = options.expected.outcome ?? options.scenario.outcome;
    if (!dispositionMatches(intent, outcome, options.expected.disposition_code)) {
      scored.reasons.push("disposition_code_mismatch");
      scored.accept = false;
    }
  }

  return scored;
}