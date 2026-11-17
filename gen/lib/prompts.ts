import fs from "node:fs";
import { rootJoin } from "./paths.js";

export function readPrompt(name: string): string {
  return fs.readFileSync(rootJoin("prompts", name), "utf8");
}

export function difficultyInstructions(difficulty: string): string {
  switch (difficulty) {
    case "straightforward":
      return "One clear issue. Cooperative caller. Clean resolution path.";
    case "multi_issue":
      return "Primary issue first, then caller briefly raises secondary issue(s) from secondary_intents. Primary intent remains the main thread.";
    case "incomplete_resolution":
      return [
        "Call ends before the issue is fixed. Do NOT complete the refill, booking, auth, or billing fix on this call.",
        "Enact required_next_step in substance (do not speak the label):",
        "- clarify_with_patient: end by asking the caller for missing info; do NOT escalate, transfer, or promise provider/nurse review.",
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
      return "End with unclear ownership of the follow-up. Multiple possible next actions; no clear owner.";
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
