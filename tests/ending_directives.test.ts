import { describe, expect, it } from "vitest";
import { loadTaxonomy } from "../gen/lib/loadConfig.js";
import { difficultyInstructions, endingDirective } from "../gen/lib/prompts.js";

describe("ending directives", () => {
  const taxonomy = loadTaxonomy();

  it("defines every outcome and every next_step in the taxonomy", () => {
    for (const outcome of taxonomy.outcomes) {
      expect(taxonomy.outcome_definitions[outcome], `outcome ${outcome}`).toBeTruthy();
    }
    for (const step of taxonomy.next_steps) {
      expect(taxonomy.next_step_definitions[step], `next_step ${step}`).toBeTruthy();
    }
  });

  it("can build a directive for every valid outcome and next_step combo", () => {
    for (const combos of Object.values(taxonomy.valid_combos)) {
      for (const combo of combos) {
        for (const step of combo.next_steps) {
          const lines = endingDirective(combo.outcome, step, taxonomy);
          expect(lines.length).toBe(3);
          expect(lines[0]).toContain(taxonomy.outcome_definitions[combo.outcome]);
          expect(lines[1]).toContain(taxonomy.next_step_definitions[step]);
        }
      }
    }
  });

  it("throws on an unknown label instead of silently dropping the lock", () => {
    expect(() => endingDirective("not_an_outcome", "none", taxonomy)).toThrow();
    expect(() => endingDirective("resolved", "not_a_step", taxonomy)).toThrow();
  });

  it("does not tell straightforward calls to end in resolution", () => {
    expect(difficultyInstructions("straightforward").toLowerCase()).not.toContain("resolution");
  });
});
