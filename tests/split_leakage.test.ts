import { describe, expect, it } from "vitest";
import { loadTaxonomy } from "../gen/lib/loadConfig.js";
import { assignSplits } from "../gen/split.js";
import type { FullRecord } from "../gen/lib/types.js";

function fakeRecord(
  id: string,
  templateId: string,
  subIntent: string,
  intent: string,
  difficulty: FullRecord["scenario"]["difficulty"],
): FullRecord {
  return {
    id,
    split: "pending",
    scenario: {
      intent,
      sub_intent: subIntent,
      secondary_intents: [],
      difficulty,
      caller_role: "patient",
      caller_mood_start: "neutral",
      caller_mood_end: "neutral",
      outcome: "resolved",
      required_next_step: "none",
      key_facts: ["a", "b", "c"],
      constraints: { target_turns: [8, 16], clinic: "Test Clinic" },
    },
    transcript_clean: [{ speaker: "agent", text: `hello ${id}` }],
    transcript: [{ speaker: "agent", text: `hello ${id}` }],
    expected_output: {
      intent,
      secondary_intents: [],
      summary: "summary",
      outcome: "resolved",
      next_step: "none",
      sentiment: "neutral",
      disposition_code: "APPT_RESOLVED",
    },
    meta: {
      template_id: templateId,
      seed: 1,
      generator_model: "g",
      validator_model: "v",
      prompt_version: "gen-v1",
      noise_level: "none",
      validation: { blind_match: true, fidelity_pass: true, attempts: 1 },
    },
  };
}

describe("split leakage", () => {
  it("keeps held-out sub_intents only in test_novel", () => {
    const taxonomy = loadTaxonomy();
    const rows: FullRecord[] = [];
    let n = 1;
    for (const [intent, meta] of Object.entries(taxonomy.intents)) {
      rows.push(
        fakeRecord(
          `HC-${n++}`,
          `${intent}-held-1`,
          meta.held_out,
          intent,
          "straightforward",
        ),
      );
      rows.push(
        fakeRecord(
          `HC-${n++}`,
          `${intent}-seen-1`,
          meta.sub_intents.find((s) => s !== meta.held_out)!,
          intent,
          "straightforward",
        ),
      );
    }

    const split = assignSplits(rows);
    const held = new Set(
      Object.values(taxonomy.intents).map((m) => m.held_out),
    );

    for (const row of split) {
      if (held.has(row.scenario.sub_intent)) {
        expect(row.split).toBe("test_novel");
      } else {
        expect(row.split).not.toBe("test_novel");
      }
    }

    const trainVal = split.filter((r) => r.split === "train" || r.split === "val");
    for (const row of trainVal) {
      expect(held.has(row.scenario.sub_intent)).toBe(false);
    }
  });

  it("never places the same template_id in two splits", () => {
    const rows: FullRecord[] = [];
    for (let i = 0; i < 40; i += 1) {
      const tid = `appt-new-${String(Math.floor(i / 2)).padStart(3, "0")}`;
      rows.push(
        fakeRecord(
          `HC-${1000 + i}`,
          tid,
          "new_appointment",
          "appointment_scheduling",
          i % 2 === 0 ? "straightforward" : "multi_issue",
        ),
      );
    }
    const split = assignSplits(rows);
    const map = new Map<string, Set<string>>();
    for (const row of split) {
      if (row.split === "test_novel") continue;
      const set = map.get(row.meta.template_id) ?? new Set();
      set.add(row.split);
      map.set(row.meta.template_id, set);
    }
    for (const [tid, splits] of map) {
      expect(splits.size, tid).toBe(1);
    }
  });
});
