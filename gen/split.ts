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

  // Stratify templates by difficulty of first record
  const byDiff = new Map<string, string[]>();
  for (const tid of templateIds) {
    const diff = byTemplate.get(tid)![0]!.scenario.difficulty;
    const list = byDiff.get(diff) ?? [];
    list.push(tid);
    byDiff.set(diff, list);
  }

  const trainT = new Set<string>();
  const valT = new Set<string>();
  const testT = new Set<string>();

  // Target seen counts: 1440 + 180 + 180 = 1800
  const targets = {
    train: quotas.train,
    val: quotas.val,
    test_iid: quotas.test_iid,
  };

  let trainN = 0;
  let valN = 0;
  let testN = 0;

  for (const tids of byDiff.values()) {
    const shuffled = seededShuffle(tids, config.seed + 99);
    for (const tid of shuffled) {
      const n = byTemplate.get(tid)!.length;
      // Prefer filling train, then val, then test_iid
      if (trainN + n <= targets.train || (valN >= targets.val && testN >= targets.test_iid)) {
        if (trainN < targets.train) {
          trainT.add(tid);
          trainN += n;
          continue;
        }
      }
      if (valN + n <= targets.val || testN >= targets.test_iid) {
        if (valN < targets.val) {
          valT.add(tid);
          valN += n;
          continue;
        }
      }
      testT.add(tid);
      testN += n;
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

export function writeSftFiles(records: FullRecord[]): void {
  const taxonomy = loadTaxonomy();
  const system = [
    "You extract post-call labels from a clinic phone transcript.",
    "Return compact JSON with keys: intent, secondary_intents, summary, outcome, next_step, sentiment, disposition_code.",
    `intent enum: ${Object.keys(taxonomy.intents).join(", ")}`,
    `outcome enum: ${taxonomy.outcomes.join(", ")}`,
    `next_step enum: ${taxonomy.next_steps.join(", ")}`,
    `sentiment enum: ${taxonomy.sentiments.join(", ")}`,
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
    records.filter((r) => r.split === "train").map(toSft),
  );
  writeJsonl(
    rootJoin("data", "sft", "val.jsonl"),
    records.filter((r) => r.split === "val").map(toSft),
  );
}

export function dedupeAndSplit(records: FullRecord[]): FullRecord[] {
  const { kept, dropped } = dedupeByMinhash(records, 0.8);
  if (dropped.length) {
    console.log(`Dedupe dropped ${dropped.length} near-duplicates`);
  }
  return assignSplits(kept);
}
