#!/usr/bin/env python3
"""Build local-only release/ tree for GECX publication prep. Never pushes."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = ROOT / "release"

EXCLUDE_NAME_FRAGMENTS = (
    "GECX Post-Call Fine-Tuning Plan.md",
)

# Strings to rescan (case-insensitive contains)
SCAN_NEEDLES = (
    "miratech",
    "hartford",
    "hhc",
    "client",
    "api_key",
    "apikey",
    "gemini_api_key",
    "sk-",
    "@gmail.com",
    "@yahoo.com",
    "@hotmail.com",
    "@outlook.com",
    "@miratech",
    "@hartford",
)


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def copy_tree_filtered(src: Path, dst: Path, skip_names: set[str] | None = None) -> None:
    skip_names = skip_names or set()
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(src)
        parts = [p.lower() for p in rel.parts]
        if "__pycache__" in parts or ".venv" in parts:
            continue
        if path.name in skip_names:
            continue
        if path.suffix.lower() in {".pyc", ".pyo"}:
            continue
        # skip caches
        if "cache" in parts and "pub" in str(src):
            continue
        copy_file(path, dst / rel)


def sha256_file(path: Path, chunk: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def textish(path: Path) -> bool:
    if path.suffix.lower() in {
        ".md",
        ".txt",
        ".json",
        ".jsonl",
        ".py",
        ".ps1",
        ".sh",
        ".yml",
        ".yaml",
        ".toml",
        ".csv",
        ".tsv",
        ".jinja",
        ".env",
        ".gitignore",
        ".example",
    }:
        return True
    # small unknown text
    try:
        if path.stat().st_size > 2_000_000:
            return False
        sample = path.read_bytes()[:4096]
        sample.decode("utf-8")
        return True
    except Exception:
        return False


def scan_release() -> list[dict]:
    hits: list[dict] = []
    for path in REL.rglob("*"):
        if not path.is_file():
            continue
        if path.name == "rerun_and_release_status.md":
            # status itself lists hits; still scan other files
            pass
        if not textish(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        low = text.lower()
        for needle in SCAN_NEEDLES:
            # string find only
            start = 0
            while True:
                idx = low.find(needle, start)
                if idx < 0:
                    break
                # context snippet
                a = max(0, idx - 40)
                b = min(len(text), idx + len(needle) + 40)
                snippet = text[a:b].replace("\n", " ")
                hits.append(
                    {
                        "path": str(path.relative_to(REL)).replace("\\", "/"),
                        "needle": needle,
                        "snippet": snippet,
                    }
                )
                start = idx + len(needle)
    return hits


def main() -> None:
    if REL.exists():
        # do not delete directory tree via rmtree per user rule — clear files only?
        # User said never delete directories. Inform if needed.
        # We'll overwrite/update files in place; leave empty dirs.
        print("release/ exists — updating contents in place (not deleting directory)")
    REL.mkdir(parents=True, exist_ok=True)

    # README stub
    (REL / "README.md").write_text(
        "\n".join(
            [
                "# GECX Optimizer — local release pack",
                "",
                f"**Built:** {date.today().isoformat()}",
                "",
                "Local-only bundle for paper reproduction. **Do not push public.**",
                "",
                "## Contents",
                "",
                "- `data/sft/` — train/val/test splits + system prompts (incl. `system_prompt_d8fix.txt`)",
                "- `eval/` — scoring + Gemini frontier helpers",
                "- `train/` — Unsloth / export scripts (no checkpoints)",
                "- `scripts/` — eval runners used for Gemini / significance",
                "- `reports/publication_pack/` — tables, significance, paper_facts, scores",
                "- `models/` — adapter copy instructions + Q8_0 GGUF path/checksum",
                "",
                "## Excluded on purpose",
                "",
                "- `.env` and API keys",
                "- Gemini/response caches",
                "- CallCenterEN files",
                "- Internal planning docs (`GECX Post-Call Fine-Tuning Plan.md`, "
                "`reports/pub/README.md`)",
                "",
                "## Quick eval",
                "",
                "```powershell",
                "python eval/score.py --gold data/sft/test_iid.jsonl --pred preds.jsonl "
                "--split-name test_iid --stable reports/gecx_stable_v4_2.jsonl",
                "```",
                "",
                "Stable labels file is **not** bundled by default (large); copy from the "
                "source repo `reports/gecx_stable_v4_2.jsonl` if needed for C2-full.",
                "",
            ]
        ),
        encoding="utf-8",
    )

    (REL / ".gitignore").write_text(
        "\n".join(
            [
                ".env",
                ".env.*",
                "!.env.example",
                "__pycache__/",
                "*.pyc",
                ".venv/",
                "reports/pub/cache/",
                "cache/",
                "*.gguf",
                "",
            ]
        ),
        encoding="utf-8",
    )

    # data/sft
    sft_src = ROOT / "data" / "sft"
    sft_dst = REL / "data" / "sft"
    for name in [
        "train.jsonl",
        "val.jsonl",
        "test_iid.jsonl",
        "test_novel.jsonl",
        "system_prompt.txt",
        "system_prompt_d8fix.txt",
        "label_schema.json",
        "export_report.json",
    ]:
        src = sft_src / name
        if src.exists():
            copy_file(src, sft_dst / name)

    # eval
    for name in ["score.py", "paired_bootstrap.py", "frontier_gemini.py"]:
        src = ROOT / "eval" / name
        if src.exists():
            copy_file(src, REL / "eval" / name)

    # train scripts (selected)
    train_names = [
        "train_unsloth.py",
        "run_b_train.py",
        "run_c_export_gguf.py",
        "run_c_select.py",
        "merge_adapter.py",
        "default_run_config.json",
        "requirements-cuda.txt",
        "requirements-cuda.lock.txt",
        "requirements-mlx.txt",
        "README.md",
        "chat_template.jinja",
        "run_b_pipeline.ps1",
        "run_b_pipeline.sh",
        "run_c_pipeline.sh",
        "eval_gguf_test_iid.py",
        "eval_greedy_val.py",
    ]
    for name in train_names:
        src = ROOT / "train" / name
        if src.exists():
            copy_file(src, REL / "train" / name)

    # scripts for eval / scoring
    script_names = [
        "phase1_gemini_eval.py",
        "significance_q8_vs_gemini.py",
        "run_gemini_d8fix_test_novel.ps1",
        "run_gemini_frontier.ps1",
        "bench_q8_llamacpp.py",
        "build_publication_pack.py",
        "build_publication_pack_full.py",
        "check_sft.py",
        "audit_stable.py",
        "_count_d8fix_cache.py",
    ]
    for name in script_names:
        src = ROOT / "scripts" / name
        if src.exists():
            copy_file(src, REL / "scripts" / name)

    # taxonomy + schema helpers
    for name in ["taxonomy.yaml", "config.yaml", ".env.example"]:
        src = ROOT / name
        if src.exists():
            copy_file(src, REL / name)

    # publication_pack (exclude internal plans / README if present)
    pack_src = ROOT / "reports" / "pub" / "publication_pack"
    pack_dst = REL / "reports" / "publication_pack"
    if pack_src.exists():
        for path in pack_src.rglob("*"):
            if not path.is_file():
                continue
            if path.name in {
                "README.md",
            }:
                continue
            # skip caches if any nested
            rel = path.relative_to(pack_src)
            if "cache" in [p.lower() for p in rel.parts]:
                continue
            copy_file(path, pack_dst / rel)

    # ensure paper_facts present
    pf = ROOT / "reports" / "pub" / "publication_pack" / "paper_facts.md"
    if pf.exists():
        copy_file(pf, pack_dst / "paper_facts.md")

    # models README + try copy adapter via wsl path
    models = REL / "models"
    models.mkdir(parents=True, exist_ok=True)
    gguf_wsl = "/home/nikhil/gecx-training-checkpoints/runC/gguf_q8_0_gguf/Qwen3.5-4B.Q8_0.gguf"
    adapter_wsl = "/home/nikhil/gecx-training-checkpoints/runB/final_lr2e-4_seed4242/adapter"
    gguf_sha = "5e2ac30975ba16c10cb28a9b2854493ce1414cf2ce84acc544c715deffc7c8f2"
    gguf_size = "4.3G"

    adapter_copied = False
    adapter_note = ""
    # Copy adapter from WSL mount if available
    wsl_adapter_win = Path(r"\\wsl$\Ubuntu\home\nikhil\gecx-training-checkpoints\runB\final_lr2e-4_seed4242\adapter")
    # try common distro names
    for distro in ("Ubuntu", "Ubuntu-22.04", "Ubuntu-24.04", "Debian"):
        cand = Path(rf"\\wsl$\{distro}\home\nikhil\gecx-training-checkpoints\runB\final_lr2e-4_seed4242\adapter")
        if cand.exists():
            wsl_adapter_win = cand
            break
    if wsl_adapter_win.exists():
        dst_ad = models / "seed4242_adapter"
        for path in wsl_adapter_win.rglob("*"):
            if path.is_file():
                copy_file(path, dst_ad / path.relative_to(wsl_adapter_win))
        adapter_copied = True
        adapter_note = f"Copied from `{wsl_adapter_win}` into `models/seed4242_adapter/`."
    else:
        # try wsl cp
        try:
            dst_ad = models / "seed4242_adapter"
            dst_ad.mkdir(parents=True, exist_ok=True)
            # copy via wsl to /mnt/d/...
            rel_posix = "/mnt/d/projects/gecx-optimizer/release/models/seed4242_adapter"
            cmd = [
                "wsl",
                "-e",
                "bash",
                "-lc",
                f"mkdir -p {rel_posix} && cp -a {adapter_wsl}/. {rel_posix}/",
            ]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode == 0 and (dst_ad / "adapter_config.json").exists():
                adapter_copied = True
                adapter_note = f"Copied via WSL from `{adapter_wsl}`."
            else:
                adapter_note = (
                    f"Adapter NOT copied (WSL path unreachable from Windows). "
                    f"Source: `{adapter_wsl}`. stderr={r.stderr[:200]!r}"
                )
        except Exception as e:
            adapter_note = f"Adapter NOT copied: {e}. Source: `{adapter_wsl}`."

    # GGUF: document only (4.3G) — optional copy would be huge; write MODELS.md
    gguf_copied = False
    gguf_note = (
        f"GGUF ~{gguf_size} **not copied** into release/ (size). "
        f"Exact source: `{gguf_wsl}`  SHA256=`{gguf_sha}`."
    )

    (models / "README.md").write_text(
        "\n".join(
            [
                "# Models (seed4242 / Q8_0)",
                "",
                "## LoRA adapter (bf16 winner seed4242)",
                "",
                f"- WSL source: `{adapter_wsl}`",
                f"- Status: {adapter_note}",
                "",
                "## Q8_0 GGUF",
                "",
                f"- WSL source: `{gguf_wsl}`",
                f"- Size: ~{gguf_size}",
                f"- SHA256: `{gguf_sha}`",
                f"- Status: {gguf_note}",
                "",
                "To copy GGUF into this folder from WSL:",
                "",
                "```bash",
                f"mkdir -p /mnt/d/projects/gecx-optimizer/release/models",
                f"cp -a {gguf_wsl} /mnt/d/projects/gecx-optimizer/release/models/",
                f"sha256sum /mnt/d/projects/gecx-optimizer/release/models/Qwen3.5-4B.Q8_0.gguf",
                "```",
                "",
            ]
        ),
        encoding="utf-8",
    )

    # Exclude plan file if somehow present
    plan = REL / "GECX Post-Call Fine-Tuning Plan.md"
    if plan.exists():
        plan.unlink()

    hits = scan_release()
    # Filter out expected benign "client" in code comments? Keep all for status list.
    scan_path = REL / "SCAN_HITS.json"
    scan_path.write_text(json.dumps(hits, indent=2), encoding="utf-8")

    meta = {
        "built": date.today().isoformat(),
        "adapter_copied": adapter_copied,
        "adapter_note": adapter_note,
        "gguf_copied": gguf_copied,
        "gguf_note": gguf_note,
        "gguf_sha256": gguf_sha,
        "gguf_source": gguf_wsl,
        "scan_hit_count": len(hits),
    }
    (REL / "RELEASE_META.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))
    print("scan_hits", len(hits))


if __name__ == "__main__":
    main()
