import { describe, expect, it } from "vitest";
import { dispositionCode, assertValidCombo } from "../gen/lib/disposition.js";
import { loadTaxonomy } from "../gen/lib/loadConfig.js";
import {
  buildAcceptedQuotaCells,
  countByCategory,
  countByDifficultyWithinCategory,
  sumCounts,
} from "../gen/lib/quotas.js";
import type { Outcome } from "../gen/lib/types.js";

describe("taxonomy validity", () => {
  const taxonomy = loadTaxonomy();

  it("has five intents with five sub-intents each and one held-out", () => {
    const intents = Object.keys(taxonomy.intents);
    expect(intents).toHaveLength(5);
    for (const [name, meta] of Object.entries(taxonomy.intents)) {
      expect(meta.sub_intents).toHaveLength(5);
      expect(meta.sub_intents).toContain(meta.held_out);
      expect(meta.prefix.length).toBeGreaterThan(0);
      expect(taxonomy.disposition_map[name]).toBe(meta.prefix);
    }
  });

  it("covers every sub_intent in valid_combos with non-empty outcomes", () => {
    for (const meta of Object.values(taxonomy.intents)) {
      for (const sub of meta.sub_intents) {
        const combos = taxonomy.valid_combos[sub];
        expect(combos, `missing combos for ${sub}`).toBeTruthy();
        expect(combos!.length).toBeGreaterThan(0);
        for (const combo of combos!) {
          expect(taxonomy.outcomes).toContain(combo.outcome);
          expect(combo.next_steps.length).toBeGreaterThan(0);
          for (const step of combo.next_steps) {
            expect(taxonomy.next_steps).toContain(step);
          }
        }
      }
    }
  });

  it("every sub_intent has at least one non-resolved outcome (incomplete_resolution)", () => {
    for (const meta of Object.values(taxonomy.intents)) {
      for (const sub of meta.sub_intents) {
        const combos = taxonomy.valid_combos[sub]!;
        const nonResolved = combos.filter((c) => c.outcome !== "resolved");
        expect(nonResolved.length, sub).toBeGreaterThan(0);
      }
    }
  });

  it("disposition codes follow PREFIX_OUTCOME", () => {
    const code = dispositionCode(
      taxonomy,
      "appointment_scheduling",
      "callback_needed",
    );
    expect(code).toBe("APPT_CALLBACK_NEEDED");
  });

  it("assertValidCombo rejects impossible pairs", () => {
    expect(() =>
      assertValidCombo(
        taxonomy,
        "cancel",
        "resolved",
        "submit_prior_auth" as never,
      ),
    ).toThrow();
  });

  it("assertValidCombo accepts listed pairs", () => {
    const combo = taxonomy.valid_combos.cancel![0]!;
    assertValidCombo(
      taxonomy,
      "cancel",
      combo.outcome as Outcome,
      combo.next_steps[0]!,
    );
  });
});

describe("quota math", () => {
  const taxonomy = loadTaxonomy();
  const cells = buildAcceptedQuotaCells(taxonomy);

  it("totals exactly 2000 accepted cells", () => {
    expect(sumCounts(cells)).toBe(2000);
  });

  it("has 400 per category", () => {
    const byCat = countByCategory(cells);
    for (const count of Object.values(byCat)) {
      expect(count).toBe(400);
    }
  });

  it("matches difficulty quotas per category", () => {
    const byDiff = countByDifficultyWithinCategory(cells);
    for (const [intent, diffs] of Object.entries(byDiff)) {
      for (const [difficulty, expected] of Object.entries(
        taxonomy.quotas.difficulty_per_category,
      )) {
        expect(
          diffs[difficulty as keyof typeof diffs],
          `${intent}/${difficulty}`,
        ).toBe(expected);
      }
    }
  });

  it("has exactly 40 held-out per category", () => {
    for (const [intent, meta] of Object.entries(taxonomy.intents)) {
      const held = cells
        .filter((c) => c.intent === intent && c.held_out)
        .reduce((a, c) => a + c.count, 0);
      expect(held, intent).toBe(40);
      const heldDiffSum = Object.values(
        taxonomy.quotas.difficulty_held_out,
      ).reduce((a, b) => a + b, 0);
      expect(heldDiffSum).toBe(40);
    }
  });

  it("split quotas sum to 2000", () => {
    const s = taxonomy.quotas.splits;
    expect(s.train + s.val + s.test_iid + s.test_novel).toBe(2000);
  });
});
