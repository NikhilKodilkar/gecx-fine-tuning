# Significance: Q8_0 / 3-seed v4 vs Gemini

**Method:** paired bootstrap n=10000, seed=20261129; McNemar exact on per-call correctness; Holm within field×split across Gemini settings. Δ = (Q8 or seed) − Gemini. Invalid JSON / failed calls count as wrong. Macro-F1 uses **gold labels only** (pred-only OOV classes excluded from the mean).

**Verdict rules (accuracy, Holm-gated, symmetric):** **beats** = Δ>0, CI excludes 0, Holm p<0.05; **worse** = Δ<0, CI excludes 0, Holm p<0.05; **matches** = |Δ|≤0.03 and CI includes 0; else **inconclusive**.

## Summary

test_novel primary Gemini rows use **corrected D8** (`data/sft/system_prompt_d8fix.txt`, settings `*_d8fix`). test_iid uses original `system_prompt.txt` (Q8 training prompt). Original-D8 novel results are in the appendix.

1. **next_step:** test_iid/next_step: beats gemini-3.7-flash/zero_shot_thinking_default; test_novel/next_step: beats gemini-3.7-flash/few_shot_d8fix.
2. **outcome:** test_iid/outcome: beats gemini-3.7-flash/zero_shot_thinking_default; test_novel/outcome: matches Gemini settings (no significant beat).
3. Q8_0 preds present for both splits. Invalid JSON counted as wrong. Pro-tier (`gemini-3.1-pro-preview`) included for test_iid (original D8); test_novel Pro d8fix **missing or incomplete** (Tier-1 quota / 429) — `gemini_pro_tier_status.md`.

## Q8_0 vs Gemini — test_iid

