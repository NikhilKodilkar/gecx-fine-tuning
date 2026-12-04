#!/usr/bin/env python3
"""Pick smallest GGUF within 1 macro-F1 point of bf16 on intent/outcome/next_step."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["intent", "outcome", "next_step"]


def load_score(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def field_f1(score: dict, field: str) -> float:
    return float(score["fields"][field]["macro_f1"])


def main() -> int:
    bf16_path = ROOT / "reports" / "runB_winner_test_iid_score.json"
    bf16 = load_score(bf16_path)
    exports = json.loads((ROOT / "reports" / "runC_exports.json").read_text(encoding="utf-8"))

    # Prefer smaller quant first when both qualify: q4_k_m then q8_0
    order = ["q4_k_m", "q8_0"]
    candidates = []
    for method in order:
        score_path = ROOT / "reports" / f"runC_{method}_test_iid_score.json"
        if not score_path.exists():
            continue
        sc = load_score(score_path)
        deltas = {f: field_f1(bf16, f) - field_f1(sc, f) for f in FIELDS}
        within = all(deltas[f] <= 0.01 + 1e-9 for f in FIELDS)
        # also allow being better than bf16
        within = all(field_f1(bf16, f) - field_f1(sc, f) <= 0.01 + 1e-9 for f in FIELDS)
        size = None
        for ex in exports.get("exports", []):
            if ex.get("method") == method:
                files = ex.get("gguf_files") or []
                if files:
                    size = Path(files[0]).stat().st_size
        candidates.append(
            {
                "method": method,
                "within_1pt": within,
                "deltas_macro_f1": deltas,
                "scores": {f: field_f1(sc, f) for f in FIELDS},
                "bf16_scores": {f: field_f1(bf16, f) for f in FIELDS},
                "bytes": size,
                "score_path": str(score_path).replace("\\", "/"),
            }
        )

    ship = None
    for c in candidates:
        if c["within_1pt"]:
            ship = c
            break
    if ship is None and candidates:
        # fall back to least-bad among available (prefer q8_0 over q4 if neither qualifies)
        ranked = sorted(
            candidates,
            key=lambda c: sum(c["deltas_macro_f1"][f] for f in FIELDS),
        )
        ship = dict(ranked[0])
        ship["within_1pt"] = False
        ship["fallback"] = True

    out = {
        "bf16_ref": str(bf16_path).replace("\\", "/"),
        "rule": "ship smallest export with macro-F1 loss <= 0.01 on intent, outcome, next_step vs bf16",
        "candidates": candidates,
        "ship": ship,
    }
    out_path = ROOT / "reports" / "runC_selection.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    if ship:
        print(
            f"SHIP={ship['method']} within_1pt={ship.get('within_1pt')} fallback={ship.get('fallback', False)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
