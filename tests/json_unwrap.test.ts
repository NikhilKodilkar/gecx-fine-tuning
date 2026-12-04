import { describe, expect, it } from "vitest";
import { extractAndUnwrapJson, unwrapJsonPayload } from "../gen/lib/llm.js";
import { parseBlindPrediction, parseFidelityResult } from "../gen/validate.js";
import { normalizeTurns } from "../gen/generate_calls.js";

describe("unwrapJsonPayload", () => {
  it("unwraps gpt-oss name/content wrappers", () => {
    const wrapped = {
      name: "json_object",
      content: {
        intent: "prescription_refill",
        outcome: "callback_needed",
        next_step: "submit_prior_auth",
        sentiment: "neutral",
      },
    };
    const out = unwrapJsonPayload(wrapped) as Record<string, string>;
    expect(out.intent).toBe("prescription_refill");
    expect(out.outcome).toBe("callback_needed");
  });

  it("unwraps stringified content", () => {
    const wrapped = {
      name: "json_object",
      content:
        '{"intent":"billing","outcome":"resolved","next_step":"none","sentiment":"neutral"}',
    };
    const out = unwrapJsonPayload(wrapped) as Record<string, string>;
    expect(out.intent).toBe("billing");
  });

  it("extractAndUnwrapJson handles wrapper text", () => {
    const text =
      '{"name":"json_object","content":{"intent":"referral","outcome":"escalated","next_step":"provider_review_required","sentiment":"negative"}}';
    const out = extractAndUnwrapJson(text) as Record<string, string>;
    expect(out.intent).toBe("referral");
  });
});

describe("parseBlindPrediction", () => {
  it("requires intent/outcome/next_step/sentiment", () => {
    expect(() =>
      parseBlindPrediction({ intent: "billing", outcome: "resolved" }),
    ).toThrow();
    const ok = parseBlindPrediction({
      intent: "billing",
      outcome: "resolved",
      next_step: "none",
      sentiment: "neutral",
    });
    expect(ok.next_step).toBe("none");
  });
});

describe("parseFidelityResult", () => {
  it("requires fidelity keys", () => {
    expect(() => parseFidelityResult({ outcome_happens: true })).toThrow();
    const ok = parseFidelityResult({
      key_facts: [{ fact: "a", covered: true }],
      outcome_happens: true,
      contradiction: false,
      real_pii: false,
      real_org: false,
      length_ok: true,
    });
    expect(ok.length_ok).toBe(true);
  });
});

describe("normalizeTurns", () => {
  it("requires exact turns schema", () => {
    expect(() => normalizeTurns([{ speaker: "agent", text: "hi" }])).toThrow();
    expect(() =>
      normalizeTurns({
        turns: [{ speaker: "agent", text: "hi" }],
        extra: 1,
      }),
    ).toThrow();
    const turns = normalizeTurns({
      turns: [
        { speaker: "agent", text: "Hello clinic" },
        { speaker: "patient", text: "Hi" },
        { speaker: "agent", text: "How can I help" },
        { speaker: "patient", text: "I need an appointment" },
      ],
    });
    expect(turns).toHaveLength(4);
  });
});