| Field | Gemini setting | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |
|---|---|---|---|---|---|
| intent | gemini-3.5-flash-lite/zero_shot | +0.0380 [+0.0109, +0.0652] | +0.0335 [+0.0108, +0.0632] | 0.0156 / 0.1250 | inconclusive |
| intent | gemini-3.5-flash-lite/few_shot | +0.0163 [+0.0000, +0.0380] | +0.0193 [+0.0000, +0.0438] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.5-flash-lite/structured | +0.0163 [+0.0000, +0.0380] | +0.0193 [+0.0000, +0.0438] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0163 [+0.0000, +0.0380] | +0.0193 [+0.0000, +0.0438] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.7-flash/zero_shot | +0.0163 [+0.0000, +0.0380] | +0.0193 [+0.0000, +0.0438] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.7-flash/few_shot | +0.0054 [+0.0000, +0.0163] | +0.0064 [+0.0000, +0.0215] | 1.0000 / 1.0000 | matches |
| intent | gemini-3.7-flash/structured | +0.0054 [+0.0000, +0.0163] | +0.0064 [+0.0000, +0.0215] | 1.0000 / 1.0000 | matches |
| intent | gemini-3.7-flash/zero_shot_thinking_default | +0.2011 [+0.1467, +0.2609] | +0.1298 [+0.0897, +0.1798] | 1.46e-11 / 1.31e-10 | beats |
| intent | gemini-3.1-pro-preview/zero_shot | +0.0163 [+0.0000, +0.0380] | +0.0193 [+0.0000, +0.0438] | 0.2500 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/zero_shot | +0.0217 [-0.0054, +0.0543] | +0.0483 [-0.0035, +0.2010] | 0.2891 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/few_shot | -0.0054 [-0.0272, +0.0109] | +0.0226 [-0.0160, +0.1880] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/structured | +0.0054 [-0.0109, +0.0272] | +0.0311 [-0.0057, +0.1979] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0000 [-0.0163, +0.0163] | +0.0282 [-0.0069, +0.1955] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/zero_shot | +0.0054 [-0.0217, +0.0326] | +0.1300 [-0.0061, +0.2373] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/few_shot | -0.0054 [-0.0272, +0.0163] | +0.0252 [-0.0165, +0.1871] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/structured | -0.0109 [-0.0380, +0.0163] | +0.0196 [-0.0238, +0.1802] | 0.6875 / 1.0000 | matches |
| outcome | gemini-3.7-flash/zero_shot_thinking_default | +0.1739 [+0.1141, +0.2337] | +0.1655 [+0.0472, +0.2660] | 1.94e-08 / 1.75e-07 | beats |
| outcome | gemini-3.1-pro-preview/zero_shot | -0.0054 [-0.0326, +0.0163] | +0.0339 [-0.0152, +0.1112] | 1.0000 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/zero_shot | +0.0380 [-0.0163, +0.0978] | +0.0384 [-0.0516, +0.1279] | 0.2649 / 1.0000 | inconclusive |
| next_step | gemini-3.5-flash-lite/few_shot | +0.0109 [-0.0435, +0.0652] | +0.0517 [-0.0308, +0.1263] | 0.8450 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/structured | +0.0217 [-0.0326, +0.0761] | +0.0417 [-0.0530, +0.1469] | 0.5716 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0163 [-0.0380, +0.0707] | +0.0284 [-0.0631, +0.1152] | 0.7011 / 1.0000 | matches |
| next_step | gemini-3.7-flash/zero_shot | +0.0272 [-0.0217, +0.0815] | +0.0811 [+0.0026, +0.1657] | 0.4244 / 1.0000 | matches |
| next_step | gemini-3.7-flash/few_shot | +0.0543 [+0.0000, +0.1087] | +0.1395 [+0.0609, +0.2332] | 0.0872 / 0.6973 | inconclusive |
| next_step | gemini-3.7-flash/structured | +0.0217 [-0.0272, +0.0761] | +0.0678 [-0.0099, +0.1425] | 0.5413 / 1.0000 | matches |
| next_step | gemini-3.7-flash/zero_shot_thinking_default | +0.1793 [+0.1141, +0.2446] | +0.1378 [+0.0647, +0.2343] | 5.42e-07 / 4.88e-06 | beats |
| next_step | gemini-3.1-pro-preview/zero_shot | -0.0109 [-0.0543, +0.0326] | +0.0051 [-0.0817, +0.0941] | 0.8145 / 1.0000 | matches |
| sentiment | gemini-3.5-flash-lite/zero_shot | +0.1250 [+0.0489, +0.2065] | +0.1196 [+0.0450, +0.1987] | 0.0038 / 0.0303 | beats |
| sentiment | gemini-3.5-flash-lite/few_shot | +0.0924 [+0.0163, +0.1685] | +0.0851 [+0.0136, +0.1572] | 0.0300 / 0.1501 | inconclusive |
| sentiment | gemini-3.5-flash-lite/structured | +0.0870 [+0.0109, +0.1685] | +0.0848 [+0.0112, +0.1605] | 0.0479 / 0.1501 | inconclusive |
| sentiment | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.1033 [+0.0272, +0.1793] | +0.1046 [+0.0304, +0.1807] | 0.0163 / 0.1144 | inconclusive |
| sentiment | gemini-3.7-flash/zero_shot | +0.1033 [+0.0217, +0.1848] | +0.0958 [+0.0246, +0.1677] | 0.0183 / 0.1144 | inconclusive |
| sentiment | gemini-3.7-flash/few_shot | +0.0978 [+0.0163, +0.1793] | +0.0881 [+0.0135, +0.1626] | 0.0328 / 0.1501 | inconclusive |
| sentiment | gemini-3.7-flash/structured | +0.0924 [+0.0109, +0.1685] | +0.0890 [+0.0170, +0.1615] | 0.0331 / 0.1501 | inconclusive |
| sentiment | gemini-3.7-flash/zero_shot_thinking_default | +0.2120 [+0.1250, +0.2989] | +0.1597 [+0.0798, +0.2424] | 1.30e-05 / 0.0001 | beats |
| sentiment | gemini-3.1-pro-preview/zero_shot | +0.0924 [+0.0163, +0.1685] | +0.0809 [+0.0085, +0.1529] | 0.0300 / 0.1501 | inconclusive |
| disposition_code | gemini-3.5-flash-lite/zero_shot | +0.0380 [+0.0054, +0.0761] | +0.0412 [+0.0071, +0.1019] | 0.0654 / 0.5234 | inconclusive |
| disposition_code | gemini-3.5-flash-lite/few_shot | +0.0109 [-0.0163, +0.0380] | +0.0269 [-0.0034, +0.0831] | 0.6875 / 1.0000 | matches |
| disposition_code | gemini-3.5-flash-lite/structured | +0.0217 [+0.0000, +0.0489] | +0.0330 [+0.0051, +0.0886] | 0.2188 / 1.0000 | matches |
| disposition_code | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0163 [-0.0054, +0.0435] | +0.0308 [+0.0034, +0.0859] | 0.3750 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/zero_shot | +0.0217 [-0.0109, +0.0543] | +0.0987 [+0.0103, +0.1480] | 0.3438 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/few_shot | +0.0000 [-0.0272, +0.0272] | +0.0303 [-0.0152, +0.0767] | 1.0000 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/structured | -0.0054 [-0.0326, +0.0217] | +0.0073 [-0.0230, +0.0605] | 1.0000 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/zero_shot_thinking_default | +0.1793 [+0.1196, +0.2391] | +0.1699 [+0.0829, +0.2369] | 1.02e-08 / 9.22e-08 | beats |
| disposition_code | gemini-3.1-pro-preview/zero_shot | +0.0109 [-0.0163, +0.0380] | +0.0171 [-0.0091, +0.0503] | 0.7266 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/zero_shot | +0.0500 [-0.0056, +0.1056] | +0.0493 [-0.0388, +0.1407] | 0.1221 / 0.8545 | inconclusive |
| next_step (clear) | gemini-3.5-flash-lite/few_shot | +0.0222 [-0.0333, +0.0778] | +0.0608 [-0.0192, +0.1359] | 0.5413 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/structured | +0.0389 [-0.0167, +0.0944] | +0.0560 [-0.0373, +0.1663] | 0.2295 / 1.0000 | inconclusive |
| next_step (clear) | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0278 [-0.0278, +0.0833] | +0.0388 [-0.0518, +0.1276] | 0.4244 / 1.0000 | matches |
| next_step (clear) | gemini-3.7-flash/zero_shot | +0.0389 [-0.0111, +0.0944] | +0.0897 [+0.0132, +0.1768] | 0.2100 / 1.0000 | inconclusive |
| next_step (clear) | gemini-3.7-flash/few_shot | +0.0667 [+0.0111, +0.1222] | +0.1483 [+0.0724, +0.2424] | 0.0290 / 0.2317 | inconclusive |
| next_step (clear) | gemini-3.7-flash/structured | +0.0333 [-0.0167, +0.0833] | +0.0766 [+0.0021, +0.1524] | 0.2863 / 1.0000 | inconclusive |
| next_step (clear) | gemini-3.7-flash/zero_shot_thinking_default | +0.1778 [+0.1111, +0.2444] | +0.1434 [+0.0708, +0.2458] | 9.43e-07 / 8.49e-06 | beats |
| next_step (clear) | gemini-3.1-pro-preview/zero_shot | -0.0056 [-0.0500, +0.0389] | +0.0087 [-0.0778, +0.1000] | 1.0000 / 1.0000 | matches |

## Q8_0 vs Gemini — test_novel

