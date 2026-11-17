import { describe, expect, it } from "vitest";
import { sampleScenarios } from "../gen/sample_scenarios.js";
import { loadTaxonomy } from "../gen/lib/loadConfig.js";
import { dispositionCode } from "../gen/lib/disposition.js";

describe("scenario sampler", () => {
  it("is deterministic for the same seed", () => {
    const a = sampleScenarios({ seed: 7, oversample: 0, limit: 30 });
    const b = sampleScenarios({ seed: 7, oversample: 0, limit: 30 });
    expect(a).toEqual(b);
  });

  it("produces valid label enums and 3-6 key facts", () => {
    const taxonomy = loadTaxonomy();
    const rows = sampleScenarios({ seed: 42, oversample: 0, limit: 50 });
    expect(rows.length).toBe(50);

    for (const row of rows) {
      expect(taxonomy.outcomes).toContain(row.scenario.outcome);
      expect(taxonomy.next_steps).toContain(row.scenario.required_next_step);
      expect(taxonomy.sentiments).toContain(row.scenario.caller_mood_end);
      expect(row.scenario.key_facts.length).toBeGreaterThanOrEqual(3);
      expect(row.scenario.key_facts.length).toBeLessThanOrEqual(6);
      expect(row.expected_output.disposition_code).toBe(
        dispositionCode(
          taxonomy,
          row.scenario.intent,
          row.scenario.outcome,
        ),
      );
      expect(row.expected_output.sentiment).toBe(row.scenario.caller_mood_end);

      if (row.scenario.difficulty === "incomplete_resolution") {
        expect(row.scenario.outcome).not.toBe("resolved");
      }
      if (row.scenario.difficulty === "ambiguous_next_step") {
        expect(row.scenario.required_next_step).toBe("clarify_with_patient");
      }
      if (row.scenario.difficulty === "multi_issue") {
        expect(row.scenario.secondary_intents.length).toBeGreaterThan(0);
      } else {
        expect(row.scenario.secondary_intents).toEqual([]);
      }
    }
  });

  it("uses about 80% patient callers", () => {
    const rows = sampleScenarios({ seed: 99, oversample: 0, limit: 200 });
    const patients = rows.filter((r) => r.scenario.caller_role === "patient");
    const ratio = patients.length / rows.length;
    expect(ratio).toBeGreaterThan(0.7);
    expect(ratio).toBeLessThan(0.9);
  });
});
