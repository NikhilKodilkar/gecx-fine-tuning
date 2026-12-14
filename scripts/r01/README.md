# R01 English review datasets — download & fine-tune prep

Lawyer clearance (2026-12-14): all 17 English R01 sets cleared for training.
Bitext Retail (synthetic) remains additionally cleared but is outside this numbered list.

## Layout

```
data/r01/
  raw/                 # downloaded shards (gitignored)
  intermediate/        # normalized JSONL for fine-tune prep (gitignored except tiny keepers)
  samples/             # small committed samples (≤50 rows each)
  manifests/           # per-dataset + aggregate manifests (committed)
scripts/r01/           # reproducible Python download / normalize / dedupe
```

## Intermediate record format (`ReviewFTRow`)

One JSON object per line:

| Field | Type | Notes |
|---|---|---|
| `id` | string | Stable `{dataset}:{source_id}` |
| `dataset_id` | int | R01 table # (1–17) |
| `dataset` | string | Short slug |
| `split` | string | `train` / `dev` / `test` / `sample` / `unlabeled` |
| `domain` | string | product / restaurant / hotel / app / local / games / movies / mixed |
| `text` | string | Review or review sentence |
| `rating` | number\|null | Star rating when present |
| `labels` | object\|null | Available labels (see below) |
| `source_ids` | object | Provenance keys used for dedupe |
| `lang` | string | Always `en` for retained rows |

### `labels` shapes

- **Polarity-only:** `{ "overall_sentiment": "positive"|"neutral"|"negative"|"mixed", "sentiment_score": float|null }`
- **ABSA aspects:** `{ "aspects": [ { "term"|"category", "sentiment", "opinion"? } ], "overall_sentiment"? }`
- Mapped loosely toward `ReviewAnalysisV1` category enums when source categories are known; otherwise keep source terms for later labeling/synth.

Unlabeled text rows keep `labels: null` for later labeling.

## Sampling plan (~0.6B instruct / `ReviewAnalysisV1`)

Disk budget target: **&lt; 8 GB** raw + intermediate (do not materialize 571M Amazon / 666M Google Local).

| Priority | Datasets | Cap |
|---|---|---|
| High — full labeled ABSA | #5 SemEval, #6 MAMS, #7 ASTE/ACOS/ASQP, #12 OpeNER, #13 M-ABSA EN | Full English portions |
| High — apparel / product | #3 Women's Clothing (full if obtainable), #2 Amazon 2023 product cats | ≤5k/category × ~4 mid-size cats |
| Medium | #9 app_reviews, #11 hotel 515k, #8 amazon_polarity (2018 proxy) | ≤10–20k each |
| Medium / games | #14 Steam UCSD | ≤5k streamed sample |
| Medium / local | #4 Google Local | ≤10k from one small state shard or clean subset |
| Low | #17 IMDB/SST | ≤5k (deprioritized movies) |
| Blocked | #1 merchant, #10 Play API, #15 Brand24/mms gated, #16 Steam Web API | Document Nikhil next step |

Seed: `4242` for all reservoir / random samples.

## Dedup

1. Exact `source_ids` collision within SemEval family / MAMS / ASTE (sentence text hash + known sentence ids).
2. Amazon year overlaps: prefer 2023 `parent_asin`+`user_id`+`timestamp` when present; drop polarity samples that collide on normalized text with Amazon 2023 sample.
3. Residual risk: paraphrases, cross-domain re-uploads (M-ABSA), Brand24 aggregates — document only.

## Commands

```bash
python scripts/r01/download_all.py
python scripts/r01/normalize.py
python scripts/r01/dedupe.py
python scripts/r01/write_manifest.py
```

Requires: `pip install datasets huggingface_hub pandas tqdm requests lxml`