| Field | Gemini setting | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |
|---|---|---|---|---|---|
| intent | gemini-3.5-flash-lite/zero_shot_d8fix | -0.0146 [-0.0341, +0.0000] | -0.0139 [-0.0315, +0.0000] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.5-flash-lite/few_shot_d8fix | -0.0098 [-0.0293, +0.0098] | -0.0092 [-0.0284, +0.0091] | 0.6250 / 1.0000 | matches |
| intent | gemini-3.5-flash-lite/structured_d8fix | -0.0146 [-0.0341, +0.0000] | -0.0139 [-0.0315, +0.0000] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.7-flash/zero_shot_d8fix | -0.0146 [-0.0341, +0.0000] | -0.0139 [-0.0315, +0.0000] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.7-flash/few_shot_d8fix | -0.0146 [-0.0341, +0.0000] | -0.0139 [-0.0315, +0.0000] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.7-flash/structured_d8fix | -0.0146 [-0.0341, +0.0000] | -0.0139 [-0.0315, +0.0000] | 0.2500 / 1.0000 | matches |
| intent | gemini-3.1-pro-preview/zero_shot_d8fix | — | — | — | missing (Gemini preds missing) |
| outcome | gemini-3.5-flash-lite/zero_shot_d8fix | +0.0049 [-0.0195, +0.0293] | +0.0106 [-0.0102, +0.0355] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/few_shot_d8fix | +0.0049 [-0.0195, +0.0293] | +0.0207 [-0.0096, +0.0665] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/structured_d8fix | +0.0195 [+0.0000, +0.0439] | +0.0334 [+0.0026, +0.0800] | 0.2188 / 1.0000 | matches |
| outcome | gemini-3.7-flash/zero_shot_d8fix | +0.0000 [-0.0244, +0.0244] | +0.0001 [-0.0200, +0.0203] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/few_shot_d8fix | +0.0049 [-0.0195, +0.0293] | +0.0054 [-0.0126, +0.0254] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/structured_d8fix | +0.0146 [-0.0146, +0.0439] | +0.0275 [-0.0035, +0.0717] | 0.5078 / 1.0000 | matches |
| outcome | gemini-3.1-pro-preview/zero_shot_d8fix | — | — | — | missing (Gemini preds missing) |
| next_step | gemini-3.5-flash-lite/zero_shot_d8fix | +0.0244 [-0.0244, +0.0732] | +0.0811 [-0.0272, +0.1851] | 0.4244 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/few_shot_d8fix | +0.0195 [-0.0244, +0.0683] | +0.0778 [-0.0130, +0.1689] | 0.5413 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/structured_d8fix | +0.0049 [-0.0390, +0.0488] | +0.0925 [-0.0025, +0.1711] | 1.0000 / 1.0000 | matches |
| next_step | gemini-3.7-flash/zero_shot_d8fix | +0.0341 [-0.0195, +0.0878] | +0.0167 [-0.0853, +0.1423] | 0.2962 / 1.0000 | inconclusive |
| next_step | gemini-3.7-flash/few_shot_d8fix | +0.0976 [+0.0341, +0.1610] | +0.1445 [-0.0263, +0.2563] | 0.0055 / 0.0331 | beats |
| next_step | gemini-3.7-flash/structured_d8fix | +0.0390 [-0.0146, +0.0927] | +0.0209 [-0.0809, +0.1473] | 0.2295 / 1.0000 | inconclusive |
| next_step | gemini-3.1-pro-preview/zero_shot_d8fix | — | — | — | missing (Gemini preds missing) |
| sentiment | gemini-3.5-flash-lite/zero_shot_d8fix | +0.1073 [+0.0439, +0.1707] | +0.1009 [+0.0410, +0.1618] | 0.0021 / 0.0063 | beats |
| sentiment | gemini-3.5-flash-lite/few_shot_d8fix | +0.0829 [+0.0244, +0.1415] | +0.0867 [+0.0276, +0.1455] | 0.0115 / 0.0115 | beats |
| sentiment | gemini-3.5-flash-lite/structured_d8fix | +0.0927 [+0.0341, +0.1512] | +0.0908 [+0.0340, +0.1480] | 0.0043 / 0.0086 | beats |
| sentiment | gemini-3.7-flash/zero_shot_d8fix | +0.1317 [+0.0634, +0.2000] | +0.1359 [+0.0705, +0.2007] | 0.0005 / 0.0023 | beats |
| sentiment | gemini-3.7-flash/few_shot_d8fix | +0.1268 [+0.0537, +0.2000] | +0.1321 [+0.0650, +0.1988] | 0.0009 / 0.0034 | beats |
| sentiment | gemini-3.7-flash/structured_d8fix | +0.1463 [+0.0780, +0.2146] | +0.1497 [+0.0857, +0.2132] | 5.21e-05 / 0.0003 | beats |
| sentiment | gemini-3.1-pro-preview/zero_shot_d8fix | — | — | — | missing (Gemini preds missing) |
| disposition_code | gemini-3.5-flash-lite/zero_shot_d8fix | -0.0098 [-0.0390, +0.0195] | -0.0027 [-0.0461, +0.0438] | 0.7539 / 1.0000 | matches |
| disposition_code | gemini-3.5-flash-lite/few_shot_d8fix | -0.0049 [-0.0390, +0.0244] | +0.0064 [-0.0487, +0.0405] | 1.0000 / 1.0000 | matches |
| disposition_code | gemini-3.5-flash-lite/structured_d8fix | +0.0049 [-0.0244, +0.0341] | +0.0157 [-0.0240, +0.0655] | 1.0000 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/zero_shot_d8fix | -0.0098 [-0.0390, +0.0195] | -0.0204 [-0.0611, +0.0141] | 0.7266 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/few_shot_d8fix | -0.0098 [-0.0390, +0.0195] | -0.0124 [-0.0513, +0.0225] | 0.7539 / 1.0000 | matches |
| disposition_code | gemini-3.7-flash/structured_d8fix | +0.0000 [-0.0341, +0.0341] | +0.0252 [-0.0356, +0.0728] | 1.0000 / 1.0000 | matches |
| disposition_code | gemini-3.1-pro-preview/zero_shot_d8fix | — | — | — | missing (Gemini preds missing) |
| next_step (clear) | gemini-3.5-flash-lite/zero_shot_d8fix | +0.0244 [-0.0244, +0.0732] | +0.0811 [-0.0272, +0.1851] | 0.4244 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/few_shot_d8fix | +0.0195 [-0.0244, +0.0683] | +0.0778 [-0.0130, +0.1689] | 0.5413 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/structured_d8fix | +0.0049 [-0.0390, +0.0488] | +0.0925 [-0.0025, +0.1711] | 1.0000 / 1.0000 | matches |
| next_step (clear) | gemini-3.7-flash/zero_shot_d8fix | +0.0341 [-0.0195, +0.0878] | +0.0167 [-0.0853, +0.1423] | 0.2962 / 1.0000 | inconclusive |
| next_step (clear) | gemini-3.7-flash/few_shot_d8fix | +0.0976 [+0.0341, +0.1610] | +0.1445 [-0.0263, +0.2563] | 0.0055 / 0.0331 | beats |
| next_step (clear) | gemini-3.7-flash/structured_d8fix | +0.0390 [-0.0146, +0.0927] | +0.0209 [-0.0809, +0.1473] | 0.2295 / 1.0000 | inconclusive |
| next_step (clear) | gemini-3.1-pro-preview/zero_shot_d8fix | — | — | — | missing (Gemini preds missing) |

