# R01 download status — fine-tune prep inventory

Last updated: 2026-12-14 (Asia/Calcutta)

**Lawyer clearance:** All 17 English R01 sets cleared for training (2026-12-14). Bitext Retail remains additionally cleared (synthetic; not in this numbered list).

**Repo branch:** `cursor/r01-english-review-datasets-bf67` in `gecx-fine-tuning`  
**Scripts:** `scripts/r01/`  
**Data root:** `data/r01/` (raw + intermediate gitignored; manifests + samples committed)

**Sampling seed:** `4242`  
**Intermediate format:** `ReviewFTRow` — see `scripts/r01/README.md`  
**Fine-tune-ready file (local):** `data/r01/intermediate/r01_finetune_ready.jsonl`

## Summary

| Metric | Count |
|---|---|
| Datasets downloaded (full small sets) | 5 (#3, #5, #6, #7, #12, #13) — six if counting #3 |
| Datasets sampled (managed shards) | 7 (#2, #4, #8, #9, #11, #14, #17) |
| Blocked / needs Nikhil | 4 (#1, #10, #15, #16) |
| Rows after normalize (pre-dedupe) | 169,166 |
| Rows after dedupe (**fine-tune ready**) | **140,517** |
| ABSA-partial labels | 23,758 |
| Polarity-only labels | 85,854 |
| Unlabeled text | 30,905 |

Disk used for `data/r01/`: ~310 MB (well under multi-GB budget; no 571M Amazon / 666M Google Local materialization).

## Inventory (all 17)

| # | Dataset | Status | Method | Local path | Raw → retained | License / source URL | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Merchant exports | **blocked** | First-party export | — | 0 → 0 | Merchant DPA | Nikhil: signed DPA + Judge.me/Yotpo/Bazaarvoice/store CSV/JSON → `data/r01/raw/01_merchant/` |
| 2 | Amazon Reviews 2023 | **sampled** | HF raw JSONL HTTP stream (5 mid-size cats) | `data/r01/raw/02_amazon_2023/` | ~568k lines streamed → **20,000** | https://amazon-reviews-2023.github.io/ | All_Beauty, Gift_Cards, Digital_Music, Health_and_Personal_Care, Handmade_Products; early-stop reservoir |
| 3 | Women's Clothing Reviews | **downloaded** | HF `saattrupdan/womens-clothing-ecommerce-reviews` | `data/r01/raw/03_womens_clothing/reviews.jsonl` | **22,641** → 22,641 | Kaggle nicapotato (uploader CC0 claim) | Full obtainable mirror |
| 4 | Google Local 2021 | **sampled** | UCSD Alaska shard `review-Alaska_10.json.gz` | `data/r01/raw/04_google_local/alaska_sample.jsonl` | 521,515 → **10,000** | https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/ | Local/services domain |
| 5 | SemEval ABSA EN | **downloaded** | GitHub `kmayutrisna/SemEval-Dataset` | `data/r01/raw/05_semeval/` | **16,958** → 16,958 | https://alt.qcri.org/semeval2014/task4/ | 2014–2016 laptop/restaurant (+2015 hotel test) |
| 6 | MAMS | **downloaded** | GitHub `siat-nlp/MAMS-for-ABSA` | `data/r01/raw/06_mams/` | **9,246** → 9,246 | https://github.com/siat-nlp/MAMS-for-ABSA | ATSA+ACSA train/val/test |
| 7 | ASTE / ACOS / ASQP | **downloaded** | GitHub triplet + NUSTM/ACOS + IsakZhang/ABSA-QUAD | `data/r01/raw/07_aste_acos_asqp/` | **16,053** → 16,053 | https://github.com/xuuuluuu/SemEval-Triplet-data | Heavy SemEval overlap (deduped) |
| 8 | Amazon 2018 / polarity | **sampled** | HF `fancyzhx/amazon_polarity` (proxy; no 233M dump) | `data/r01/raw/08_amazon_2018_polarity/` | 450k streamed → **15,000** | https://huggingface.co/datasets/fancyzhx/amazon_polarity | Overlap risk vs #2 |
| 9 | App reviews | **sampled** | HF `sealuzh/app_reviews` | `data/r01/raw/09_app_reviews/` | ~288k → **12,000** | https://huggingface.co/datasets/sealuzh/app_reviews | Android app domains |
| 10 | Google Play Developer API | **blocked** | First-party API | — | 0 → 0 | Play Developer API | Nikhil: enable API + service account JSON → `.env` `GOOGLE_PLAY_SERVICE_ACCOUNT_JSON` + package list |
| 11 | 515K Hotel Reviews | **sampled** | HF `Ez4Real/515K_Hotel_Reviews` | `data/r01/raw/11_hotel_515k/` | 500k → **20,000** | Kaggle jiashenliu/515k-hotel-reviews-data-in-europe | Mirror lacks original pos/neg columns (text kept unlabeled) |
| 12 | OpeNER EN | **downloaded** | GitHub SemEval-2022 structured sentiment | `data/r01/raw/12_opener_en/` | **2,492** → 2,492 | https://github.com/jerbarnes/semeval22_structured_sentiment | Hotel opinions |
| 13 | M-ABSA EN | **downloaded** | HF `Multilingual-NLP/M-ABSA` `*/en/*.txt` | `data/r01/raw/13_mabsa_en/` | **14,776** → 14,776 | https://huggingface.co/datasets/Multilingual-NLP/M-ABSA | 7 domains; SemEval overlap risk |
| 14 | Steam UCSD | **sampled** | `australian_user_reviews.json.gz` (not full 7.8M) | `data/r01/raw/14_steam_ucsd/` | 49,441 → **5,000** | https://mcauleylab.ucsd.edu/public_datasets/data/steam/ | Games only |
| 15 | Brand24 MMS EN | **blocked** | HF `Brand24/mms` gated | — | 0 → 0 | https://huggingface.co/datasets/Brand24/mms | Nikhil: HF login → Agree access → `HF_TOKEN` → re-run download |
| 16 | Steam Web API live | **blocked** | Live API | — | 0 → 0 | https://steamcommunity.com/dev | Nikhil: API key only if live freshness needed; prefer #14 for offline FT |
| 17 | IMDB / SST | **sampled** | HF `stanfordnlp/imdb` | `data/r01/raw/17_imdb/` | 25k → **5,000** | Maas 2011 | **Low priority** (movies) |

## Dedup

- Exact `source_ids` collisions and global `text_hash` (normalized whitespace/case).
- ABSA family (#5/#6/#7/#12/#13): prefer SemEval → MAMS → ASTE/ACOS/ASQP → OpeNER → M-ABSA.
- Amazon family (#2/#8): drop polarity rows colliding with 2023 sample text.
- Dropped: ~28.6k (source_id 14,493; absa_family_text 13,817; text_hash 301; amazon_family_text 38).
- **Residual risk:** paraphrases; translated/lightly edited M-ABSA; hotel mirror mashups; Brand24 not yet present.

## Credentials still needed from Nikhil

1. **#1** — Merchant DPA + export files.  
2. **#10** — Play Console service account JSON + app package names.  
3. **#15** — Hugging Face account access to `Brand24/mms` + `HF_TOKEN`.  
4. **#16** — Optional `STEAM_WEB_API_KEY` (only if live pulls required).

No secrets were fabricated; blocked sets remain empty.

## Reproduce

```bash
pip install datasets huggingface_hub pandas tqdm requests lxml
python scripts/r01/download_all.py
python scripts/r01/normalize.py
python scripts/r01/dedupe.py
python scripts/r01/write_manifest.py
```

## Next for fine-tune (out of scope here)

Map/synthesize unlabeled + polarity rows toward full `ReviewAnalysisV1` (`overall_sentiment`, `sentiment_score`, `aspects[1–4]`, `primary_issue`, `severity`, `actionable`) before Qwen3-0.6B SFT.
