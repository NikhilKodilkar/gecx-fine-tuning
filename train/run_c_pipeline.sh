#!/usr/bin/env bash
# Run C: GGUF export + test_iid rescore + pick ship candidate.
set -euo pipefail
source "$HOME/venvs/gecx-qwen/bin/activate"
export HF_HOME="${HF_HOME:-$HOME/ai-model-cache}"
cd /mnt/d/projects/gecx-optimizer
mkdir -p "$HOME/gecx-training-checkpoints/runC/logs"

echo "=== install llama-cpp-python if needed ==="
python - <<'PY'
import importlib.util, os, subprocess, sys
from pathlib import Path
if importlib.util.find_spec("llama_cpp") is None:
    uv = Path.home() / ".local" / "bin" / "uv"
    print("Installing llama-cpp-python...")
    if uv.exists():
        subprocess.check_call([str(uv), "pip", "install", "--python", sys.executable, "llama-cpp-python"])
    else:
        # bootstrap pip if missing
        try:
            import pip  # noqa: F401
        except Exception:
            subprocess.check_call([sys.executable, "-m", "ensurepip", "--upgrade"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "llama-cpp-python"])
import llama_cpp
print("llama_cpp ready", getattr(llama_cpp, "__version__", ""))
PY

echo "=== export GGUFs ==="
python train/run_c_export_gguf.py 2>&1 | tee "$HOME/gecx-training-checkpoints/runC/logs/export.log"

python - <<'PY'
import json
from pathlib import Path
rep = json.loads(Path("reports/runC_exports.json").read_text())
for ex in rep.get("exports", []):
    print(ex.get("method"), "ok=", ex.get("ok"), "files=", [Path(p).name for p in ex.get("gguf_files", [])])
    if not ex.get("ok"):
        raise SystemExit(f"export failed: {ex}")
PY

echo "=== score each GGUF on test_iid ==="
python - <<'PY'
import json, subprocess, sys
from pathlib import Path
rep = json.loads(Path("reports/runC_exports.json").read_text())
for ex in rep["exports"]:
    method = ex["method"]
    files = ex.get("gguf_files") or []
    if not files:
        # sometimes unsloth writes a single file with model name
        files = [str(p) for p in Path(ex["dir"]).rglob("*.gguf")]
    if not files:
        raise SystemExit(f"no gguf for {method}")
    gguf = files[0]
    print("Scoring", method, gguf)
    cmd = [
        sys.executable, "train/eval_gguf_test_iid.py",
        "--gguf", gguf,
        "--pred-out", f"reports/runC_{method}_test_iid_preds.jsonl",
        "--score-out", f"reports/runC_{method}_test_iid_score.json",
        "--summary-out", f"reports/runC_{method}_test_iid_summary.json",
    ]
    subprocess.check_call(cmd)
PY

echo "=== pick ship candidate vs bf16 ==="
python train/run_c_select.py 2>&1 | tee "$HOME/gecx-training-checkpoints/runC/logs/select.log"
cat reports/runC_exports.json
echo "---"
cat reports/runC_selection.json