## Appendix — original D8 wording (test_novel)

These rows use the **original** `system_prompt.txt` D8 (`Prior authorization for a medication → intent insurance`). Primary test_novel tables above use corrected D8 (`*_d8fix`).

## Q8_0 vs Gemini — test_novel (original D8 wording)

| Field | Gemini setting | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |
|---|---|---|---|---|---|
| intent | gemini-3.5-flash-lite/zero_shot | +0.2098 [+0.1463, +0.2732] | +0.2546 [+0.2201, +0.2891] | 2.42e-10 / 1.69e-09 | beats |
| intent | gemini-3.5-flash-lite/few_shot | +0.1902 [+0.1317, +0.2488] | +0.2403 [+0.2092, +0.2694] | 8.65e-10 / 5.19e-09 | beats |
| intent | gemini-3.5-flash-lite/structured | +0.1854 [+0.1268, +0.2439] | +0.2382 [+0.2065, +0.2683] | 5.10e-09 / 2.04e-08 | beats |
| intent | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.1902 [+0.1317, +0.2537] | +0.2424 [+0.2099, +0.2734] | 2.78e-09 / 1.39e-08 | beats |
| intent | gemini-3.7-flash/zero_shot | +0.1756 [+0.1171, +0.2341] | +0.2191 [+0.1784, +0.2563] | 1.71e-08 / 5.12e-08 | beats |
| intent | gemini-3.7-flash/few_shot | +0.1512 [+0.0976, +0.2049] | +0.1725 [+0.1271, +0.2179] | 1.23e-07 / 2.47e-07 | beats |
| intent | gemini-3.7-flash/structured | +0.1561 [+0.1024, +0.2146] | +0.1836 [+0.1373, +0.2277] | 1.86e-07 / 2.47e-07 | beats |
| intent | gemini-3.7-flash/zero_shot_thinking_default | +0.4293 [+0.3610, +0.4976] | +0.3549 [+0.3095, +0.4022] | 1.73e-24 / 1.38e-23 | beats |
| intent | gemini-3.1-pro-preview/zero_shot | — | — | — | missing |
| outcome | gemini-3.5-flash-lite/zero_shot | +0.0293 [+0.0049, +0.0585] | +0.0332 [+0.0054, +0.0764] | 0.0703 / 0.4922 | inconclusive |
| outcome | gemini-3.5-flash-lite/few_shot | +0.0146 [-0.0098, +0.0390] | +0.0163 [-0.0037, +0.0402] | 0.4531 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/structured | +0.0146 [-0.0146, +0.0439] | +0.0406 [-0.0029, +0.0989] | 0.5078 / 1.0000 | matches |
| outcome | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0146 [-0.0049, +0.0390] | +0.0168 [-0.0011, +0.0404] | 0.3750 / 1.0000 | matches |
| outcome | gemini-3.7-flash/zero_shot | +0.0049 [-0.0146, +0.0293] | +0.0054 [-0.0097, +0.0239] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/few_shot | +0.0000 [-0.0195, +0.0195] | -0.0000 [-0.0128, +0.0127] | 1.0000 / 1.0000 | matches |
| outcome | gemini-3.7-flash/structured | +0.0146 [-0.0098, +0.0390] | +0.0156 [-0.0036, +0.0397] | 0.4531 / 1.0000 | matches |
| outcome | gemini-3.7-flash/zero_shot_thinking_default | +0.3317 [+0.2683, +0.3951] | +0.1509 [+0.1034, +0.2154] | 1.20e-19 / 9.62e-19 | beats |
| outcome | gemini-3.1-pro-preview/zero_shot | — | — | — | missing |
| next_step | gemini-3.5-flash-lite/zero_shot | +0.0098 [-0.0390, +0.0585] | +0.0437 [-0.0571, +0.1581] | 0.8450 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/few_shot | -0.0098 [-0.0537, +0.0341] | +0.0471 [-0.0585, +0.1751] | 0.8318 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/structured | +0.0000 [-0.0439, +0.0439] | +0.0575 [-0.0368, +0.1575] | 1.0000 / 1.0000 | matches |
| next_step | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0098 [-0.0341, +0.0537] | +0.0340 [-0.0595, +0.1414] | 0.8318 / 1.0000 | matches |
| next_step | gemini-3.7-flash/zero_shot | +0.0488 [-0.0098, +0.1073] | +0.1095 [-0.0556, +0.2187] | 0.1325 / 0.7950 | inconclusive |
| next_step | gemini-3.7-flash/few_shot | +0.1024 [+0.0390, +0.1659] | +0.1326 [-0.0289, +0.2423] | 0.0031 / 0.0216 | beats |
| next_step | gemini-3.7-flash/structured | +0.0439 [-0.0098, +0.0976] | +0.1290 [-0.0405, +0.2399] | 0.1755 / 0.8773 | inconclusive |
| next_step | gemini-3.7-flash/zero_shot_thinking_default | +0.3073 [+0.2341, +0.3805] | +0.2357 [+0.0768, +0.3388] | 9.69e-14 / 7.75e-13 | beats |
| next_step | gemini-3.1-pro-preview/zero_shot | — | — | — | missing |
| sentiment | gemini-3.5-flash-lite/zero_shot | +0.1561 [+0.0878, +0.2244] | +0.1446 [+0.0822, +0.2077] | 1.40e-05 / 9.81e-05 | beats |
| sentiment | gemini-3.5-flash-lite/few_shot | +0.0829 [+0.0195, +0.1415] | +0.0906 [+0.0298, +0.1495] | 0.0137 / 0.0274 | beats |
| sentiment | gemini-3.5-flash-lite/structured | +0.0780 [+0.0146, +0.1366] | +0.0769 [+0.0173, +0.1337] | 0.0195 / 0.0274 | beats |
| sentiment | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.1366 [+0.0732, +0.2000] | +0.1294 [+0.0696, +0.1899] | 9.02e-05 / 0.0005 | beats |
| sentiment | gemini-3.7-flash/zero_shot | +0.1317 [+0.0585, +0.2049] | +0.1341 [+0.0666, +0.1990] | 0.0006 / 0.0029 | beats |
| sentiment | gemini-3.7-flash/few_shot | +0.1171 [+0.0488, +0.1854] | +0.1222 [+0.0555, +0.1860] | 0.0018 / 0.0055 | beats |
| sentiment | gemini-3.7-flash/structured | +0.1268 [+0.0585, +0.1951] | +0.1344 [+0.0687, +0.1990] | 0.0007 / 0.0029 | beats |
| sentiment | gemini-3.7-flash/zero_shot_thinking_default | +0.3512 [+0.2780, +0.4244] | +0.2619 [+0.1933, +0.3323] | 4.54e-17 / 3.63e-16 | beats |
| sentiment | gemini-3.1-pro-preview/zero_shot | — | — | — | missing |
| disposition_code | gemini-3.5-flash-lite/zero_shot | +0.2195 [+0.1561, +0.2829] | +0.2365 [+0.1612, +0.2879] | 7.05e-11 / 4.89e-10 | beats |
| disposition_code | gemini-3.5-flash-lite/few_shot | +0.2098 [+0.1512, +0.2732] | +0.2330 [+0.1593, +0.2788] | 6.98e-11 / 4.89e-10 | beats |
| disposition_code | gemini-3.5-flash-lite/structured | +0.2049 [+0.1415, +0.2683] | +0.2362 [+0.1594, +0.2902] | 1.28e-09 / 5.14e-09 | beats |
| disposition_code | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.2049 [+0.1463, +0.2683] | +0.2329 [+0.1573, +0.2842] | 4.46e-10 / 2.23e-09 | beats |
| disposition_code | gemini-3.7-flash/zero_shot | +0.1805 [+0.1220, +0.2439] | +0.1888 [+0.1109, +0.2321] | 2.46e-08 / 7.37e-08 | beats |
| disposition_code | gemini-3.7-flash/few_shot | +0.1512 [+0.0976, +0.2098] | +0.1690 [+0.0916, +0.2087] | 3.35e-07 / 3.35e-07 | beats |
| disposition_code | gemini-3.7-flash/structured | +0.1659 [+0.1073, +0.2244] | +0.1711 [+0.0958, +0.2195] | 1.41e-07 / 2.81e-07 | beats |
| disposition_code | gemini-3.7-flash/zero_shot_thinking_default | +0.4146 [+0.3415, +0.4878] | +0.2839 [+0.2133, +0.3451] | 1.02e-22 / 8.12e-22 | beats |
| disposition_code | gemini-3.1-pro-preview/zero_shot | — | — | — | missing |
| next_step (clear) | gemini-3.5-flash-lite/zero_shot | +0.0098 [-0.0390, +0.0585] | +0.0437 [-0.0571, +0.1581] | 0.8450 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/few_shot | -0.0098 [-0.0537, +0.0341] | +0.0471 [-0.0585, +0.1751] | 0.8318 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/structured | +0.0000 [-0.0439, +0.0439] | +0.0575 [-0.0368, +0.1575] | 1.0000 / 1.0000 | matches |
| next_step (clear) | gemini-3.5-flash-lite/zero_shot_thinking_default | +0.0098 [-0.0341, +0.0537] | +0.0340 [-0.0595, +0.1414] | 0.8318 / 1.0000 | matches |
| next_step (clear) | gemini-3.7-flash/zero_shot | +0.0488 [-0.0098, +0.1073] | +0.1095 [-0.0556, +0.2187] | 0.1325 / 0.7950 | inconclusive |
| next_step (clear) | gemini-3.7-flash/few_shot | +0.1024 [+0.0390, +0.1659] | +0.1326 [-0.0289, +0.2423] | 0.0031 / 0.0216 | beats |
| next_step (clear) | gemini-3.7-flash/structured | +0.0439 [-0.0098, +0.0976] | +0.1290 [-0.0405, +0.2399] | 0.1755 / 0.8773 | inconclusive |
| next_step (clear) | gemini-3.7-flash/zero_shot_thinking_default | +0.3073 [+0.2341, +0.3805] | +0.2357 [+0.0768, +0.3388] | 9.69e-14 / 7.75e-13 | beats |
| next_step (clear) | gemini-3.1-pro-preview/zero_shot | — | — | — | missing |

