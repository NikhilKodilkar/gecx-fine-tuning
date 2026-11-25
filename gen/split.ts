import { writeJsonl } from "./lib/jsonl.js";
import { loadConfig, loadTaxonomy } from "./lib/loadConfig.js";
import { dedupeByMinhash, seededShuffle } from "./lib/minhash.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, Split } from "./lib/types.js";

function heldOutSet(taxonomyReturn = loadTaxonomy()): Set<string> {
  const set = new Set<string>();
  for (const meta of Object.values(taxonomyReturn.intents)) {
    set.add(meta.held_out);
  }
  return set;
}

/**
 * Assign splits by template_id groups. Held-out sub_intents -> test_novel only.
 * Seen templates are partitioned into train/val/test_iid with no template overlap.
 */
export function assignSplits(records: FullRecord[]): FullRecord[] {
  const taxonomy = loadTaxonomy();
  const config = loadConfig();
  const held = heldOutSet(taxonomy);
  const quotas = taxonomy.quotas.splits;

  const novel: FullRecord[] = [];
  const seen: FullRecord[] = [];

  for (const row of records) {
    if (held.has(row.scenario.sub_intent)) {
      novel.push({ ...row, split: "test_novel" });
    } else {
      seen.push(row);
    }
  }

  // Group seen by template_id
  const byTemplate = new Map<string, FullRecord[]>();
  for (const row of seen) {
    const tid = row.meta.template_id;
    const list = byTemplate.get(tid) ?? [];
    list.push(row);
    byTemplate.set(tid, list);
  }

  const templateIds = seededShuffle(
    [...byTemplate.keys()],
    config.seed + 11,
  );

  // Stratify by intent|difficulty cell (of each template's first record). Every cell is split
  // across train, val, and test_iid in the same proportions as the quotas, so each split has the
  // same difficulty and intent mix. (The previous version filled train one difficulty at a time,
  // which pushed incomplete_resolution entirely into val and test_iid.)
  const splitTotal = quotas.train + quotas.val + quotas.test_iid;
  const shareVal = quotas.val / splitTotal;
  const shareTest = quotas.test_iid / splitTotal;

  const byCell = new Map<string, string[]>();
  for (const tid of templateIds) {
    const first = byTemplate.get(tid)![0]!;
    const cell = `${first.scenario.intent}|${first.scenario.difficulty}`;
    const list = byCell.get(cell) ?? [];
    list.push(tid);
    byCell.set(cell, list);
  }

  const trainT = new Set<string>();
  const valT = new Set<string>();
  const testT = new Set<string>();

  for (const tids of byCell.values()) {
    const shuffled = seededShuffle(tids, config.seed + 99);
    const cellSize = shuffled.reduce((sum, tid) => sum + byTemplate.get(tid)!.length, 0);
    const wantTest = cellSize * shareTest;
    const wantVal = cellSize * shareVal;
    let cellTest = 0;
    let cellVal = 0;
    for (const tid of shuffled) {
      const n = byTemplate.get(tid)!.length;
      if (cellTest < wantTest) {
        testT.add(tid);
        cellTest += n;
      } else if (cellVal < wantVal) {
        valT.add(tid);
        cellVal += n;
      } else {
        trainT.add(tid);
      }
    }
  }

  const out: FullRecord[] = [];

  for (const row of seen) {
    let split: Split = "train";
    const tid = row.meta.template_id;
    if (valT.has(tid)) split = "val";
    else if (testT.has(tid)) split = "test_iid";
    else split = "train";
    out.push({ ...row, split });
  }

  // Cap novel at 200 if oversampled leftovers exist
  const novelCapped = novel.slice(0, quotas.test_novel);
  out.push(...novelCapped);

  return out;
}

export function writeFinalSplits(records: FullRecord[]): void {
  const splits: Split[] = ["train", "val", "test_iid", "test_novel"];
  for (const split of splits) {
    const rows = records.filter((r) => r.split === split);
    writeJsonl(rootJoin("data", "final", `${split}.jsonl`), rows);
  }
}

/** Refuse quarantined rows so they cannot enter training by accident. */
export function assertNoQuarantine(records: FullRecord[], label: string): void {
  const bad = records.filter((r) => r.meta?.quarantine === true);
  if (bad.length) {
    throw new Error(
      `${label}: refusing to export ${bad.length} quarantined record(s) (e.g. ${bad[0]?.id})`,
    );
  }
}

export function writeSftFiles(records: FullRecord[]): void {
  const taxonomy = loadTaxonomy();
  const forSft = records.filter((r) => {
    if (r.meta?.quarantine === true) return false;
    const accepted = (r as FullRecord & { accepted?: boolean }).accepted;
    if (accepted === false) return false;
    return true;
  });
  assertNoQuarantine(forSft, "writeSftFiles");

  const system = [
    "You extract post-call labels from a clinic phone transcript.",
    "Return compact JSON with keys: intent, secondary_intents, summary, outcome, next_step, next_step_clear, sentiment, disposition_code.",
    `intent enum: ${Object.keys(taxonomy.intents).join(", ")}`,
    `outcome enum: ${taxonomy.outcomes.join(", ")}`,
    `next_step enum: ${taxonomy.next_steps.join(", ")}`,
    `sentiment enum: ${taxonomy.sentiments.join(", ")}`,
    "next_step_clear: true unless the agent explicitly leaves next-step ownership uncertain and makes no concrete commitment.",
  ].join("\n");

  const toSft = (row: FullRecord) => {
    const user = row.transcript
      .map((t) => `${t.speaker === "agent" ? "Agent" : "Patient"}: ${t.text}`)
      .join("\n");
    return {
      messages: [
        { role: "system", content: system },
        { role: "user", content: user },
        {
          role: "assistant",
          content: JSON.stringify(row.expected_output),
        },
      ],
    };
  };

  writeJsonl(
    rootJoin("data", "sft", "train.jsonl"),
    forSft.filter((r) => r.split === "train").map(toSft),
  );
  writeJsonl(
    rootJoin("data", "sft", "val.jsonl"),
    forSft.filter((r) => r.split === "val").map(toSft),
  );
}

export function dedupeAndSplit(records: FullRecord[]): FullRecord[] {
  const { kept, dropped } = dedupeByMinhash(records, 0.8);
  if (dropped.length) {
    console.log(`Dedupe dropped ${dropped.length} near-duplicates`);
  }
  return assignSplits(kept);
}
