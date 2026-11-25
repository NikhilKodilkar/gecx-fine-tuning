import fs from "node:fs";
import pLimit from "p-limit";
import { readJsonl, writeJsonl } from "./lib/jsonl.js";
import { loadConfig } from "./lib/loadConfig.js";
import { rootJoin } from "./lib/paths.js";
import type { FullRecord, Scenario } from "./lib/types.js";
import { writeSftFiles } from "./split.js";
import {
  blindLabel,
  scoreValidation,
  type BlindPrediction,
  type FidelityResult,
} from "./validate.js";

type RawAttempt = FullRecord & {
  accepted: boolean;
  rejection_reasons?: string[];
};

type RereadRow = {
  id: string;
  split: string;
  prompt_version: string;
  intent: string;
  sub_intent: string;
  difficulty: string;
  outcome: string;
  next_step: string;
  sentiment: string;
  stable: boolean;
  blind_match: boolean;
  reasons: string[];
  expected: {
    intent: string;
    outcome: string;
    next_step: string;
    sentiment: string;
  };
  reread: BlindPrediction;
  original_blind?: Record<string, unknown>;
};

/** Fidelity stub: this pass only re-checks blind labels on already-accepted rows. */
function passingFidelity(scenario: Scenario): FidelityResult {
  return {
    key_facts: scenario.key_facts.map((fact) => ({ fact, covered: true })),
    outcome_happens: true,
    contradiction: false,
    real_pii: false,
    real_org: false,
    length_ok: true,
  };
}