## 3-seed v4 vs best Gemini (per field)

Best Gemini = highest accuracy on that field/split among **primary** settings (test_iid: original prompt × zero_shot/few_shot/structured/thinking_default; test_novel: d8fix × zero_shot/few_shot/structured).

### test_iid

| Field | Seed | Best Gemini | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |
|---|---:|---|---|---|---|---|
| intent | 3407 | gemini-3.7-flash/few_shot | +0.0109 [+0.0000, +0.0272] | +0.0127 [+0.0000, +0.0336] | 0.5000 / 1.0000 | matches |
| intent | 4242 | gemini-3.7-flash/few_shot | +0.0054 [+0.0000, +0.0163] | +0.0064 [+0.0000, +0.0215] | 1.0000 / 1.0000 | matches |
| intent | 7777 | gemini-3.7-flash/few_shot | +0.0109 [+0.0000, +0.0272] | +0.0127 [+0.0000, +0.0336] | 0.5000 / 1.0000 | matches |
| outcome | 3407 | gemini-3.7-flash/structured | -0.0054 [-0.0326, +0.0217] | +0.0240 [-0.0206, +0.1825] | 1.0000 / 1.0000 | matches |
| outcome | 4242 | gemini-3.7-flash/structured | -0.0109 [-0.0380, +0.0163] | +0.0196 [-0.0238, +0.1802] | 0.6875 / 1.0000 | matches |
| outcome | 7777 | gemini-3.7-flash/structured | -0.0163 [-0.0489, +0.0163] | -0.0025 [-0.0915, +0.1136] | 0.5078 / 1.0000 | matches |
| next_step | 3407 | gemini-3.1-pro-preview/zero_shot | +0.0000 [-0.0326, +0.0326] | -0.0124 [-0.0631, +0.0625] | 1.0000 / 1.0000 | matches |
| next_step | 4242 | gemini-3.1-pro-preview/zero_shot | -0.0163 [-0.0598, +0.0272] | +0.0002 [-0.0881, +0.0883] | 0.6476 / 1.0000 | matches |
| next_step | 7777 | gemini-3.1-pro-preview/zero_shot | +0.0217 [-0.0217, +0.0652] | +0.0319 [-0.0587, +0.1270] | 0.4545 / 1.0000 | matches |
| sentiment | 3407 | gemini-3.5-flash-lite/structured | +0.0870 [+0.0163, +0.1576] | +0.0889 [+0.0228, +0.1571] | 0.0226 / 0.0679 | inconclusive |
| sentiment | 4242 | gemini-3.5-flash-lite/structured | +0.0870 [+0.0109, +0.1630] | +0.0826 [+0.0111, +0.1555] | 0.0440 / 0.0679 | inconclusive |
| sentiment | 7777 | gemini-3.5-flash-lite/structured | +0.0870 [+0.0163, +0.1576] | +0.0882 [+0.0207, +0.1567] | 0.0259 / 0.0679 | inconclusive |
| disposition_code | 3407 | gemini-3.7-flash/structured | +0.0054 [-0.0272, +0.0380] | +0.0183 [-0.0150, +0.0748] | 1.0000 / 1.0000 | matches |
| disposition_code | 4242 | gemini-3.7-flash/structured | -0.0054 [-0.0326, +0.0217] | +0.0073 [-0.0230, +0.0605] | 1.0000 / 1.0000 | matches |
| disposition_code | 7777 | gemini-3.7-flash/structured | -0.0054 [-0.0435, +0.0272] | +0.0095 [-0.0285, +0.0667] | 1.0000 / 1.0000 | matches |
| next_step (clear) | 3407 | gemini-3.1-pro-preview/zero_shot | +0.0000 [-0.0333, +0.0333] | -0.0147 [-0.0660, +0.0608] | 1.0000 / 1.0000 | matches |
| next_step (clear) | 4242 | gemini-3.1-pro-preview/zero_shot | -0.0111 [-0.0556, +0.0333] | +0.0033 [-0.0863, +0.0946] | 0.8145 / 1.0000 | matches |
| next_step (clear) | 7777 | gemini-3.1-pro-preview/zero_shot | +0.0222 [-0.0222, +0.0667] | +0.0318 [-0.0597, +0.1277] | 0.4545 / 1.0000 | matches |

