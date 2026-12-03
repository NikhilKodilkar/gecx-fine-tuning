# GECX Optimizer — local release pack

**Built:** 2026-11-29

Local-only bundle for paper reproduction. **Do not push public.**

## Contents

- `data/sft/` — train/val/test splits + system prompts (incl. `system_prompt_d8fix.txt`)
- `eval/` — scoring + Gemini frontier helpers
- `train/` — Unsloth / export scripts (no checkpoints)
- `scripts/` — eval runners used for Gemini / significance
- `reports/publication_pack/` — tables, significance, paper_facts, scores
- `models/` — adapter copy instructions + Q8_0 GGUF path/checksum

## Excluded on purpose

- `.env` and API keys
- Gemini/response caches
- CallCenterEN files
- Internal planning docs (`GECX Post-Call Fine-Tuning Plan.md`, `reports/pub/README.md`)

## Quick eval

```powershell
python eval/score.py --gold data/sft/test_iid.jsonl --pred preds.jsonl --split-name test_iid --stable reports/gecx_stable_v4_2.jsonl
```

Stable labels file is **not** bundled by default (large); copy from the source repo `reports/gecx_stable_v4_2.jsonl` if needed for C2-full.
