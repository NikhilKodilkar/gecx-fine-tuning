#!/usr/bin/env python3
"""One-shot probe: which Gemini IDs return parseable JSON for Phase 1."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "pub" / "cache" / "_smoke_probe"


def call_one(key: str, model: str, system: str, user_content: str, tl, force_json, max_tokens):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    gen = {"temperature": 0.0, "maxOutputTokens": max_tokens}
    if tl is not None:
        gen["thinkingConfig"] = {"thinkingLevel": tl}
    if force_json:
        gen["responseMimeType"] = "application/json"
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user_content}]}],
        "generationConfig": gen,
    }
    t0 = time.perf_counter()
    try:
        r = requests.post(
            url,
            headers={"Content-Type": "application/json", "x-goog-api-key": key},
            json=body,
            timeout=120,
        )
        ms = int((time.perf_counter() - t0) * 1000)
        try:
            payload = r.json()
        except Exception:
            payload = {"raw": r.text[:2000]}
        return r.status_code, ms, payload, None
    except requests.RequestException as e:
        ms = int((time.perf_counter() - t0) * 1000)
        return None, ms, {}, str(e)


def summarize(status, ms, payload, transport_err):
    summary = {"status": status, "ms": ms}
    if transport_err:
        summary["error"] = f"transport: {transport_err[:300]}"
        return summary
    if status is None or status >= 400:
        summary["error"] = ((payload.get("error") or {}).get("message") or "")[:300]
        return summary
    cands = payload.get("candidates") or []
    texts = []
    thought_lens = []
    for cand in cands:
        for part in ((cand.get("content") or {}).get("parts") or []):
            if part.get("thought") is True:
                thought_lens.append(len(part.get("text") or ""))
                continue
            if isinstance(part.get("text"), str):
                texts.append(part["text"])
    text = "\n".join(texts).strip()
    start = text.find("{")
    end = text.rfind("}")
    parse_ok = False
    parse_err = None
    if start >= 0 and end > start:
        try:
            json.loads(text[start : end + 1])
            parse_ok = True
        except json.JSONDecodeError as e:
            parse_err = str(e)
    else:
        parse_err = "no_json_object"
    summary.update(
        {
            "finish": (cands[0].get("finishReason") if cands else None),
            "text_len": len(text),
            "thought_lens": thought_lens,
            "parse_ok": parse_ok,
            "parse_err": parse_err,
            "usage": payload.get("usageMetadata"),
            "snippet": text[:240],
        }
    )
    return summary


def main() -> int:
    load_dotenv(ROOT / ".env")
    key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if not key:
        raise SystemExit("missing key")

    system = (ROOT / "data" / "sft" / "system_prompt.txt").read_text(encoding="utf-8")
    schema = json.loads((ROOT / "data" / "sft" / "label_schema.json").read_text(encoding="utf-8"))
    row = json.loads((ROOT / "data" / "sft" / "test_iid.jsonl").read_text(encoding="utf-8").splitlines()[0])
    user = None
    for m in row["messages"]:
        if m.get("role") == "user":
            user = m["content"]
            break
    schema_block = (
        "Return ONLY a single JSON object matching this JSON Schema "
        "(additionalProperties false; enums exact):\n"
        + json.dumps(schema, ensure_ascii=False, indent=2)
    )
    user_content = user.strip() + "\n\n" + schema_block
    OUT.mkdir(parents=True, exist_ok=True)

    # Prioritize recovering a workable flagship; flash-lite already proven.
    candidates = [
        ("gemini-3.8-flash", "LOW", True, 400),
        ("gemini-3.8-flash", None, True, 400),
        ("gemini-3.7-flash", "LOW", True, 400),
        ("gemini-3.6-flash", "LOW", True, 400),
        ("gemini-3.5-flash", "LOW", True, 400),
        ("gemini-2.5-pro", None, True, 400),
        ("gemini-3.1-pro-preview", "LOW", True, 400),
        ("gemini-2.5-flash", "MINIMAL", True, 400),
        ("gemini-4-carbon", "LOW", True, 400),
        ("gemini-3.5-flash-lite", "MINIMAL", False, 400),
    ]

    results = []
    for model, tl, force_json, max_tokens in candidates:
        label = f"{model}__tl={tl}__json={force_json}__mt={max_tokens}"
        print(f"CALL {label}", flush=True)
        status, ms, payload, terr = call_one(key, model, system, user_content, tl, force_json, max_tokens)
        summary = summarize(status, ms, payload, terr)
        summary["label"] = label
        if summary.get("error"):
            print(f"  FAIL {summary['error']}", flush=True)
        else:
            print(
                f"  ok parse={summary.get('parse_ok')} finish={summary.get('finish')} "
                f"text_len={summary.get('text_len')} thoughts={summary.get('thought_lens')} ms={ms}",
                flush=True,
            )
            if summary.get("snippet"):
                print(f"  snippet={summary['snippet'][:180]!r}", flush=True)
        out_path = OUT / f"{label.replace('/', '_')}.json"
        out_path.write_text(
            json.dumps({"summary": summary, "payload": payload}, ensure_ascii=False, indent=2)[:250000]
            + "\n",
            encoding="utf-8",
        )
        results.append(summary)
        time.sleep(1.0)

    summary_path = ROOT / "reports" / "pub" / "gemini_model_probe.json"
    summary_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