### test_novel

| Field | Seed | Best Gemini | Δacc [95% CI] | ΔF1 [95% CI] | McNemar p (raw / Holm) | Verdict |
|---|---:|---|---|---|---|---|
| intent | 3407 | gemini-3.5-flash-lite/structured_d8fix | -0.0488 [-0.0780, -0.0195] | -0.0469 [-0.0770, -0.0208] | 0.0020 / 0.0059 | worse |
| intent | 4242 | gemini-3.5-flash-lite/structured_d8fix | -0.0195 [-0.0390, -0.0049] | -0.0185 [-0.0384, -0.0044] | 0.1250 / 0.2500 | inconclusive |
| intent | 7777 | gemini-3.5-flash-lite/structured_d8fix | -0.0098 [-0.0244, +0.0000] | -0.0092 [-0.0238, +0.0000] | 0.5000 / 0.5000 | matches |
| outcome | 3407 | gemini-3.7-flash/zero_shot_d8fix | -0.0049 [-0.0293, +0.0195] | -0.0054 [-0.0247, +0.0124] | 1.0000 / 1.0000 | matches |
| outcome | 4242 | gemini-3.7-flash/zero_shot_d8fix | +0.0000 [-0.0244, +0.0244] | +0.0001 [-0.0200, +0.0203] | 1.0000 / 1.0000 | matches |
| outcome | 7777 | gemini-3.7-flash/zero_shot_d8fix | +0.0049 [-0.0195, +0.0293] | +0.0033 [-0.0173, +0.0243] | 1.0000 / 1.0000 | matches |
| next_step | 3407 | gemini-3.5-flash-lite/structured_d8fix | -0.0439 [-0.0878, +0.0000] | +0.0640 [-0.0443, +0.1381] | 0.0784 / 0.2351 | inconclusive |
| next_step | 4242 | gemini-3.5-flash-lite/structured_d8fix | +0.0049 [-0.0390, +0.0488] | +0.0925 [-0.0025, +0.1711] | 1.0000 / 1.0000 | matches |
| next_step | 7777 | gemini-3.5-flash-lite/structured_d8fix | -0.0244 [-0.0683, +0.0195] | +0.0584 [-0.0313, +0.1552] | 0.4049 / 0.8097 | matches |
| sentiment | 3407 | gemini-3.5-flash-lite/few_shot_d8fix | +0.0585 [+0.0146, +0.1073] | +0.0573 [+0.0100, +0.1056] | 0.0227 / 0.0230 | beats |
| sentiment | 4242 | gemini-3.5-flash-lite/few_shot_d8fix | +0.0829 [+0.0244, +0.1415] | +0.0867 [+0.0276, +0.1455] | 0.0115 / 0.0230 | beats |
| sentiment | 7777 | gemini-3.5-flash-lite/few_shot_d8fix | +0.0732 [+0.0293, +0.1171] | +0.0748 [+0.0294, +0.1214] | 0.0026 / 0.0078 | beats |
| disposition_code | 3407 | gemini-3.5-flash-lite/zero_shot_d8fix | -0.0488 [-0.0878, -0.0146] | -0.0269 [-0.0740, +0.0192] | 0.0213 / 0.0638 | inconclusive |
| disposition_code | 4242 | gemini-3.5-flash-lite/zero_shot_d8fix | -0.0146 [-0.0488, +0.0146] | -0.0047 [-0.0485, +0.0420] | 0.5488 / 1.0000 | matches |
| disposition_code | 7777 | gemini-3.5-flash-lite/zero_shot_d8fix | +0.0000 [-0.0293, +0.0244] | +0.0108 [-0.0246, +0.0551] | 1.0000 / 1.0000 | matches |
| next_step (clear) | 3407 | gemini-3.5-flash-lite/structured_d8fix | -0.0439 [-0.0878, +0.0000] | +0.0640 [-0.0443, +0.1381] | 0.0784 / 0.2351 | inconclusive |
| next_step (clear) | 4242 | gemini-3.5-flash-lite/structured_d8fix | +0.0049 [-0.0390, +0.0488] | +0.0925 [-0.0025, +0.1711] | 1.0000 / 1.0000 | matches |
| next_step (clear) | 7777 | gemini-3.5-flash-lite/structured_d8fix | -0.0244 [-0.0683, +0.0195] | +0.0584 [-0.0313, +0.1552] | 0.4049 / 0.8097 | matches |

