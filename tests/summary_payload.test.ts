import { describe, expect, it } from "vitest";
import { sampleScenarios } from "../gen/sample_scenarios.js";
import type { Turn } from "../gen/lib/types.js";
import {
  buildSummaryPayload,
  summaryCoversFacts,
  summaryStatesDate,
  summaryWithinLength,
} from "../gen/write_summaries.js";

describe("date of birth coverage", () => {
  const clinic = "Riverstone Family Practice";
  const facts = [
    "Patient requested a new referral to neurology",
    "Clinic is Riverstone Family Practice",
    "Caller date of birth on file is 1974-10-28",
  ];
  const constraints = { target_turns: [10, 20] as [number, number], clinic };

  it("passes when the summary states the DOB in ISO or spelled-out form", () => {
    expect(summaryStatesDate("Caller born 1974-10-28.", "1974-10-28")).toBe(true);
    expect(summaryStatesDate("DOB October 28, 1974 confirmed.", "1974-10-28")).toBe(true);
    expect(summaryStatesDate("DOB 10/28/1974 confirmed.", "1974-10-28")).toBe(true);
  });

  it("fails when the summary omits the DOB key fact", () => {
    const summary =
      "Marcus Hale called Riverstone Family Practice requesting a neurology referral from Dr. Kirlin. The agent reviewed the request and it was left open who would call back.";
    expect(summaryCoversFacts(summary, facts, constraints)).toBe(false);
  });

  it("fails when the summary states a different DOB", () => {
    expect(summaryStatesDate("Born 1974-10-18 per chart.", "1974-10-28")).toBe(false);
  });

  it("passes when the summary includes the DOB and the other entities", () => {
    const summary =
      "Marcus Hale, DOB October 28, 1974, called Riverstone Family Practice requesting a neurology referral from Dr. Kirlin. The agent said Dr. Kirlin must review it.";
    expect(summaryCoversFacts(summary, facts, constraints)).toBe(true);
  });
});

describe("summary length", () => {
  it("accepts summaries within the word limit and rejects longer ones", () => {
    expect(summaryWithinLength("one two three")).toBe(true);
    expect(summaryWithinLength("word ".repeat(76))).toBe(false);
    expect(summaryWithinLength("   ")).toBe(false);
  });
});

describe("summary payload", () => {
  const record = sampleScenarios({ seed: 42, oversample: 0, limit: 5 })[0];
  const turns: Turn[] = [
    { speaker: "agent", text: "Thanks for calling. How can I help?" },
    { speaker: "patient", text: "I need to move my refill. Is Dr. Smith the prescriber?" },
    { speaker: "agent", text: "Yes, Dr. Smith's office handles that." },
  ];

  it("includes the transcript verbatim", () => {
    const payload = buildSummaryPayload(record, turns);
    expect(payload.transcript).toEqual(turns);
  });

  it("lists only the speakers who appear in the transcript as participants", () => {
    const payload = buildSummaryPayload(record, turns);
    expect(payload.participants).toEqual(["agent", "patient"]);

    const agentOnly = buildSummaryPayload(record, [turns[0]]);
    expect(agentOnly.participants).toEqual(["agent"]);
  });

  it("keeps key_facts for spelling help but does not pass constraints to pad from", () => {
    const payload = buildSummaryPayload(record, turns);
    expect(payload.key_facts).toEqual(record.scenario.key_facts);
    expect("constraints" in payload).toBe(false);
    expect("must_mention" in payload).toBe(false);
  });
});
