# BOTTOM_LINE — canonical shareable summary

This file supersedes earlier informal summaries of the GECX Q8_0 result. Use the corrected claim below when sharing.

## Fixes vs earlier informal summaries

1. Scope: matches Gemini Flash, Flash-Lite and Pro on **outcome and next step** for familiar call types (at $0.06 per 1,000 calls vs $0.92 Flash-Lite / $15.49 Pro).
2. Biggest lever was the data: cleaning the labels raised next-step accuracy from 48% to 92% with the same model and recipe.
3. Apparent intent lead over Gemini on held-out calls came from an incomplete prompt rule about prior authorisation, not from the model — that claim is withdrawn (correcting the rule took Gemini Flash from 56% to 95% on those 86 calls).
4. Flash d8fix novel matrix + significance refresh are done; novel intent now matches Flash (withdrawn claim confirmed). Still open: Pro zero_shot d8fix on test_novel after quota (~11 OK cached), then refresh significance once more.

## Corrected claim (verbatim)

> A LoRA fine-tune of Qwen3.5-4B (seed 4242, shipped as Q8_0) matches Gemini Flash, Flash-Lite and Pro on outcome and next step for familiar call types, at $0.06 per 1,000 calls on one consumer GPU, versus $0.92 for Flash-Lite and $15.49 for Pro. The biggest lever was the data: cleaning the labels raised next-step accuracy from 48% to 92% with the same model and recipe. On call types held out from training, it scores 92% next step, 98% outcome and 97% intent, with zero invalid JSON across all 389 test calls. An apparent intent lead over Gemini on held-out calls came from an incomplete prompt rule about prior authorisation, not from the model. Correcting that one rule took Gemini Flash from 56% to 95% on those 86 calls, so that claim is withdrawn. All data is synthetic. Flash d8fix novel matrix + significance refresh are done; novel intent now matches Flash (withdrawn claim confirmed). Still open: Pro zero_shot d8fix on test_novel after quota (~11 OK cached), then refresh significance once more. Pack: reports/pub/publication_pack/.