## Invalid-JSON rates

| Model / split | Invalid / n | Rate |
|---|---:|---:|
| Q8_0/test_iid | 0 / 184 | 0.00% |
| Q8_0/test_novel | 0 / 205 | 0.00% |
| gemini-3.1-pro-preview/zero_shot/test_iid | 0 / 184 | 0.00% |
| gemini-3.5-flash-lite/few_shot/test_iid | 0 / 184 | 0.00% |
| gemini-3.5-flash-lite/few_shot_d8fix/test_novel | 0 / 205 | 0.00% |
| gemini-3.5-flash-lite/structured/test_iid | 0 / 184 | 0.00% |
| gemini-3.5-flash-lite/structured_d8fix/test_novel | 0 / 205 | 0.00% |
| gemini-3.5-flash-lite/zero_shot/test_iid | 4 / 184 | 2.17% |
| gemini-3.5-flash-lite/zero_shot_d8fix/test_novel | 0 / 205 | 0.00% |
| gemini-3.5-flash-lite/zero_shot_thinking_default/test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash/few_shot/test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash/few_shot_d8fix/test_novel | 0 / 205 | 0.00% |
| gemini-3.7-flash/structured/test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash/structured_d8fix/test_novel | 0 / 205 | 0.00% |
| gemini-3.7-flash/zero_shot/test_iid | 0 / 184 | 0.00% |
| gemini-3.7-flash/zero_shot_d8fix/test_novel | 0 / 205 | 0.00% |
| gemini-3.7-flash/zero_shot_thinking_default/test_iid | 36 / 184 | 19.57% |

## What we can claim

Holm-gated **beats** only (Δ>0, CI excludes 0, Holm McNemar p<0.05):

