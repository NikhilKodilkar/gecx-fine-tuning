import { describe, expect, it } from "vitest";
import { sampleScenarios } from "../gen/sample_scenarios.js";
import { sentimentsCompatible, scoreValidation } from "../gen/validate.js";
import { summaryCoversFacts } from "../gen/write_summaries.js";
import type { Scenario } from "../gen/lib/types.js";

describe("incomplete_resolution sampling", () => {
  it("prefers callback/patient_action over escalated for incomplete cells", () => {
    const rows = sampleScenarios({ seed: 7, oversample: 0, limit: 500 }).filter(
      (r) => r.scenario.difficulty === "incomplete_resolution",
    );
    expect(rows.length).toBeGreaterThan(20);
    const natural = rows.filter(
      (r) =>
        r.scenario.outcome === "callback_needed" ||
        r.scenario.outcome === "patient_action_required",
    );
    expect(natural.length / rows.length).toBeGreaterThan(0.7);
  });
});

describe("prior_auth outcome bias", () => {
  it("mostly samples callback_needed for prior_auth_needed", () => {
    const rows = sampleScenarios({ seed: 42, oversample: 0, limit: 400 }).filter(
      (r) =>
        r.scenario.sub_intent === "prior_auth_needed" &&
        r.scenario.difficulty !== "incomplete_resolution" &&
        r.scenario.difficulty !== "ambiguous_next_step",
    );
    expect(rows.length).toBeGreaterThan(5);
    const callbacks = rows.filter((r) => r.scenario.outcome === "callback_needed");
    const ratio = callbacks.length / rows.length;
    expect(ratio).toBeGreaterThan(0.7);
  });
});

describe("sentiment compatibility", () => {
  it("treats positive and neutral as compatible for cooperative calls", () => {
    expect(sentimentsCompatible("neutral", "positive", "straightforward")).toBe(
      true,
    );
    expect(sentimentsCompatible("positive", "neutral", "multi_issue")).toBe(
      true,
    );
    expect(sentimentsCompatible("negative", "positive", "straightforward")).toBe(
      false,
    );
  });

  it("allows negative/neutral soft match for incomplete_resolution", () => {
    expect(
      sentimentsCompatible("negative", "neutral", "incomplete_resolution"),
    ).toBe(true);
    expect(
      sentimentsCompatible("neutral", "negative", "incomplete_resolution"),
    ).toBe(true);
    expect(
      sentimentsCompatible("negative", "positive", "incomplete_resolution"),
    ).toBe(false);
  });

  it("does not hard-fail cooperative positive/neutral blind mismatch", () => {
    const scenario: Scenario = {
      intent: "prescription_refill",
      sub_intent: "prior_auth_needed",
      secondary_intents: [],
      difficulty: "straightforward",
      caller_role: "patient",
      caller_mood_start: "neutral",
      caller_mood_end: "neutral",
      outcome: "callback_needed",
      required_next_step: "submit_prior_auth",
      key_facts: ["a", "b", "c"],
      constraints: { target_turns: [8, 16], clinic: "Test Clinic" },
    };
    const result = scoreValidation({
      scenario,
      blind: {
        intent: "prescription_refill",
        outcome: "callback_needed",
        next_step: "submit_prior_auth",
        sentiment: "positive",
      },
      fidelity: {
        key_facts: [
          { fact: "a", covered: true },
          { fact: "b", covered: true },
          { fact: "c", covered: true },
        ],
        outcome_happens: true,
        contradiction: false,
        real_pii: false,
        real_org: false,
        length_ok: true,
      },
    });
    expect(result.blind_match).toBe(true);
    expect(result.accept).toBe(true);
    expect(result.reasons).toContain("soft:sentiment_compatible");
  });
});

describe("summary entity check", () => {
  it("passes when clinic and two constraint entities appear", () => {
    const ok = summaryCoversFacts(
      "Patient called Pinecrest Family Health about omeprazole with Dr. Tillman and Summit Care Insurance.",
      [
        "Refill of omeprazole requires prior authorization",
        "Payer on file is Summit Care Insurance",
        "Clinic is Pinecrest Family Health",
        "Provider is Dr. Tillman",
      ],
      {
        target_turns: [8, 16],
        clinic: "Pinecrest Family Health",
        provider: "Dr. Tillman",
        medication: "omeprazole",
        payer: "Summit Care Insurance",
      },
    );
    expect(ok).toBe(true);
  });

  it("fails when clinic is missing", () => {
    const ok = summaryCoversFacts(
      "Patient asked about omeprazole with Dr. Tillman.",
      ["Clinic is Pinecrest Family Health", "Provider is Dr. Tillman"],
      {
        target_turns: [8, 16],
        clinic: "Pinecrest Family Health",
        provider: "Dr. Tillman",
        medication: "omeprazole",
      },
    );
    expect(ok).toBe(false);
  });
});