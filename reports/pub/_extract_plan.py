import json
import sys
from pathlib import Path

if len(sys.argv) < 2:
    raise SystemExit("usage: _extract_plan.py <transcript.jsonl>")
p = Path(sys.argv[1])
out_dir = Path(r"D:\projects\gecx-optimizer\reports\pub")
out_dir.mkdir(parents=True, exist_ok=True)

for i, line in enumerate(p.open(encoding="utf-8"), 1):
    if i != 1979:
        continue
    obj = json.loads(line)
    text = obj["message"]["content"][0]["text"]
    start = text.find("# GECX: next phase master plan")
    end = text.find("</user_query>")
    plan = text[start:end] if end > start else text[start:]
    (out_dir / "GECX_NEXT_PHASE_MASTER_PLAN.md").write_text(plan, encoding="utf-8")
    print("wrote", len(plan), "chars", "lines", plan.count("\n") + 1)
    print(plan[:500])
    print("---TAIL---")
    print(plan[-800:])
    break
else:
    raise SystemExit("line 1979 not found")
