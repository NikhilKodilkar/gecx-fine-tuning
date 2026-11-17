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
      return "Call ends before the issue is fixed (system down, needs provider, missing info). Do not fully resolve.";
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
