# Gemini Phase 1 model IDs

**What:** Record exact Gemini API model IDs for frontier baselines.  
**Headline:** Flagship = `gemini-3.7-flash` (JSON MIME); fast/cheap = `gemini-3.5-flash-lite`.  
**Caveat:** Chosen from live `models.list` + `reports/pub/gemini_model_probe.json` (2026-11-28). Pricing/aliases change — re-check before paper freeze.

## Chosen IDs (Phase 1 — final)

| Role | Model ID | Notes |
|---|---|---|
| Flagship | `gemini-3.7-flash` | Only strong candidate that returned **fully parseable JSON** in probe (~96s) with `responseMimeType=application/json` + thinking `LOW` |
| Fast / cheap | `gemini-3.5-flash-lite` | Smoke + probe PASS (~0.6–0.8s); plain text JSON OK (`json=False`) |

## Rejected for this run

| Model ID | Why not |
|---|---|
| `gemini-3.8-flash` | High demand (503), read timeouts, `MINIMAL` thinking unsupported; earlier HC-0083 smoke → `no_json_object` (~95s; likely thinking ate visible output / empty non-JSON) |
| `gemini-4-carbon` | Free-tier quota **0** on this key (`429` generate_content_free_tier) |
| `gemini-3.1-pro-preview` | Quota exceeded (`429`) |
| `gemini-2.5-pro` / `gemini-2.5-flash` | Deprecated for new users (`404`; API suggests 3.1-pro / 3.8-flash) |
| `gemini-3.5-flash` / `gemini-3.6-flash` | Returned partial JSON with `finishReason=MAX_TOKENS` at `maxOutputTokens=400` (thinking tokens shared) |

Sources checked:
- Live `GET /v1beta/models` (2026-11-28)
- `reports/pub/gemini_model_probe.json`
- https://ai.google.dev/gemini-api/docs/models

## Decode settings (identical contract vs local models)

- System prompt: `data/sft/system_prompt.txt`
- Label schema text: `data/sft/label_schema.json` appended to the user turn
- Greedy: `temperature=0.0`
- `maxOutputTokens` = **1024** (raised from plan’s 400 so visible JSON is not truncated when thinking shares the budget; API is thinkingLevel XOR thinkingBudget — we use `thinkingLevel` only)
- Thinking default: **off/minimal** → `MINIMAL` on flash-lite; `LOW` on `gemini-3.7-flash`
- Flagship zero/few-shot: also set `responseMimeType=application/json` (no `responseSchema` unless setting=`structured`)
- Structured: `responseMimeType` + Gemini-compatible `responseSchema` (strips `additionalProperties`)
- Cache: `reports/pub/cache/<model>/<split>/<id>__<setting>.json`
- Failed calls: kept as **invalid** rows (never dropped)
- **Evaluation only** — never use Gemini outputs for training, data selection, few-shot pools, or prompt/HP tuning

## Runner

```powershell
.\scripts\run_gemini_frontier.ps1 -Smoke
.\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-3.5-flash-lite -Setting zero_shot
.\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-3.7-flash -Setting zero_shot
.\scripts\run_phase1_gemini_all.ps1
```

Python entrypoint: `eval/frontier_gemini.py`  
Batch: `scripts/run_phase1_gemini_all.ps1`  
Report: `scripts/write_frontier_md.py` → `reports/pub/frontier.md`

## Env

Keys live in project-root `.env` only (`GEMINI_API_KEY` and `GOOGLE_API_KEY`). Never commit `.env`.

## Smoke / probe status (2026-11-28)

- Key present (masked in smoke artifacts only).
- `.gitignore`: `.env` and `reports/pub/cache/` ignored.
- `gemini-3.5-flash-lite` smoke: **PASS** (valid JSON).
- `gemini-3.7-flash` probe with JSON MIME + LOW: **PASS** (parse_ok, finish=STOP).
- `gemini-3.8-flash` one-example smoke: exited 0 process-wise but example **FAIL** `no_json_object` — do not use.
