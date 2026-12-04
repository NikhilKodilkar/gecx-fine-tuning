#!/usr/bin/env python3
"""Phase 1 Gemini frontier baselines (evaluation only).

Ground rules:
  - Never use Gemini outputs for training / data selection / prompt tuning.
  - Identical system_prompt + label_schema text as local evals.
  - Greedy (temperature=0 where supported), max_new_tokens=400.
  - Cache every call under reports/pub/cache/<model>/<split>/<id>__<setting>.json.
  - Failed API calls count as invalid output (never silently drop).

Usage:
  python eval/frontier_gemini.py --smoke
  python eval/frontier_gemini.py --split test_iid --setting zero_shot --model gemini-3.5-flash-lite
  python eval/frontier_gemini.py --split test_iid --setting few_shot --model gemini-3.7-flash
  python eval/frontier_gemini.py --split test_novel --setting structured --model gemini-3.5-flash-lite
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SYSTEM = ROOT / "data" / "sft" / "system_prompt.txt"
DEFAULT_SCHEMA = ROOT / "data" / "sft" / "label_schema.json"
FEWSHOT_IDS_PATH = ROOT / "reports" / "pub" / "fewshot_ids.json"
CACHE_ROOT = ROOT / "reports" / "pub" / "cache"

# Confirmed 2026-11-28 via API list + JSON smoke probes (see gemini_models.md).
# gemini-4-carbon: free-tier quota 0 on this key. gemini-3.8-flash: no_json / 503 / timeouts
# without responseMimeType; MINIMAL thinking unsupported. Flagship = 3.7-flash (parseable JSON).
FLAGSHIP_MODEL = "gemini-3.7-flash"
FAST_CHEAP_MODEL = "gemini-3.5-flash-lite"
DEFAULT_MODELS = (FLAGSHIP_MODEL, FAST_CHEAP_MODEL)
# Models that need responseMimeType=application/json even for zero_shot/few_shot
# (otherwise thinking can consume the budget and leave empty / non-JSON visible text).
FORCE_JSON_MIME_MODELS = (
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.1-pro-preview",
    "gemini-2.5-pro",
    "gemini-4-carbon",
)

SETTINGS = ("zero_shot", "few_shot", "structured")

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
# Plan default was 400; raised so visible JSON is not truncated when the API
# shares maxOutputTokens with thinking (3.5/3.6 flash hit MAX_TOKENS at 400).
# Note: API allows thinkingLevel XOR thinkingBudget — we use thinkingLevel only.
MAX_NEW_TOKENS = 1024
MAX_RETRIES = 8
# Pause between successful calls to reduce 429s on long runs (raised after Phase-1 429s)
INTER_CALL_SLEEP_S = 1.25


def mask_key(key: str) -> str:
    if not key:
        return "(empty)"
    if len(key) <= 4:
        return "****"
    return "****" + key[-4:]


def load_env() -> str:
    env_path = ROOT / ".env"
    # Prefer python-dotenv; fall back to manual parse if encoding is odd on Windows.
    loaded = False
    try:
        loaded = bool(load_dotenv(env_path))
    except UnicodeDecodeError:
        loaded = False
    if not loaded and env_path.exists():
        raw = env_path.read_bytes()
        text = None
        for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
            try:
                text = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        if text is not None:
            for line in text.splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                name, value = line.split("=", 1)
                name = name.strip()
                value = value.strip().strip('"').strip("'")
                if name and name not in os.environ:
                    os.environ[name] = value
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    if not key.strip():
        raise SystemExit(
            "[FAIL] GEMINI_API_KEY / GOOGLE_API_KEY missing. Set them in project-root .env"
        )
    return key.strip()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def system_and_user_from_example(ex: dict, system_prompt: str) -> tuple[str, str]:
    """Prefer frozen system_prompt.txt; fall back to example system message."""
    user = None
    embedded_system = None
    for m in ex.get("messages", []):
        role = m.get("role")
        if role == "system" and embedded_system is None:
            embedded_system = m.get("content", "")
        elif role == "user" and user is None:
            user = m.get("content", "")
    if user is None:
        raise ValueError(f"no user message for {ex.get('id')}")
    sys_text = system_prompt.strip() if system_prompt.strip() else (embedded_system or "")
    return sys_text, user


def label_schema_block(schema: dict) -> str:
    return (
        "Return ONLY a single JSON object matching this JSON Schema "
        "(additionalProperties false; enums exact):\n"
        + json.dumps(schema, ensure_ascii=False, indent=2)
    )


def gold_from_example(ex: dict) -> dict:
    for m in ex.get("messages", []):
        if m.get("role") == "assistant":
            return json.loads(m["content"])
    raise ValueError(f"no assistant gold for {ex.get('id')}")


def load_fewshot_examples() -> list[dict]:
    """Load the 5 fixed train examples (one per intent) from fewshot_ids.json."""
    meta = json.loads(FEWSHOT_IDS_PATH.read_text(encoding="utf-8"))
    id_map = meta.get("fewshot_ids") or {}
    wanted = list(id_map.values())
    train_path = ROOT / "data" / "sft" / "train.jsonl"
    by_id = {}
    for row in load_jsonl(train_path):
        eid = row.get("id")
        if eid in wanted:
            by_id[eid] = row
    missing = [i for i in wanted if i not in by_id]
    if missing:
        raise SystemExit(f"[FAIL] fewshot ids missing from train: {missing}")
    # Stable order: appointment → rx → billing → referral → insurance (dict order in json)
    return [by_id[i] for i in wanted]


def fewshot_block(examples: list[dict], system_prompt: str) -> str:
    parts = [
        "Few-shot examples from train (learn the label format; do not copy IDs):",
        "",
    ]
    for i, ex in enumerate(examples, 1):
        _sys, user_msg = system_and_user_from_example(ex, system_prompt)
        gold = gold_from_example(ex)
        parts.append(f"### Example {i}")
        parts.append(user_msg.strip())
        parts.append("Labels JSON:")
        parts.append(json.dumps(gold, ensure_ascii=False))
        parts.append("")
    return "\n".join(parts)


def build_user_content(
    user_transcript: str,
    schema: dict,
    setting: str,
    fewshots: list[dict] | None,
    system_prompt: str,
) -> str:
    chunks = []
    if setting == "few_shot" and fewshots:
        chunks.append(fewshot_block(fewshots, system_prompt))
        chunks.append("Transcript / case to label:")
        chunks.append(user_transcript.strip())
    else:
        chunks.append(user_transcript.strip())
    # Structured mode still gets schema text for identical contract; API also gets responseSchema.
    chunks.append("")
    chunks.append(label_schema_block(schema))
    return "\n".join(chunks)


def gemini_response_schema(schema: dict) -> dict:
    """Strip JSON Schema keys Gemini responseSchema rejects (e.g. additionalProperties)."""
    out = json.loads(json.dumps(schema))
    out.pop("additionalProperties", None)
    props = out.get("properties") or {}
    for _name, prop in props.items():
        if isinstance(prop, dict):
            prop.pop("additionalProperties", None)
            prop.pop("minLength", None)
            prop.pop("maxLength", None)
            items = prop.get("items")
            if isinstance(items, dict):
                items.pop("additionalProperties", None)
    return out


def thinking_level_for_model(model: str, thinking: str) -> str:
    """Map Phase-1 thinking setting to API thinkingLevel."""
    # Off/minimal default for Phase 1.
    # Models without MINIMAL (Gemini 4, 3.6+/3.7/3.8 flash): use LOW.
    if thinking in ("off", "minimal"):
        if model.startswith("gemini-4"):
            return "LOW"
        if model.startswith("gemini-3.8") or model.startswith("gemini-3.7"):
            return "LOW"
        if model.startswith("gemini-3.6") or model.startswith("gemini-3.5-flash"):
            # gemini-3.5-flash-lite accepts MINIMAL; plain 3.5-flash may prefer LOW.
            if model.endswith("-lite") or "flash-lite" in model:
                return "MINIMAL"
            return "LOW"
        return "MINIMAL"
    if thinking == "default":
        return ""  # omit → model default
    return thinking.upper()


def model_needs_json_mime(model: str, setting: str) -> bool:
    """Force application/json for models that otherwise emit empty/non-JSON visible text."""
    if setting == "structured":
        return True
    # Exact IDs only — do not let gemini-3.5-flash match gemini-3.5-flash-lite.
    return model in FORCE_JSON_MIME_MODELS


def setting_cache_key(setting: str, thinking: str, prompt_suffix: str = "") -> str:
    """Cache key so thinking=default does not collide with minimal/off.

    prompt_suffix (e.g. '_d8fix') isolates alternate system prompts from base caches.
    """
    if thinking in ("off", "minimal"):
        base = setting
    elif thinking == "default":
        base = f"{setting}_thinking_default"
    else:
        base = f"{setting}_thinking_{thinking.lower()}"
    return f"{base}{prompt_suffix}"


def prompt_cache_suffix(system_prompt_path: Path) -> str:
    """Derive cache/pred suffix from alternate system-prompt path (never mutates default)."""
    resolved = system_prompt_path.resolve()
    if resolved == DEFAULT_SYSTEM.resolve():
        return ""
    stem = system_prompt_path.stem
    if stem.endswith("_d8fix"):
        return "_d8fix"
    # Generic: strip leading system_prompt_ if present
    extra = stem
    prefix = "system_prompt_"
    if extra.startswith(prefix):
        extra = extra[len(prefix) :]
    elif extra == "system_prompt":
        return ""
    if not extra:
        return ""
    return f"_{extra}"


def cache_path(model: str, split: str, example_id: str, setting_key: str) -> Path:
    # setting is part of the file so zero_shot / few_shot / structured don't collide
    safe_model = model.replace("/", "_").replace(":", "_")
    return CACHE_ROOT / safe_model / split / f"{example_id}__{setting_key}.json"


def write_cache(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _strip_fenced_block(text: str) -> str:
    """Remove leading/trailing markdown fences without regex."""
    t = text.strip()
    if not t.startswith("```"):
        return t
    # Drop opening fence line (``` or ```json)
    nl = t.find("\n")
    if nl < 0:
        return t.strip("`").strip()
    t = t[nl + 1 :]
    # Drop closing fence if present
    close = t.rfind("```")
    if close >= 0:
        t = t[:close]
    return t.strip()


def _strip_think_blocks(text: str) -> str:
    """Remove <think>...</think> / <thought>...</thought> blocks via string find."""
    t = text
    for open_tag, close_tag in (
        ("<think>", "</think>"),
        ("<thought>", "</thought>"),
        ("<thinking>", "</thinking>"),
    ):
        while True:
            start = t.find(open_tag)
            if start < 0:
                break
            end = t.find(close_tag, start + len(open_tag))
            if end < 0:
                # Unclosed think block: drop from open tag to end
                t = t[:start]
                break
            t = t[:start] + t[end + len(close_tag) :]
    return t.strip()


def parse_json_obj(text: str):
    if not text or not text.strip():
        return None, "empty_response"
    cleaned = _strip_fenced_block(text)
    cleaned = _strip_think_blocks(cleaned)
    # Prefer fenced json body if still present mid-text
    fence = cleaned.find("```")
    if fence >= 0:
        cleaned = _strip_fenced_block(cleaned[fence:])
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end < 0 or end < start:
        return None, "no_json_object"
    try:
        return json.loads(cleaned[start : end + 1]), None
    except json.JSONDecodeError as e:
        return None, f"invalid_json: {e}"


def extract_text_and_usage(resp_json: dict) -> tuple[str, dict]:
    texts = []
    for cand in resp_json.get("candidates") or []:
        content = cand.get("content") or {}
        for part in content.get("parts") or []:
            if isinstance(part.get("text"), str):
                # Skip thought parts if present
                if part.get("thought") is True:
                    continue
                texts.append(part["text"])
    text = "\n".join(texts).strip()
    usage = resp_json.get("usageMetadata") or {}
    tokens = {
        "prompt_tokens": usage.get("promptTokenCount"),
        "candidates_tokens": usage.get("candidatesTokenCount"),
        "total_tokens": usage.get("totalTokenCount"),
        "thoughts_tokens": usage.get("thoughtsTokenCount"),
    }
    return text, tokens


def gemini_generate(
    api_key: str,
    model: str,
    system_prompt: str,
    user_content: str,
    thinking: str = "minimal",
    response_schema: dict | None = None,
    force_json_mime: bool = False,
    max_retries: int = MAX_RETRIES,
) -> dict:
    """One generateContent call with backoff. Returns a result dict (ok or error)."""
    url = f"{API_BASE}/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    gen_cfg: dict = {
        "temperature": 0.0,
        "maxOutputTokens": MAX_NEW_TOKENS,
    }
    level = thinking_level_for_model(model, thinking)
    # API accepts thinkingLevel XOR thinkingBudget — use level only.
    # Raised maxOutputTokens (1024) keeps room for visible JSON when thinking shares budget.
    if level:
        gen_cfg["thinkingConfig"] = {"thinkingLevel": level}
    if response_schema is not None:
        gen_cfg["responseMimeType"] = "application/json"
        gen_cfg["responseSchema"] = response_schema
    elif force_json_mime:
        # MIME only (no responseSchema) — keeps zero_shot/few_shot contract but forces JSON.
        gen_cfg["responseMimeType"] = "application/json"

    body = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_content}]}],
        "generationConfig": gen_cfg,
    }

    last_err = None
    for attempt in range(1, max_retries + 1):
        t0 = time.perf_counter()
        try:
            r = requests.post(url, headers=headers, json=body, timeout=300)
            latency_ms = int((time.perf_counter() - t0) * 1000)
            if r.status_code == 429 or r.status_code >= 500:
                last_err = f"http_{r.status_code}: {r.text[:400]}"
                # 429s need longer cool-downs than 5xx; free-tier spikes are common.
                if r.status_code == 429:
                    sleep_s = min(15 * (2 ** (attempt - 1)), 120)
                else:
                    sleep_s = min(2 ** attempt, 60)
                print(
                    f"[retry] attempt={attempt} status={r.status_code} "
                    f"sleep={sleep_s}s err={last_err[:120]}"
                )
                time.sleep(sleep_s)
                continue
            if r.status_code >= 400:
                return {
                    "ok": False,
                    "error": f"http_{r.status_code}: {r.text[:800]}",
                    "latency_ms": latency_ms,
                    "raw_text": "",
                    "prediction": None,
                    "parse_error": "api_error",
                    "tokens": {},
                    "http_status": r.status_code,
                    "attempt": attempt,
                }
            resp_json = r.json()
            text, tokens = extract_text_and_usage(resp_json)
            pred, parse_err = parse_json_obj(text)
            return {
                "ok": parse_err is None,
                "error": parse_err,
                "latency_ms": latency_ms,
                "raw_text": text,
                "prediction": pred,
                "parse_error": parse_err,
                "tokens": tokens,
                "http_status": r.status_code,
                "attempt": attempt,
                "response_meta": {
                    "finish_reason": ((resp_json.get("candidates") or [{}])[0]).get(
                        "finishReason"
                    ),
                },
            }
        except requests.RequestException as e:
            latency_ms = int((time.perf_counter() - t0) * 1000)
            last_err = f"request_exception: {e}"
            sleep_s = min(2 ** attempt, 60)
            print(f"[retry] attempt={attempt} exception sleep={sleep_s}s err={last_err[:120]}")
            time.sleep(sleep_s)
            continue

    return {
        "ok": False,
        "error": last_err or "unknown_failure",
        "latency_ms": None,
        "raw_text": "",
        "prediction": None,
        "parse_error": "api_error",
        "tokens": {},
        "http_status": None,
        "attempt": max_retries,
    }


def list_models_smoke(api_key: str) -> list[str]:
    url = f"{API_BASE}/models"
    r = requests.get(url, headers={"x-goog-api-key": api_key}, timeout=60)
    if r.status_code >= 400:
        raise SystemExit(f"[FAIL] list models http_{r.status_code}: {r.text[:400]}")
    names = []
    for m in r.json().get("models") or []:
        name = m.get("name") or ""
        # name like "models/gemini-4-carbon"
        if name.startswith("models/"):
            names.append(name[len("models/") :])
        elif name:
            names.append(name)
    return names


def run_smoke(api_key: str) -> int:
    print(f"[smoke] key={mask_key(api_key)}")
    names = list_models_smoke(api_key)
    for mid in DEFAULT_MODELS:
        present = mid in names
        print(f"[smoke] model_listed {mid}={present}")

    system_prompt = DEFAULT_SYSTEM.read_text(encoding="utf-8")
    schema = json.loads(DEFAULT_SCHEMA.read_text(encoding="utf-8"))
    # Tiny synthetic user turn — still uses identical prompt+schema contract.
    user = build_user_content(
        "Transcript:\nAgent: Hello, clinic front desk.\nCaller: Hi, I need to cancel my appointment tomorrow.\n"
        "Agent: Done, you're cancelled. Anything else?\nCaller: No thanks.",
        schema,
        setting="zero_shot",
        fewshots=None,
        system_prompt=system_prompt,
    )
    model = FAST_CHEAP_MODEL
    print(f"[smoke] calling {model} (1 request, thinking=minimal, maxOutputTokens={MAX_NEW_TOKENS})")
    result = gemini_generate(api_key, model, system_prompt, user, thinking="minimal")
    toks = result.get("tokens") or {}
    print(
        f"[smoke] ok={result.get('ok')} latency_ms={result.get('latency_ms')} "
        f"prompt_tokens={toks.get('prompt_tokens')} candidates_tokens={toks.get('candidates_tokens')} "
        f"parse_error={result.get('parse_error')}"
    )
    if result.get("prediction"):
        print(f"[smoke] intent={result['prediction'].get('intent')} outcome={result['prediction'].get('outcome')}")
    elif result.get("raw_text"):
        snippet = result["raw_text"][:200].replace("\n", " ")
        print(f"[smoke] raw_snippet={snippet}")
    else:
        print(f"[smoke] error={result.get('error')}")

    out = ROOT / "reports" / "pub" / "gemini_smoke.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    safe = {
        "date": time.strftime("%Y-%m-%d"),
        "key_masked": mask_key(api_key),
        "models_chosen": {
            "flagship": FLAGSHIP_MODEL,
            "fast_cheap": FAST_CHEAP_MODEL,
        },
        "models_listed_flagship": FLAGSHIP_MODEL in names,
        "models_listed_fast_cheap": FAST_CHEAP_MODEL in names,
        "smoke_model": model,
        "ok": result.get("ok"),
        "latency_ms": result.get("latency_ms"),
        "tokens": result.get("tokens"),
        "parse_error": result.get("parse_error"),
        "http_status": result.get("http_status"),
        "prediction": result.get("prediction"),
        "error": result.get("error") if not result.get("ok") else None,
        "note": "evaluation only; outputs must never be used for training",
    }
    out.write_text(json.dumps(safe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[smoke] wrote {out}")
    return 0 if result.get("http_status") == 200 else 1


def run_split(
    api_key: str,
    model: str,
    split: str,
    setting: str,
    thinking: str,
    limit: int,
    skip_cached: bool,
    system_prompt_path: Path | None = None,
) -> int:
    if setting not in SETTINGS:
        raise SystemExit(
            f"[FAIL] setting={setting} not supported; choose from {SETTINGS}"
        )

    gold_path = ROOT / "data" / "sft" / f"{split}.jsonl"
    if not gold_path.exists():
        raise SystemExit(f"[FAIL] missing gold: {gold_path}")

    prompt_path = system_prompt_path or DEFAULT_SYSTEM
    if not prompt_path.exists():
        raise SystemExit(f"[FAIL] missing system prompt: {prompt_path}")
    system_prompt = prompt_path.read_text(encoding="utf-8")
    prompt_suffix = prompt_cache_suffix(prompt_path)
    schema = json.loads(DEFAULT_SCHEMA.read_text(encoding="utf-8"))
    resp_schema = gemini_response_schema(schema) if setting == "structured" else None
    fewshots = load_fewshot_examples() if setting == "few_shot" else None
    setting_key = setting_cache_key(setting, thinking, prompt_suffix=prompt_suffix)

    rows = load_jsonl(gold_path)
    if limit > 0:
        rows = rows[:limit]

    pred_dir = ROOT / "reports" / "pub" / "preds"
    pred_dir.mkdir(parents=True, exist_ok=True)
    pred_out = pred_dir / f"gemini_{model}_{setting_key}_{split}_preds.jsonl"

    n_ok = 0
    n_fail = 0
    n_cached = 0
    sum_prompt = 0
    sum_cand = 0
    sum_total = 0
    sum_latency = 0
    n_latency = 0

    with pred_out.open("w", encoding="utf-8") as fout:
        for i, ex in enumerate(rows):
            eid = ex.get("id") or f"row_{i}"
            cpath = cache_path(model, split, eid, setting_key)
            if skip_cached and cpath.exists():
                cached = json.loads(cpath.read_text(encoding="utf-8"))
                n_cached += 1
                toks = cached.get("tokens") or {}
                if toks.get("prompt_tokens"):
                    sum_prompt += int(toks["prompt_tokens"])
                if toks.get("candidates_tokens"):
                    sum_cand += int(toks["candidates_tokens"])
                if toks.get("total_tokens"):
                    sum_total += int(toks["total_tokens"])
                if cached.get("latency_ms") is not None:
                    sum_latency += int(cached["latency_ms"])
                    n_latency += 1
                row_out = {
                    "id": eid,
                    "prediction": cached.get("prediction"),
                    "invalid": not cached.get("ok", False),
                    "error": cached.get("error") or cached.get("parse_error"),
                    "latency_ms": cached.get("latency_ms"),
                    "tokens": cached.get("tokens"),
                    "cached": True,
                    "model": model,
                    "setting": setting,
                    "setting_key": setting_key,
                    "thinking": thinking,
                    "split": split,
                }
                if cached.get("ok"):
                    n_ok += 1
                else:
                    n_fail += 1
                fout.write(json.dumps(row_out, ensure_ascii=False) + "\n")
                continue

            sys_text, user_msg = system_and_user_from_example(ex, system_prompt)
            user_content = build_user_content(
                user_msg, schema, setting, fewshots, system_prompt
            )
            force_mime = model_needs_json_mime(model, setting)
            result = gemini_generate(
                api_key,
                model,
                sys_text,
                user_content,
                thinking=thinking,
                response_schema=resp_schema,
                force_json_mime=force_mime and resp_schema is None,
            )
            cache_payload = {
                "id": eid,
                "model": model,
                "split": split,
                "setting": setting,
                "setting_key": setting_key,
                "thinking": thinking,
                "system_prompt_path": str(prompt_path.as_posix()),
                "prompt_suffix": prompt_suffix,
                "max_new_tokens": MAX_NEW_TOKENS,
                "temperature": 0.0,
                "structured": setting == "structured",
                "force_json_mime": force_mime,
                "evaluation_only": True,
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                **result,
            }
            write_cache(cpath, cache_payload)

            toks = result.get("tokens") or {}
            if toks.get("prompt_tokens"):
                sum_prompt += int(toks["prompt_tokens"])
            if toks.get("candidates_tokens"):
                sum_cand += int(toks["candidates_tokens"])
            if toks.get("total_tokens"):
                sum_total += int(toks["total_tokens"])
            if result.get("latency_ms") is not None:
                sum_latency += int(result["latency_ms"])
                n_latency += 1

            if result.get("ok"):
                n_ok += 1
            else:
                n_fail += 1
                print(f"[warn] {eid} fail: {result.get('error')}")

            row_out = {
                "id": eid,
                "prediction": result.get("prediction"),
                "invalid": not result.get("ok", False),
                "error": result.get("error") or result.get("parse_error"),
                "latency_ms": result.get("latency_ms"),
                "tokens": result.get("tokens"),
                "cached": False,
                "model": model,
                "setting": setting,
                "setting_key": setting_key,
                "thinking": thinking,
                "split": split,
            }
            fout.write(json.dumps(row_out, ensure_ascii=False) + "\n")
            if (i + 1) % 10 == 0 or (i + 1) == len(rows):
                print(
                    f"[{model}/{split}/{setting_key}] {i + 1}/{len(rows)} "
                    f"ok={n_ok} fail={n_fail} cached={n_cached}"
                )
            if INTER_CALL_SLEEP_S > 0:
                time.sleep(INTER_CALL_SLEEP_S)

    summary = {
        "model": model,
        "split": split,
        "setting": setting,
        "setting_key": setting_key,
        "thinking": thinking,
        "system_prompt_path": str(prompt_path.as_posix()),
        "prompt_suffix": prompt_suffix,
        "n": len(rows),
        "n_ok": n_ok,
        "n_fail": n_fail,
        "n_cached": n_cached,
        "token_totals": {
            "prompt_tokens": sum_prompt,
            "candidates_tokens": sum_cand,
            "total_tokens": sum_total,
        },
        "latency_ms_mean": (sum_latency / n_latency) if n_latency else None,
        "pred_path": str(pred_out.as_posix()),
        "cache_root": str((CACHE_ROOT / model.replace("/", "_") / split).as_posix()),
        "evaluation_only": True,
        "note": "Failed calls are kept as invalid rows; never dropped.",
    }
    summary_path = (
        ROOT / "reports" / "pub" / f"gemini_{model}_{setting_key}_{split}_summary.json"
    )
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    print(f"[done] preds={pred_out}")
    print(f"[done] summary={summary_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="GECX Phase 1 Gemini frontier eval")
    parser.add_argument("--smoke", action="store_true", help="1 API call + model list check")
    parser.add_argument("--split", default="test_iid", choices=["test_iid", "test_novel", "val"])
    parser.add_argument(
        "--setting",
        default="zero_shot",
        choices=list(SETTINGS),
        help="zero_shot | few_shot | structured",
    )
    parser.add_argument(
        "--model",
        default=FAST_CHEAP_MODEL,
        help=f"Gemini model id (default {FAST_CHEAP_MODEL}; flagship {FLAGSHIP_MODEL})",
    )
    parser.add_argument(
        "--thinking",
        default="minimal",
        help="minimal|off|default|LOW|MEDIUM|HIGH (Phase 1 default: minimal/off)",
    )
    parser.add_argument("--limit", type=int, default=0, help="0=all")
    parser.add_argument(
        "--no-skip-cached",
        action="store_true",
        help="Re-call even if cache file exists (overwrites cache)",
    )
    parser.add_argument(
        "--system-prompt",
        default=None,
        help="Path to system prompt (default: data/sft/system_prompt.txt). "
        "Alternate files (e.g. system_prompt_d8fix.txt) get a matching cache suffix.",
    )
    args = parser.parse_args()

    api_key = load_env()
    print(f"[env] GEMINI key loaded {mask_key(api_key)}")

    if args.smoke:
        return run_smoke(api_key)

    sys_prompt_path = Path(args.system_prompt) if args.system_prompt else None
    if sys_prompt_path is not None and not sys_prompt_path.is_absolute():
        sys_prompt_path = ROOT / sys_prompt_path

    return run_split(
        api_key=api_key,
        model=args.model,
        split=args.split,
        setting=args.setting,
        thinking=args.thinking,
        limit=args.limit,
        skip_cached=not args.no_skip_cached,
        system_prompt_path=sys_prompt_path,
    )


if __name__ == "__main__":
    raise SystemExit(main())
