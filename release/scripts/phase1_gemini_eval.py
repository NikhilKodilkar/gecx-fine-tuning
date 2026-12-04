#!/usr/bin/env python3
"""Phase 1 Gemini baselines (evaluation only). Cache under reports/pub/cache/.

Reads GEMINI_API_KEY or GOOGLE_API_KEY from environment / .env (never prints keys).
Settings: zero-shot, few-shot (5 train IDs), structured output.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score import gold_from_example, load_jsonl, score_split, train_label_counts  # noqa: E402

PUB = ROOT / "reports" / "pub"
CACHE = PUB / "cache"
FEWSHOT = PUB / "fewshot_ids.json"


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


def api_key() -> str:
    load_dotenv(ROOT / ".env")
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        v = os.environ.get(name, "").strip()
        if v:
            return v
    raise SystemExit("Missing GEMINI_API_KEY / GOOGLE_API_KEY in env or .env")


def messages_to_transcript(messages: list[dict]) -> str:
    # SFT user message already holds the transcript text after system
    for m in messages:
        if m.get("role") == "user":
            return str(m.get("content", ""))
    return ""


# Explicit rules used by setting few_shot+rules (also present / partially present in system_prompt).
RULES_BLOCK = (
    "Additional labeling rules (must follow):\n"
    "- D8: Prior authorization for a medication → intent insurance (sub_intent preauth_status).\n"
    "- Sentiment: use only the caller's last two turns (ignore earlier caller turns and agent turns)."
)


def build_prompt(
    system: str,
    schema: dict,
    transcript: str,
    fewshots: list[dict] | None,
    extra_rules: str | None = None,
) -> str:
    parts = [system, "", "Label schema (JSON Schema):", json.dumps(schema, indent=2), ""]
    if extra_rules:
        parts.append(extra_rules)
        parts.append("")
    if fewshots:
        parts.append("Few-shot examples from train (do not copy IDs; learn the format):")
        parts.append("")
        for i, ex in enumerate(fewshots, 1):
            parts.append(f"### Example {i}")
            parts.append("Transcript:")
            parts.append(messages_to_transcript(ex["messages"]))
            parts.append("Labels JSON:")
            parts.append(json.dumps(gold_from_example(ex), ensure_ascii=False))
            parts.append("")
    parts.append("Transcript to label:")
    parts.append(transcript)
    parts.append("")
    parts.append("Return only one JSON object matching the schema.")
    return "\n".join(parts)


def extract_json(text: str) -> tuple[dict | None, str | None]:
    if not text:
        return None, "empty"
    t = text.strip()
    # strip markdown fences without regex
    if t.startswith("```"):
        nl = t.find("\n")
        if nl >= 0:
            t = t[nl + 1 :]
        if t.endswith("```"):
            t = t[:-3].strip()
    start = t.find("{")
    end = t.rfind("}")
    if start < 0 or end < start:
        return None, "no_json_object"
    try:
        return json.loads(t[start : end + 1]), None
    except json.JSONDecodeError as e:
        return None, f"invalid_json:{e}"


def gemini_generate(
    key: str,
    model: str,
    prompt: str,
    schema: dict | None,
    temperature: float = 0.0,
    max_retries: int = 6,
    thinking_budget: int = 0,
    max_output_tokens: int = 2048,
) -> dict:
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={key}"
    )
    body: dict = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens,
            # Phase 1 default: thinking off/minimal so JSON is not truncated.
            "thinkingConfig": {"thinkingBudget": thinking_budget},
        },
    }
    if schema is not None:
        body["generationConfig"]["responseMimeType"] = "application/json"
        body["generationConfig"]["responseSchema"] = schema

    data = json.dumps(body).encode("utf-8")
    last_err = None
    for attempt in range(max_retries):
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw = resp.read().decode("utf-8")
                latency = time.time() - t0
                payload = json.loads(raw)
                text = ""
                cands = payload.get("candidates") or []
                if cands:
                    parts = (((cands[0] or {}).get("content") or {}).get("parts")) or []
                    # Pro / thinking models return thought parts; exclude them from JSON text.
                    chunks = []
                    for p in parts:
                        if not isinstance(p, dict):
                            continue
                        if p.get("thought") is True:
                            continue
                        chunks.append(p.get("text", "") or "")
                    text = "".join(chunks)
                usage = payload.get("usageMetadata") or {}
                return {
                    "ok": True,
                    "text": text,
                    "latency_s": latency,
                    "usage": usage,
                    "raw_response": payload,
                }
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            last_err = f"HTTP {e.code}: {err_body[:500]}"
            # backoff on rate limit / transient
            if e.code in (429, 500, 503):
                time.sleep(min(60, 2 ** attempt))
                continue
            break
        except Exception as e:
            last_err = str(e)
            time.sleep(min(60, 2 ** attempt))
    return {"ok": False, "error": last_err, "text": "", "latency_s": None, "usage": {}}


def prompt_cache_suffix(system_prompt_path: Path) -> str:
    """Match frontier_gemini: alternate prompts get an isolated cache suffix."""
    default = ROOT / "data" / "sft" / "system_prompt.txt"
    resolved = system_prompt_path.resolve()
    if resolved == default.resolve():
        return ""
    stem = system_prompt_path.stem
    if stem.endswith("_d8fix"):
        return "_d8fix"
    extra = stem
    prefix = "system_prompt_"
    if extra.startswith(prefix):
        extra = extra[len(prefix) :]
    elif extra == "system_prompt":
        return ""
    if not extra:
        return ""
    return f"_{extra}"


def cache_path(model: str, setting: str, split: str, eid: str) -> Path:
    safe_model = model.replace("/", "_")
    return CACHE / safe_model / setting / split / f"{eid}.json"


def is_retryable_error(cerr: object) -> bool:
    if not isinstance(cerr, str):
        return False
    low = cerr.lower()
    return (
        "http 429" in low
        or "http 503" in low
        or "http 500" in low
        or "timed out" in low
        or "api_error" in low
    )


def eval_one_example(
    key: str,
    model: str,
    setting: str,
    split: str,
    ex: dict,
    system: str,
    schema: dict,
    fewshots: list[dict] | None,
    use_structured: bool,
    thinking_budget: int,
    max_output_tokens: int,
) -> dict:
    eid = ex["id"]
    cpath = cache_path(model, setting, split, eid)
    cpath.parent.mkdir(parents=True, exist_ok=True)
    if cpath.exists():
        cached = json.loads(cpath.read_text(encoding="utf-8"))
        if not is_retryable_error(cached.get("error")):
            return {
                "id": eid,
                "prediction": cached.get("prediction"),
                "error": cached.get("error"),
                "cached": True,
            }

    transcript = messages_to_transcript(ex["messages"])
    use_few = setting == "few_shot" or setting.startswith("few_shot")
    extra = RULES_BLOCK if "rules" in setting else None
    prompt = build_prompt(
        system,
        schema,
        transcript,
        fewshots if use_few else None,
        extra_rules=extra,
    )
    t0 = time.time()
    result = gemini_generate(
        key,
        model,
        prompt,
        schema=schema if use_structured else None,
        thinking_budget=thinking_budget,
        max_output_tokens=max_output_tokens,
    )
    pred = None
    err = None
    if not result.get("ok"):
        err = result.get("error") or "api_error"
    else:
        pred, err = extract_json(result.get("text") or "")
    record = {
        "id": eid,
        "prediction": pred,
        "error": err,
        "latency_s": result.get("latency_s"),
        "usage": result.get("usage"),
        "model": model,
        "setting": setting,
        "split": split,
        "run_date": time.strftime("%Y-%m-%d"),
        "prompt_chars": len(prompt),
        "raw_text": (result.get("text") or "")[:4000],
        "elapsed_s": time.time() - t0,
    }
    cpath.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"id": eid, "prediction": pred, "error": err, "cached": False, "elapsed_s": record["elapsed_s"]}


def run_setting(
    key: str,
    model: str,
    setting: str,
    split: str,
    rows: list[dict],
    system: str,
    schema: dict,
    fewshots: list[dict] | None,
    use_structured: bool,
    thinking_budget: int = 0,
    max_output_tokens: int = 2048,
    workers: int = 4,
) -> list[dict]:
    preds_by_id: dict[str, dict] = {}
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futs = [
            pool.submit(
                eval_one_example,
                key,
                model,
                setting,
                split,
                ex,
                system,
                schema,
                fewshots,
                use_structured,
                thinking_budget,
                max_output_tokens,
            )
            for ex in rows
        ]
        for fut in as_completed(futs):
            row = fut.result()
            preds_by_id[row["id"]] = row
            done += 1
            if done % 10 == 0 or done == 1 or done == len(rows):
                print(
                    f"[{setting}/{split}] {done}/{len(rows)} "
                    f"{row['id']} err={row.get('error')} cached={row.get('cached')}",
                    flush=True,
                )
    # preserve gold order
    return [preds_by_id[ex["id"]] for ex in rows]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini-3.5-flash")
    ap.add_argument("--flagship-model", default="gemini-3.1-pro-preview")
    ap.add_argument("--splits", default="test_iid,test_novel")
    ap.add_argument(
        "--settings",
        default="zero_shot,few_shot,structured",
        help="comma list: zero_shot,few_shot,structured",
    )
    ap.add_argument("--models", default=None, help="comma list override (else flash+flagship)")
    ap.add_argument("--limit", type=int, default=0, help="0=all")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--thinking-budget", type=int, default=0, help="0=off/minimal")
    ap.add_argument("--max-output-tokens", type=int, default=2048)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument(
        "--system-prompt",
        default=None,
        help="Path to system prompt (default data/sft/system_prompt.txt). "
        "system_prompt_d8fix.txt → cache/pred setting suffix _d8fix.",
    )
    args = ap.parse_args()
    print(f"workers={args.workers} thinking_budget={args.thinking_budget}", flush=True)

    key = api_key()
    prompt_path = (
        Path(args.system_prompt)
        if args.system_prompt
        else (ROOT / "data" / "sft" / "system_prompt.txt")
    )
    if not prompt_path.is_absolute():
        prompt_path = ROOT / prompt_path
    if not prompt_path.exists():
        raise SystemExit(f"Missing system prompt: {prompt_path}")
    system = prompt_path.read_text(encoding="utf-8")
    prompt_suffix = prompt_cache_suffix(prompt_path)
    schema = json.loads((ROOT / "data" / "sft" / "label_schema.json").read_text(encoding="utf-8"))
    few_meta = json.loads(FEWSHOT.read_text(encoding="utf-8"))
    train = {r["id"]: r for r in load_jsonl(ROOT / "data" / "sft" / "train.jsonl")}
    fewshots = [train[i] for i in few_meta["fewshot_ids"].values() if i in train]

    models = (
        [m.strip() for m in args.models.split(",") if m.strip()]
        if args.models
        else [args.model, args.flagship_model]
    )
    settings = [s.strip() for s in args.settings.split(",") if s.strip()]
    splits = [s.strip() for s in args.splits.split(",") if s.strip()]

    print("models=", models)
    print("settings=", settings)
    print("splits=", splits)
    print("system_prompt=", prompt_path.as_posix())
    print("prompt_suffix=", repr(prompt_suffix))
    print("fewshot_ids=", list(few_meta["fewshot_ids"].values()))

    for model in models:
        for split in splits:
            rows = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
            if args.limit and args.limit > 0:
                rows = rows[: args.limit]
            for setting in settings:
                # Strip optional suffix if caller already passed zero_shot_d8fix
                base_setting = setting
                if prompt_suffix and base_setting.endswith(prompt_suffix):
                    base_setting = base_setting[: -len(prompt_suffix)]
                use_structured = base_setting == "structured" or setting == "structured"
                # few_shot / few_shot+rules use examples; zero_shot / structured do not
                fs = (
                    fewshots
                    if (
                        base_setting == "few_shot"
                        or base_setting.startswith("few_shot")
                        or setting.startswith("few_shot")
                    )
                    else None
                )
                # normalize setting name for cache dirs (append d8fix suffix when needed)
                if prompt_suffix and not setting.endswith(prompt_suffix):
                    setting_dir = f"{setting}{prompt_suffix}"
                else:
                    setting_dir = setting
                preds = run_setting(
                    key,
                    model,
                    setting_dir,
                    split,
                    rows,
                    system,
                    schema,
                    fs,
                    use_structured,
                    thinking_budget=args.thinking_budget,
                    max_output_tokens=args.max_output_tokens,
                    workers=args.workers,
                )
                pred_path = (
                    PUB
                    / "preds"
                    / f"gemini_{model.replace('/', '_')}_{setting_dir}_{split}_preds.jsonl"
                )
                pred_path.parent.mkdir(parents=True, exist_ok=True)
                with pred_path.open("w", encoding="utf-8") as f:
                    for p in preds:
                        f.write(json.dumps(p, ensure_ascii=False) + "\n")
                print(f"wrote {pred_path}")

                if args.score:
                    stable = {r["id"]: r for r in load_jsonl(ROOT / "reports" / "gecx_stable_v4_2.jsonl")}
                    gold = load_jsonl(ROOT / "data" / "sft" / f"{split}.jsonl")
                    if args.limit and args.limit > 0:
                        gold = gold[: args.limit]
                    pred_by_id = {p["id"]: p for p in preds}
                    rep = score_split(
                        gold,
                        pred_by_id,
                        f"gemini_{setting}_{split}",
                        stable,
                        train_label_counts(ROOT / "data" / "sft" / "train.jsonl", "next_step"),
                        train_label_counts(ROOT / "data" / "sft" / "train.jsonl", "outcome"),
                        train_label_counts(ROOT / "data" / "sft" / "train.jsonl", "sentiment"),
                        n_boot=1000,
                    )
                    score_path = PUB / "scores" / f"gemini_{model.replace('/', '_')}_{setting}_{split}_score.json"
                    score_path.parent.mkdir(parents=True, exist_ok=True)
                    score_path.write_text(json.dumps(rep, indent=2), encoding="utf-8")
                    print(f"wrote {score_path}")


if __name__ == "__main__":
    main()
