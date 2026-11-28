# Gemini Phase 1 model IDs

**What:** Record exact Gemini API model IDs for frontier baselines.  
**Headline:** Flagship = `gemini-4-carbon`; fast/cheap = `gemini-3.5-flash-lite`.  
**Caveat:** IDs confirmed from Google AI docs (2026-11-28) and a smoke `models.list` / generateContent call; pricing and aliases can change — re-check before paper freeze.

## Chosen IDs (Phase 1)

| Role | Model ID | Notes |
|---|---|---|
| Flagship | `gemini-4-carbon` | Strongest Gemini 4 reasoning model (docs: "most capable / strongest reasoning") |
| Fast / cheap | `gemini-3.5-flash-lite` | Fastest / most cost-effective current Flash-Lite tier |

Sources checked:
- https://ai.google.dev/gemini-api/docs/models
- https://aistudio.google.com/docs/latest-model
- https://aistudio.google.com/docs/pricing

## Decode settings (identical contract vs local models)

- System prompt: `data/sft/system_prompt.txt`
- Label schema text: `data/sft/label_schema.json` appended to the user turn
- Greedy: `temperature=0.0` (where the API accepts it)
- `maxOutputTokens` / `max_new_tokens` = **400**
- Thinking default: **off/minimal** → API `thinkingLevel=LOW` on Gemini 4 (no MINIMAL), `MINIMAL` on Flash-Lite
- Cache: `reports/pub/cache/<model>/<split>/<id>__<setting>.json`
- Failed calls: kept as **invalid** rows (never dropped)
- **Evaluation only** — never use Gemini outputs for training, data selection, few-shot pools, or prompt/HP tuning

## Runner

```powershell
.\scripts\run_gemini_frontier.ps1 -Smoke
.\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-3.5-flash-lite -Setting zero_shot
.\scripts\run_gemini_frontier.ps1 -Split test_iid -Model gemini-4-carbon -Setting zero_shot
```

Python entrypoint: `eval/frontier_gemini.py`

## Env

Keys live in project-root `.env` only (`GEMINI_API_KEY` and `GOOGLE_API_KEY`). Never commit `.env`.

## Smoke status (2026-11-28)

- Key stored: yes (`.env`, masked `****mi0w`, length 39, exact match to provided value).
- `.gitignore`: `.env` and `reports/pub/cache/` ignored.
- API smoke: **failed** with `API_KEY_INVALID` on both `models.list` and `generateContent`.
- Action: create/rotate a valid Gemini API key in Google AI Studio, update `.env`, then run `.\scripts\run_gemini_frontier.ps1 -Smoke`.
- Full `test_iid` zero-shot not started (Phase 0 reports not complete yet; runner is ready).
