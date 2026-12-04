import fs from "node:fs";
import { loadTaxonomy } from "./loadConfig.js";
import { rootJoin } from "./paths.js";
import type { Taxonomy } from "./types.js";

export function readPrompt(name: string): string {
  return fs.readFileSync(rootJoin("prompts", name), "utf8");
}

/**
 * Ending instructions built from the taxonomy's label definitions, so the generator is told
 * what the outcome and next_step actually mean on a call. Throws when a label has no definition.
 */
export function endingDirective(
  outcome: string,
  nextStep: string,
  taxonomy: Taxonomy = loadTaxonomy(),
): string[] {
  const outcomeDef = taxonomy.outcome_definitions?.[outcome];
  const stepDef = taxonomy.next_step_definitions?.[nextStep];
  if (!outcomeDef) throw new Error(`No outcome definition in taxonomy for: ${outcome}`);
  if (!stepDef) throw new Error(`No next_step definition in taxonomy for: ${nextStep}`);

  return [
    `Ending lock (outcome): ${outcomeDef}`,
    `Ending lock (next step): ${stepDef}`,
    "Do not say the label names out loud. The last few turns must make both locks true. Do not add promises or actions that contradict either lock.",
  ];
}

export function difficultyInstructions(difficulty: string): string {
  switch (difficulty) {
    case "straightforward":
      return "One clear issue. Cooperative caller. Plain, direct conversation. How the call ends is set by the ending locks (outcome and next step), not by this difficulty.";
    case "multi_issue":
      return "Primary issue first, then caller briefly raises secondary issue(s) from secondary_intents. Primary intent remains the main thread.";
    case "incomplete_resolution":
      return [
        "Call ends before the issue is fixed. Do NOT complete the refill, booking, auth, or billing fix on this call.",
        "Enact required_next_step in substance (do not speak the label):",
        "- clarify_with_patient: the LAST agent turn must ask the caller for one specific missing detail (as a question or a request like 'I need the member ID'); do NOT escalate, transfer, or tell them to call back later instead of asking now.",
        "- patient_to_call_back_with_info: tell the caller to find the missing detail and call the clinic back; do not ask the question on this call.",
        "- clinic_to_call_back: promise that the clinic will call the patient back; do not finish the request now.",
        "- patient_to_contact_other_party: tell the caller they must contact a third party that is not the insurer.",
        "- submit_prior_auth: prior auth is still pending/to be submitted later — not finished now.",
        "- provider_review_required / route_to_nurse: explicit handoff only; primary issue still unresolved.",
        "- send_refill_to_pharmacy: may be promised as a later send, but not confirmed as already completed.",
        "Ending tone must match caller_mood_end (if negative, keep mild frustration; do not close cheerfully).",
      ].join(" ");
    case "frustrated_caller":
      return "Caller is irritated: interruptions, repeated complaints. Ending mood must match caller_mood_end.";
    case "asr_errors":
      return "Write a clean conversation; noise is added later by code. Keep facts clear and recoverable.";
    case "ambiguous_next_step":
      return "End with unclear ownership of the follow-up. The agent should explicitly leave next-step ownership uncertain (for example not sure who will take the lead) and make no concrete commitment. Multiple possible next actions; no clear owner.";
    default:
      return "";
  }
}

export const BANNED_PHRASES = [
  "as an AI",
  "how may I assist you today",
  "your call is important to us",
  "per my last",
  "circle back",
  "best practices",
];
