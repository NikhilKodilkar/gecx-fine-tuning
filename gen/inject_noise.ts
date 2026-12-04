import { loadAsrConfusions } from "./lib/loadConfig.js";
import { SeededRng } from "./lib/rng.js";
import type { Turn } from "./lib/types.js";

export type NoiseLogEntry = {
  type: string;
  from: string;
  to: string;
  turn_index: number;
};

export type NoiseResult = {
  turns: Turn[];
  noise_level: "none" | "light" | "heavy";
  noise_log: NoiseLogEntry[];
};

function protectEntities(keyFacts: string[]): string[] {
  const protectedTokens: string[] = [];
  for (const fact of keyFacts) {
    for (const token of fact.split(" ")) {
      const cleaned = token.replaceAll(",", "").replaceAll(".", "");
      if (!cleaned) continue;
      const lower = cleaned.toLowerCase();
      // Protect money, dates-like tokens, capitalized names, weekdays, drugs already handled carefully
      if (
        cleaned.startsWith("$") ||
        cleaned.split("").some((c) => c >= "0" && c <= "9") ||
        (cleaned[0] === cleaned[0]?.toUpperCase() && cleaned.length > 2)
      ) {
        protectedTokens.push(lower);
      }
    }
  }
  return protectedTokens;
}

function isProtected(word: string, protectedTokens: string[]): boolean {
  const lower = word.toLowerCase();
  for (const p of protectedTokens) {
    if (lower === p) return true;
    // Allow recoverable sound-alike only when mapping is explicitly safe (not entity swap)
  }
  return false;
}

function applyMapOnce(
  text: string,
  from: string,
  to: string,
): { text: string; changed: boolean } {
  const lower = text.toLowerCase();
  const idx = lower.indexOf(from.toLowerCase());
  if (idx < 0) return { text, changed: false };
  const next =
    text.slice(0, idx) + to + text.slice(idx + from.length);
  return { text: next, changed: true };
}

export function injectNoise(options: {
  turns: Turn[];
  difficulty: string;
  keyFacts: string[];
  seed: number;
  forceLightOnNonAsr?: boolean;
}): NoiseResult {
  const conf = loadAsrConfusions() as {
    drug_soundalikes: Record<string, string>;
    medical_terms: Record<string, string>;
    homophones: Record<string, string>;
    fillers: string[];
    dropped_words: string[];
  };

  const rng = new SeededRng(options.seed);
  const protectedTokens = protectEntities(options.keyFacts);
  let turns = options.turns.map((t) => ({ ...t }));
  const log: NoiseLogEntry[] = [];

  const isAsr = options.difficulty === "asr_errors";
  const light =
    !isAsr &&
    (options.forceLightOnNonAsr === true ||
      /* caller decides externally; default none here */ false);

  let targetErrors = 0;
  let noise_level: NoiseResult["noise_level"] = "none";
  if (isAsr) {
    targetErrors = rng.int(5, 12);
    noise_level = "heavy";
  } else if (light) {
    targetErrors = rng.int(1, 2);
    noise_level = "light";
  } else {
    return { turns, noise_level: "none", noise_log: [] };
  }

  const drugPairs = Object.entries(conf.drug_soundalikes);
  const medPairs = Object.entries(conf.medical_terms);
  const homoPairs = Object.entries(conf.homophones);

  let applied = 0;
  let guard = 0;
  while (applied < targetErrors && guard < targetErrors * 20) {
    guard += 1;
    const turnIndex = rng.int(0, turns.length - 1);
    const turn = turns[turnIndex]!;
    const kind = rng.pick([
      "drug",
      "medical",
      "homophone",
      "drop",
      "filler",
      "punct",
      "name",
    ] as const);

    if (kind === "drug" || kind === "medical") {
      const pairs = kind === "drug" ? drugPairs : medPairs;
      const [from, to] = rng.pick(pairs);
      // Recoverable sound-alike is allowed even for drug names in key facts
      const result = applyMapOnce(turn.text, from, to);
      if (result.changed) {
        turn.text = result.text;
        log.push({ type: kind, from, to, turn_index: turnIndex });
        applied += 1;
      }
      continue;
    }

    if (kind === "homophone") {
      const [from, to] = rng.pick(homoPairs);
      if (isProtected(from, protectedTokens)) continue;
      // Never swap weekday-like protected entities via homophone table
      const result = applyMapOnce(turn.text, from, to);
      if (result.changed) {
        turn.text = result.text;
        log.push({ type: "homophone", from, to, turn_index: turnIndex });
        applied += 1;
      }
      continue;
    }

    if (kind === "drop") {
      const words = turn.text.split(" ");
      if (words.length < 4) continue;
      const idx = rng.int(0, words.length - 1);
      const word = words[idx]!;
      if (isProtected(word, protectedTokens)) continue;
      if (!conf.dropped_words.includes(word.toLowerCase())) continue;
      words.splice(idx, 1);
      turn.text = words.join(" ");
      log.push({ type: "drop", from: word, to: "", turn_index: turnIndex });
      applied += 1;
      continue;
    }

    if (kind === "filler") {
      const filler = rng.pick(conf.fillers);
      turn.text = `${filler} ${turn.text}`;
      log.push({ type: "filler", from: "", to: filler, turn_index: turnIndex });
      applied += 1;
      continue;
    }

    if (kind === "punct") {
      const next = turn.text.replaceAll(".", " ").replaceAll(",", " ").replaceAll("?", "");
      if (next !== turn.text) {
        turn.text = next.replaceAll("  ", " ").trim();
        log.push({ type: "punct", from: "punct", to: "stripped", turn_index: turnIndex });
        applied += 1;
      }
      continue;
    }

    if (kind === "name") {
      const words = turn.text.split(" ");
      const idx = words.findIndex((w) => {
        const c = w.replaceAll(",", "").replaceAll(".", "");
        return (
          c.length > 3 &&
          c[0] === c[0]?.toUpperCase() &&
          c !== "Dr" &&
          !isProtected(c, protectedTokens)
        );
      });
      if (idx < 0) continue;
      const original = words[idx]!;
      // Mild misspelling: duplicate a vowel-ish middle char if possible
      if (original.length < 4) continue;
      const mid = Math.floor(original.length / 2);
      const mutated =
        original.slice(0, mid) + original[mid] + original.slice(mid);
      words[idx] = mutated;
      turn.text = words.join(" ");
      log.push({
        type: "name",
        from: original,
        to: mutated,
        turn_index: turnIndex,
      });
      applied += 1;
    }
  }

  // Occasional merge of adjacent same-speaker turns for heavy noise
  if (isAsr && turns.length > 6 && rng.chance(0.35)) {
    const i = rng.int(0, turns.length - 2);
    if (turns[i]!.speaker === turns[i + 1]!.speaker) {
      const a = turns[i]!.text;
      const b = turns[i + 1]!.text;
      turns[i] = { speaker: turns[i]!.speaker, text: `${a} ${b}` };
      turns.splice(i + 1, 1);
      log.push({ type: "merge", from: "two_turns", to: "one", turn_index: i });
    }
  }

  return { turns, noise_level, noise_log: log };
}

/** Decide light noise for 25% of non-asr calls. */
export function shouldApplyLightNoise(seed: number): boolean {
  return new SeededRng(seed).chance(0.25);
}