- Q8_0 outperforms gemini-3.5-flash-lite/zero_shot on sentiment accuracy on test_iid (Δ=+0.1250, 95% CI [+0.0489, +0.2065]; Holm McNemar p=0.03035)
- Q8_0 outperforms gemini-3.5-flash-lite/zero_shot on sentiment macro-F1 on test_iid (Δ=+0.1196, 95% CI [+0.0450, +0.1987])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on intent accuracy on test_iid (Δ=+0.2011, 95% CI [+0.1467, +0.2609]; Holm McNemar p=1.31e-10)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on intent macro-F1 on test_iid (Δ=+0.1298, 95% CI [+0.0897, +0.1798])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on outcome accuracy on test_iid (Δ=+0.1739, 95% CI [+0.1141, +0.2337]; Holm McNemar p=1.747e-07)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on outcome macro-F1 on test_iid (Δ=+0.1655, 95% CI [+0.0472, +0.2660])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on next_step accuracy on test_iid (Δ=+0.1793, 95% CI [+0.1141, +0.2446]; Holm McNemar p=4.876e-06)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on next_step macro-F1 on test_iid (Δ=+0.1378, 95% CI [+0.0647, +0.2343])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on sentiment accuracy on test_iid (Δ=+0.2120, 95% CI [+0.1250, +0.2989]; Holm McNemar p=0.0001167)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on sentiment macro-F1 on test_iid (Δ=+0.1597, 95% CI [+0.0798, +0.2424])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on disposition_code accuracy on test_iid (Δ=+0.1793, 95% CI [+0.1196, +0.2391]; Holm McNemar p=9.22e-08)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on disposition_code macro-F1 on test_iid (Δ=+0.1699, 95% CI [+0.0829, +0.2369])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on next_step (gold next_step_clear=true) accuracy on test_iid (Δ=+0.1778, 95% CI [+0.1111, +0.2444]; Holm McNemar p=8.487e-06)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_thinking_default on next_step (gold next_step_clear=true) macro-F1 on test_iid (Δ=+0.1434, 95% CI [+0.0708, +0.2458])
- Q8_0 outperforms gemini-3.5-flash-lite/zero_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.1073, 95% CI [+0.0439, +0.1707]; Holm McNemar p=0.006264)
- Q8_0 outperforms gemini-3.5-flash-lite/zero_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.1009, 95% CI [+0.0410, +0.1618])
- Q8_0 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.0829, 95% CI [+0.0244, +0.1415]; Holm McNemar p=0.01151)
- Q8_0 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.0867, 95% CI [+0.0276, +0.1455])
- Q8_0 outperforms gemini-3.5-flash-lite/structured_d8fix on sentiment accuracy on test_novel (Δ=+0.0927, 95% CI [+0.0341, +0.1512]; Holm McNemar p=0.008648)
- Q8_0 outperforms gemini-3.5-flash-lite/structured_d8fix on sentiment macro-F1 on test_novel (Δ=+0.0908, 95% CI [+0.0340, +0.1480])
- Q8_0 outperforms gemini-3.7-flash/zero_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.1317, 95% CI [+0.0634, +0.2000]; Holm McNemar p=0.0023)
- Q8_0 outperforms gemini-3.7-flash/zero_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.1359, 95% CI [+0.0705, +0.2007])
- Q8_0 outperforms gemini-3.7-flash/few_shot_d8fix on next_step accuracy on test_novel (Δ=+0.0976, 95% CI [+0.0341, +0.1610]; Holm McNemar p=0.03309)
- Q8_0 outperforms gemini-3.7-flash/few_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.1268, 95% CI [+0.0537, +0.2000]; Holm McNemar p=0.003447)
- Q8_0 outperforms gemini-3.7-flash/few_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.1321, 95% CI [+0.0650, +0.1988])
- Q8_0 outperforms gemini-3.7-flash/few_shot_d8fix on next_step (gold next_step_clear=true) accuracy on test_novel (Δ=+0.0976, 95% CI [+0.0341, +0.1610]; Holm McNemar p=0.03309)
- Q8_0 outperforms gemini-3.7-flash/structured_d8fix on sentiment accuracy on test_novel (Δ=+0.1463, 95% CI [+0.0780, +0.2146]; Holm McNemar p=0.0003126)
- Q8_0 outperforms gemini-3.7-flash/structured_d8fix on sentiment macro-F1 on test_novel (Δ=+0.1497, 95% CI [+0.0857, +0.2132])
- v4_seed3407 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.0585, 95% CI [+0.0146, +0.1073]; Holm McNemar p=0.02302)
- v4_seed3407 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.0573, 95% CI [+0.0100, +0.1056])
- v4_seed4242 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.0829, 95% CI [+0.0244, +0.1415]; Holm McNemar p=0.02302)
- v4_seed4242 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.0867, 95% CI [+0.0276, +0.1455])
- v4_seed7777 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment accuracy on test_novel (Δ=+0.0732, 95% CI [+0.0293, +0.1171]; Holm McNemar p=0.007798)
- v4_seed7777 outperforms gemini-3.5-flash-lite/few_shot_d8fix on sentiment macro-F1 on test_novel (Δ=+0.0748, 95% CI [+0.0294, +0.1214])

Allowed **matches** soft claims (headline fields):

- Q8_0 matches gemini-3.5-flash-lite/zero_shot on outcome accuracy on test_iid (|Δ|=0.0217≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/few_shot on outcome accuracy on test_iid (|Δ|=0.0054≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/few_shot on next_step accuracy on test_iid (|Δ|=0.0109≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/structured on outcome accuracy on test_iid (|Δ|=0.0054≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/structured on next_step accuracy on test_iid (|Δ|=0.0217≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/zero_shot_thinking_default on outcome accuracy on test_iid (|Δ|=0.0000≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/zero_shot_thinking_default on next_step accuracy on test_iid (|Δ|=0.0163≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/zero_shot on outcome accuracy on test_iid (|Δ|=0.0054≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/zero_shot on next_step accuracy on test_iid (|Δ|=0.0272≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/few_shot on outcome accuracy on test_iid (|Δ|=0.0054≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/structured on outcome accuracy on test_iid (|Δ|=0.0109≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/structured on next_step accuracy on test_iid (|Δ|=0.0217≤0.03, CI includes 0).
- Q8_0 matches gemini-3.1-pro-preview/zero_shot on outcome accuracy on test_iid (|Δ|=0.0054≤0.03, CI includes 0).
- Q8_0 matches gemini-3.1-pro-preview/zero_shot on next_step accuracy on test_iid (|Δ|=0.0109≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/zero_shot_d8fix on outcome accuracy on test_novel (|Δ|=0.0049≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/zero_shot_d8fix on next_step accuracy on test_novel (|Δ|=0.0244≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/few_shot_d8fix on outcome accuracy on test_novel (|Δ|=0.0049≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/few_shot_d8fix on next_step accuracy on test_novel (|Δ|=0.0195≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/structured_d8fix on outcome accuracy on test_novel (|Δ|=0.0195≤0.03, CI includes 0).
- Q8_0 matches gemini-3.5-flash-lite/structured_d8fix on next_step accuracy on test_novel (|Δ|=0.0049≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/zero_shot_d8fix on outcome accuracy on test_novel (|Δ|=0.0000≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/few_shot_d8fix on outcome accuracy on test_novel (|Δ|=0.0049≤0.03, CI includes 0).
- Q8_0 matches gemini-3.7-flash/structured_d8fix on outcome accuracy on test_novel (|Δ|=0.0146≤0.03, CI includes 0).

## Artifacts

- Machine-readable: `D:/projects/gecx-optimizer/reports/pub/scores/significance_q8_vs_gemini.json`
- Q8_0 iid preds: `reports/runC_q8_0_test_iid_preds.jsonl`
- Q8_0 novel preds: `reports/runC_q8_0_test_novel_preds.jsonl`
- Gemini preds: `reports/pub/preds/gemini_*_preds.jsonl` (from Phase 1 caches)
- No API calls; no GPU used.