async function main(): Promise<void> {
  const config = loadConfig();
  const rawPath = rootJoin("data", "raw", "attempts.jsonl");
  const splitOf = new Map<string, string>();
  for (const split of ["train", "val", "test_iid", "test_novel"]) {
    for (const row of readJsonl<FullRecord>(`data/final/${split}.jsonl`)) {
      splitOf.set(row.id, split);
    }
  }

  const unique = new Map<string, RawAttempt>();
  for (const row of readJsonl<RawAttempt>(rawPath)) {
    if (row.accepted) unique.set(row.id, row);
  }
  const records = [...unique.values()];
  console.log(
    `[reblind] ${records.length} unique accepted; concurrency=${config.concurrency}`,
  );

  const reportsDir = rootJoin("reports");
  fs.mkdirSync(reportsDir, { recursive: true });
  const checkpointPath = rootJoin("reports", "blind_reread_partial.jsonl");

  const prior = fs.existsSync(checkpointPath)
    ? readJsonl<RereadRow>(checkpointPath)
    : [];
  const doneIds = new Set(prior.map((r) => r.id));
  const results: RereadRow[] = [...prior];
  let stableN = results.filter((r) => r.stable).length;
  let unstableN = results.length - stableN;
  const pending = records.filter((r) => !doneIds.has(r.id));
  console.log(
    `[reblind] resume: ${doneIds.size} already done, ${pending.length} remaining`,
  );

  const concurrency = Math.min(config.concurrency, 3);
  const limit = pLimit(concurrency);
  let done = doneIds.size;

  async function blindWithRetry(
    turns: RawAttempt["transcript"],
    id: string,
    attempts = 4,
  ): Promise<BlindPrediction> {
    let lastErr: unknown;
    for (let i = 1; i <= attempts; i += 1) {
      try {
        return await blindLabel(turns);
      } catch (err) {
        lastErr = err;
        const message = err instanceof Error ? err.message : String(err);
        const transient =
          message.includes("fetch failed") ||
          message.includes("Timeout") ||
          message.includes("429") ||
          message.includes("503") ||
          message.includes("502");
        console.error(`[reblind] retry ${i}/${attempts} ${id}: ${message.slice(0, 160)}`);
        if (!transient || i === attempts) break;
        await new Promise((resolve) => setTimeout(resolve, 1500 * i));
      }
    }
    throw lastErr instanceof Error ? lastErr : new Error(String(lastErr));
  }

  await Promise.all(
    pending.map((row) =>
      limit(async () => {
        const blind = await blindWithRetry(row.transcript, row.id);
        const expectedTargets = {
          intent: row.expected_output?.intent ?? row.scenario.intent,
          outcome: row.expected_output?.outcome ?? row.scenario.outcome,
          next_step: row.expected_output?.next_step ?? row.scenario.required_next_step,
          sentiment: row.expected_output?.sentiment ?? row.scenario.caller_mood_end,
        };
        const scored = scoreValidation({
          scenario: row.scenario,
          blind,
          fidelity: passingFidelity(row.scenario),
          expected: expectedTargets,
        });
        const stable = scored.blind_match;
        const entry: RereadRow = {
          id: row.id,
          split: splitOf.get(row.id) ?? row.split ?? "unassigned_held_out",
          prompt_version: row.meta.prompt_version,
          intent: row.scenario.intent,
          sub_intent: row.scenario.sub_intent,
          difficulty: row.scenario.difficulty,
          outcome: expectedTargets.outcome,
          next_step: expectedTargets.next_step,
          sentiment: expectedTargets.sentiment,
          stable,
          blind_match: scored.blind_match,
          reasons: scored.reasons.filter(
            (r) =>
              !r.startsWith("key_fact") &&
              r !== "outcome_not_realized" &&
              r !== "contradiction" &&
              r !== "real_pii" &&
              r !== "real_org" &&
              r !== "length",
          ),
          expected: expectedTargets,
          reread: blind,
          original_blind: row.meta.validation?.blind_prediction,
        };
        results.push(entry);
        if (stable) stableN += 1;
        else unstableN += 1;
        done += 1;
        if (done % 25 === 0 || done === records.length) {
          writeJsonl(checkpointPath, results);
          console.log(
            `[reblind] ${done}/${records.length} stable=${stableN} unstable=${unstableN}`,
          );
        }
      }),
    ),
  );

  writeJsonl(checkpointPath, results);
  results.sort((a, b) => a.id.localeCompare(b.id));
  const stableIds = new Set(results.filter((r) => r.stable).map((r) => r.id));
  const unstable = results.filter((r) => !r.stable);

  writeJsonl(rootJoin("reports", "blind_reread_results.jsonl"), results);

  const quarantineDir = rootJoin("data", "quarantine");
  fs.mkdirSync(quarantineDir, { recursive: true });
  writeJsonl(
    rootJoin("data", "quarantine", "blind_unstable.jsonl"),
    unstable,
  );
  fs.writeFileSync(
    rootJoin("data", "quarantine", "blind_unstable_ids.txt"),
    unstable.map((r) => r.id).join("\n") + (unstable.length ? "\n" : ""),
    "utf8",
  );

  // Rebuild SFT from final splits, excluding unstable IDs from train/val.
  const allFinal: FullRecord[] = [];
  for (const split of ["train", "val", "test_iid", "test_novel"] as const) {
    for (const row of readJsonl<FullRecord>(`data/final/${split}.jsonl`)) {
      allFinal.push(row);
    }
  }
  const sftSource = allFinal.map((row) => {
    if ((row.split === "train" || row.split === "val") && !stableIds.has(row.id)) {
      return { ...row, split: "pending" as const };
    }
    return row;
  });
  writeSftFiles(sftSource);

  const sftTrain = sftSource.filter((r) => r.split === "train").length;
  const sftVal = sftSource.filter((r) => r.split === "val").length;
  const byDiff: Record<string, { stable: number; unstable: number }> = {};
  const byReason: Record<string, number> = {};
  const byIntent: Record<string, { stable: number; unstable: number }> = {};
  for (const r of results) {
    byDiff[r.difficulty] ??= { stable: 0, unstable: 0 };
    byIntent[r.intent] ??= { stable: 0, unstable: 0 };
    if (r.stable) {
      byDiff[r.difficulty].stable += 1;
      byIntent[r.intent].stable += 1;
    } else {
      byDiff[r.difficulty].unstable += 1;
      byIntent[r.intent].unstable += 1;
      for (const reason of r.reasons) {
        if (reason.startsWith("soft:")) continue;
        byReason[reason] = (byReason[reason] ?? 0) + 1;
      }
    }
  }

  const md = [
    "# Blind re-read consensus (path 1)",
    "",
    `Date: ${new Date().toISOString()}`,
    `Validator: ${config.validator.model}`,
    `Accepted unique re-read: ${results.length}`,
    "",
    "## Summary",
    "",
    `| Status | Count | Share |`,
    `|---|---|---|`,
    `| Stable (2nd blind still matches labels) | ${stableN} | ${((stableN / results.length) * 100).toFixed(1)}% |`,
    `| Unstable (quarantined) | ${unstableN} | ${((unstableN / results.length) * 100).toFixed(1)}% |`,
    "",
    `SFT after quarantine: train=${sftTrain}, val=${sftVal} (unstable train/val rows excluded).`,
    "",
    "## By difficulty",
    "",
    "| Difficulty | Stable | Unstable | Unstable % |",
    "|---|---|---|---|",
    ...Object.keys(byDiff)
      .sort()
      .map((d) => {
        const x = byDiff[d]!;
        const tot = x.stable + x.unstable;
        return `| ${d} | ${x.stable} | ${x.unstable} | ${((x.unstable / tot) * 100).toFixed(1)}% |`;
      }),
    "",
    "## By intent",
    "",
    "| Intent | Stable | Unstable | Unstable % |",
    "|---|---|---|---|",
    ...Object.keys(byIntent)
      .sort()
      .map((d) => {
        const x = byIntent[d]!;
        const tot = x.stable + x.unstable;
        return `| ${d} | ${x.stable} | ${x.unstable} | ${((x.unstable / tot) * 100).toFixed(1)}% |`;
      }),
    "",
    "## Hard mismatch reasons (unstable only)",
    "",
    ...Object.entries(byReason)
      .sort((a, b) => b[1] - a[1])
      .map(([k, v]) => `- ${k}: ${v}`),
    "",
    "## Outputs",
    "",
    `- \`reports/blind_reread_results.jsonl\` — every ID with expected vs re-read`,
    `- \`data/quarantine/blind_unstable.jsonl\` — unstable rows only`,
    `- \`data/quarantine/blind_unstable_ids.txt\` — ID list`,
    `- \`data/sft/train.jsonl\` / \`val.jsonl\` — rebuilt without unstable train/val IDs`,
    "",
  ].join("\n");

  fs.writeFileSync(rootJoin("reports", "blind_reread_consensus.md"), md, "utf8");
  console.log(md);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
