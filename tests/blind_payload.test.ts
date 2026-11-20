import { describe, expect, it } from "vitest";
import { loadTaxonomy } from "../gen/lib/loadConfig.js";
import type { Turn } from "../gen/lib/types.js";
import { buildBlindPayload } from "../gen/validate.js";

describe("blind validator payload", () => {
  const taxonomy = loadTaxonomy();
  const turns: Turn[] = [
    { speaker: "agent", text: "Thanks for calling." },
    { speaker: "patient", text: "I need to book a visit." },
  ];

  it("includes a definition for every outcome and next_step", () => {
    const payload = buildBlindPayload(turns, taxonomy);
    for (const outcome of payload.enums.outcome) {
      expect(payload.definitions.outcome[outcome], `outcome ${outcome}`).toBeTruthy();
    }
    for (const step of payload.enums.next_step) {
      expect(payload.definitions.next_step[step], `next_step ${step}`).toBeTruthy();
    }
  });

  it("stays blind: only enums, definitions, transcript, and output keys", () => {
    const payload = buildBlindPayload(turns, taxonomy);
    expect(Object.keys(payload).sort()).toEqual(
      ["definitions", "enums", "required_output_keys", "transcript"].sort(),
    );
  });

  it("formats the transcript with speaker labels", () => {
    const payload = buildBlindPayload(turns, taxonomy);
    expect(payload.transcript).toBe("Agent: Thanks for calling.\nPatient: I need to book a visit.");
  });
});
