import type { Difficulty, Taxonomy } from "./types.js";

export type QuotaCell = {
  intent: string;
  sub_intent: string;
  difficulty: Difficulty;
  held_out: boolean;
  count: number;
};

/**
 * Exact cell counts for the accepted dataset (2,000), before oversample.
 * Seen sub-intents share the non-held-out difficulty mass evenly (with remainders).
 */
export function buildAcceptedQuotaCells(taxonomy: Taxonomy): QuotaCell[] {
  const cells: QuotaCell[] = [];
  const difficulties = taxonomy.difficulties;

  for (const [intent, meta] of Object.entries(taxonomy.intents)) {
    const heldOut = meta.held_out;
    const seen = meta.sub_intents.filter((s) => s !== heldOut);

    // Held-out: 40 total with difficulty_held_out
    for (const difficulty of difficulties) {
      const count = taxonomy.quotas.difficulty_held_out[difficulty];
      cells.push({
        intent,
        sub_intent: heldOut,
        difficulty,
        held_out: true,
        count,
      });
    }

    // Seen: 360 total. Per difficulty, subtract held-out share from category difficulty quota.
    for (const difficulty of difficulties) {
      const categoryDiff = taxonomy.quotas.difficulty_per_category[difficulty];
      const heldDiff = taxonomy.quotas.difficulty_held_out[difficulty];
      const seenBudget = categoryDiff - heldDiff;
      const base = Math.floor(seenBudget / seen.length);
      let remainder = seenBudget - base * seen.length;

      for (const sub of seen) {
        const extra = remainder > 0 ? 1 : 0;
        if (remainder > 0) remainder -= 1;
        cells.push({
          intent,
          sub_intent: sub,
          difficulty,
          held_out: false,
          count: base + extra,
        });
      }
    }
  }

  return cells;
}

export function oversampleCells(
  cells: QuotaCell[],
  oversample: number,
): QuotaCell[] {
  return cells.map((cell) => ({
    ...cell,
    count: Math.ceil(cell.count * (1 + oversample)),
  }));
}

export function sumCounts(cells: QuotaCell[]): number {
  return cells.reduce((acc, c) => acc + c.count, 0);
}

export function countByCategory(cells: QuotaCell[]): Record<string, number> {
  const out: Record<string, number> = {};
  for (const cell of cells) {
    out[cell.intent] = (out[cell.intent] ?? 0) + cell.count;
  }
  return out;
}

export function countByDifficultyWithinCategory(
  cells: QuotaCell[],
): Record<string, Record<Difficulty, number>> {
  const out: Record<string, Record<string, number>> = {};
  for (const cell of cells) {
    if (!out[cell.intent]) {
      out[cell.intent] = {
        straightforward: 0,
        multi_issue: 0,
        incomplete_resolution: 0,
        frustrated_caller: 0,
        asr_errors: 0,
        ambiguous_next_step: 0,
      };
    }
    out[cell.intent]![cell.difficulty] += cell.count;
  }
  return out as Record<string, Record<Difficulty, number>>;
}
