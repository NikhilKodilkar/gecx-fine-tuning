# Blind re-read consensus (path 1)

Date: 2026-11-23T12:08:11.124Z
Validator: accounts/fireworks/models/kimi-k3p1-pro
Accepted unique re-read: 2071

## Summary

| Status | Count | Share |
|---|---|---|
| Stable (2nd blind still matches labels) | 1782 | 86.0% |
| Unstable (quarantined) | 289 | 14.0% |

SFT after quarantine: train=1228, val=178 (unstable train/val rows excluded).

## By difficulty

| Difficulty | Stable | Unstable | Unstable % |
|---|---|---|---|
| ambiguous_next_step | 367 | 29 | 7.3% |
| asr_errors | 368 | 20 | 5.2% |
| frustrated_caller | 178 | 38 | 17.6% |
| incomplete_resolution | 173 | 49 | 22.1% |
| multi_issue | 180 | 59 | 24.7% |
| straightforward | 516 | 94 | 15.4% |

## By intent

| Intent | Stable | Unstable | Unstable % |
|---|---|---|---|
| appointment_scheduling | 757 | 68 | 8.2% |
| billing | 272 | 52 | 16.0% |
| insurance | 203 | 71 | 25.9% |
| prescription_refill | 293 | 42 | 12.5% |
| referral | 257 | 56 | 17.9% |

## Hard mismatch reasons (unstable only)

- next_step_mismatch: 141
- outcome_mismatch: 99
- intent_mismatch: 57
- sentiment_mismatch: 10

## Outputs

- `reports/blind_reread_results.jsonl` — every ID with expected vs re-read
- `data/quarantine/blind_unstable.jsonl` — unstable rows only
- `data/quarantine/blind_unstable_ids.txt` — ID list
- `data/sft/train.jsonl` / `val.jsonl` — rebuilt without unstable train/val IDs
