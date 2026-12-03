#!/usr/bin/env python3
"""Count *_d8fix cache hits for test_novel Flash/Pro matrix."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "reports" / "pub" / "cache"
PREDS = ROOT / "reports" / "pub" / "preds"

FLASH = (
    ("gemini-3.5-flash-lite", ("zero_shot_d8fix", "few_shot_d8fix", "structured_d8fix")),
    ("gemini-3.7-flash", ("zero_shot_d8fix", "few_shot_d8fix", "structured_d8fix")),
)
PRO = ("gemini-3.1-pro-preview", "zero_shot_d8fix")
N_EXPECT = 205


def count_frontier(model: str, setting_key: str) -> int:
    d = CACHE / model / "test_novel"
    if not d.exists():
        return 0
    n = 0
    for p in d.iterdir():
        if p.is_file() and p.name.endswith(f"__{setting_key}.json"):
            n += 1
    return n


def count_phase1(model: str, setting: str) -> int:
    d = CACHE / model / setting / "test_novel"
    if not d.exists():
        return 0
    return sum(1 for p in d.iterdir() if p.suffix == ".json" and p.is_file())


def pred_lines(model: str, setting_key: str) -> int:
    path = PREDS / f"gemini_{model}_{setting_key}_test_novel_preds.jsonl"
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> None:
    print("Flash (frontier layout: cache/<model>/test_novel/<id>__<setting>_d8fix.json)")
    for model, keys in FLASH:
        for key in keys:
            c = count_frontier(model, key)
            p = pred_lines(model, key)
            status = "COMPLETE" if c >= N_EXPECT and p >= N_EXPECT else "INCOMPLETE"
            print(f"  {model}/{key}: cache={c}/{N_EXPECT} preds={p}/{N_EXPECT} {status}")
    print("Pro (phase1 layout: cache/<model>/zero_shot_d8fix/test_novel/<id>.json)")
    model, key = PRO
    c = count_phase1(model, key)
    p = pred_lines(model, key)
    # also accept frontier-style if used
    c2 = count_frontier(model, key)
    status = "COMPLETE" if max(c, c2) >= N_EXPECT and p >= N_EXPECT else "INCOMPLETE"
    print(
        f"  {model}/{key}: phase1_cache={c}/{N_EXPECT} frontier_cache={c2}/{N_EXPECT} "
        f"preds={p}/{N_EXPECT} {status}"
    )


if __name__ == "__main__":
    main()
