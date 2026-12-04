import type { Outcome, Taxonomy } from "./types.js";

export function dispositionCode(
  taxonomy: Taxonomy,
  intent: string,
  outcome: Outcome,
): string {
  const prefix = taxonomy.disposition_map[intent];
  if (!prefix) {
    throw new Error(`No disposition prefix for intent: ${intent}`);
  }
  return `${prefix}_${outcome.toUpperCase()}`;
}

export function assertValidCombo(
  taxonomy: Taxonomy,
  subIntent: string,
  outcome: Outcome,
  nextStep: string,
): void {
  const combos = taxonomy.valid_combos[subIntent];
  if (!combos) {
    throw new Error(`No valid_combos for sub_intent: ${subIntent}`);
  }
  const match = combos.find((c) => c.outcome === outcome);
  if (!match) {
    throw new Error(`Outcome ${outcome} not allowed for ${subIntent}`);
  }
  if (!match.next_steps.includes(nextStep)) {
    throw new Error(
      `next_step ${nextStep} not allowed for ${subIntent}/${outcome}`,
    );
  }
}
