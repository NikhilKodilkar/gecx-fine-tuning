import { describe, expect, it } from "vitest";
import { injectNoise } from "../gen/inject_noise.js";
import type { Turn } from "../gen/lib/types.js";

const baseTurns: Turn[] = [
  { speaker: "agent", text: "Maple Ridge Family Medicine, this is Dana. How can I help?" },
  { speaker: "patient", text: "Hi, I need to see Dr Patel this Friday for metformin refill." },
  { speaker: "agent", text: "Sure, Friday is fully booked. I can add you to the callback list." },
  { speaker: "patient", text: "Okay please call me when a slot opens with Dr Patel." },
  { speaker: "agent", text: "You are on the cancellation callback list. Anything else?" },
  { speaker: "patient", text: "That is all, thank you." },
];

const keyFacts = [
  "Patient requested Friday with Dr Patel",
  "Friday is fully booked",
  "Patient added to cancellation callback list",
  "Medication discussed was metformin",
];

function recoverable(originalEntities: string[], noisyText: string): boolean {
  const lower = noisyText.toLowerCase();
  for (const entity of originalEntities) {
    const e = entity.toLowerCase();
    // Recoverable if exact present OR known sound-alike fragments present
    if (lower.includes(e)) continue;
    if (e === "friday" && (lower.includes("fry day") || lower.includes("friday"))) continue;
    if (e === "metformin" && (lower.includes("met for men") || lower.includes("metformin"))) continue;
    if (e === "patel" && lower.includes("patel")) continue;
    // If entity totally missing and not sound-alike, fail
    if (!lower.includes(e)) {
      // allow mild name duplication misspell containing original stem
      const stem = e.slice(0, Math.min(4, e.length));
      if (stem && lower.includes(stem)) continue;
      return false;
    }
  }
  return true;
}

describe("noise injector", () => {
  it("leaves non-asr calls unchanged when light not forced", () => {
    const result = injectNoise({
      turns: baseTurns,
      difficulty: "straightforward",
      keyFacts,
      seed: 1,
      forceLightOnNonAsr: false,
    });
    expect(result.noise_level).toBe("none");
    expect(result.turns).toEqual(baseTurns);
  });

  it("applies heavy noise for asr_errors without destroying key entities", () => {
    const result = injectNoise({
      turns: baseTurns,
      difficulty: "asr_errors",
      keyFacts,
      seed: 42,
    });
    expect(result.noise_level).toBe("heavy");
    expect(result.noise_log.length).toBeGreaterThan(0);
    const blob = result.turns.map((t) => t.text).join(" ");
    expect(
      recoverable(["Friday", "Patel", "metformin", "callback"], blob),
    ).toBe(true);
  });

  it("never maps Friday to a different weekday", () => {
    for (let seed = 1; seed <= 30; seed += 1) {
      const result = injectNoise({
        turns: baseTurns,
        difficulty: "asr_errors",
        keyFacts,
        seed,
      });
      const blob = result.turns.map((t) => t.text).join(" ").toLowerCase();
      // If original Friday mention survives as Monday/Tuesday/etc exclusively, fail
      const hasFridayFamily =
        blob.includes("friday") || blob.includes("fry day");
      expect(hasFridayFamily).toBe(true);
      // Ensure we did not replace Friday with Monday in the patient request turn specifically
      for (const entry of result.noise_log) {
        if (entry.from.toLowerCase() === "friday") {
          expect(entry.to.toLowerCase()).not.toBe("monday");
          expect(entry.to.toLowerCase()).not.toBe("tuesday");
          expect(entry.to.toLowerCase()).not.toBe("wednesday");
          expect(entry.to.toLowerCase()).not.toBe("thursday");
        }
      }
    }
  });
});
