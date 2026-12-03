# Flash few_shot+rules — status

**Date:** 2026-11-29

## Decision

**`few_shot+rules` is N/A — not a separate publication setting.**

Both intended rules are already present in `data/sft/system_prompt.txt`, which
`scripts/phase1_gemini_eval.py` loads on every Gemini call. An extra
`few_shot+rules` setting is therefore redundant with `few_shot`.

| Item | Value |
|---|---|
| Setting label | `few_shot+rules` |
| Status | **N/A / excluded (redundant)** |
| Included in significance SETTINGS | **No** |
| Included in cost/latency / intent-error tables | **No** |
| PUBLICATION_PACK.md | Aligned: **N/A / excluded** (not “RAN”) |

## Note on leftover artifacts

Partial/complete pred or score files under
`reports/pub/preds/` / `reports/pub/scores/` named
`*few_shot+rules*` (if any) are **not** publication baselines. Significance
regeneration excludes this setting entirely.
