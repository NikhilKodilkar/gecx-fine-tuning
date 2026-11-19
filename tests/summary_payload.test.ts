import { describe, expect, it } from "vitest";
import { sampleScenarios } from "../gen/sample_scenarios.js";
import type { Turn } from "../gen/lib/types.js";
import { buildSummaryPayload, summaryWithinLength } from "../gen/write_summaries.js";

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

  it("keeps scenario entities available for exact naming", () => {
    const payload = buildSummaryPayload(record, turns);
    expect(payload.must_mention.clinic).toBe(record.scenario.constraints.clinic);
    expect(payload.key_facts).toEqual(record.scenario.key_facts);
  });
});
