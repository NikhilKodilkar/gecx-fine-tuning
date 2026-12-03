#!/usr/bin/env python3
"""Probe Gemini Pro-tier IDs with Phase-1 zero-shot config. Never prints key."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "pub" / "cache" / "_smoke_probe" / "pro_tier_probe.json"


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


def main() -> int:
    load_dotenv(ROOT / ".env")
    key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if not key:
        raise SystemExit("missing GEMINI_API_KEY")
    print(f"key_len={len(key)}")

    system = (ROOT / "data" / "sft" / "system_prompt.txt").read_text(encoding="utf-8")
    schema = json.loads((ROOT / "data" / "sft" / "label_schema.json").read_text(encoding="utf-8"))
    row = json.loads(
        (ROOT / "data" / "sft" / "test_iid.jsonl").read_text(encoding="utf-8").splitlines()[0]
    )
    user = None
    for m in row["messages"]:
        if m.get("role") == "user":
            user = m["content"]
            break
    prompt = (
        system
        + "\n\nLabel schema (JSON Schema):\n"
        + json.dumps(schema, indent=2)
        + "\n\nTranscript to label:\n"
        + str(user)
        + "\n\nReturn only one JSON object matching the schema."
    )

    # Pro-tier requires thinking mode (budget 0 rejected). Try small budgets / levels.
    candidates = [
        ("gemini-3.1-pro-preview", {"thinkingBudget": 128}),
        ("gemini-3.1-pro-preview", {"thinkingLevel": "LOW"}),
        ("gemini-pro-latest", {"thinkingBudget": 128}),
        ("gemini-pro-latest", {"thinkingLevel": "LOW"}),
        ("gemini-2.5-pro", {"thinkingBudget": 128}),
    ]
    results = []
    for model, think_cfg in candidates:
        label = f"{model}__{json.dumps(think_cfg, sort_keys=True)}"
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={key}"
        )
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.0,
                "maxOutputTokens": 4096,
                "thinkingConfig": think_cfg,
            },
        }
        t0 = time.time()
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=180) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                status = resp.status
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", errors="replace")[:600]
            msg = raw
            try:
                msg = (json.loads(raw).get("error") or {}).get("message") or raw
            except json.JSONDecodeError:
                pass
            print(f"{label} FAIL status={e.code} err={msg[:250]}")
            results.append(
                {
                    "model": model,
                    "think_cfg": think_cfg,
                    "ok": False,
                    "status": e.code,
                    "error": msg[:800],
                    "ms": int((time.time() - t0) * 1000),
                }
            )
            continue
        except Exception as e:
            print(f"{label} FAIL transport={type(e).__name__}: {e}")
            results.append(
                {
                    "model": model,
                    "think_cfg": think_cfg,
                    "ok": False,
                    "error": f"{type(e).__name__}: {e}"[:500],
                    "ms": int((time.time() - t0) * 1000),
                }
            )
            continue

        texts = []
        for cand in payload.get("candidates") or []:
            for part in ((cand.get("content") or {}).get("parts") or []):
                if part.get("thought") is True:
                    continue
                if isinstance(part.get("text"), str):
                    texts.append(part["text"])
        text = "\n".join(texts).strip()
        start = text.find("{")
        end = text.rfind("}")
        parse_ok = False
        if start >= 0 and end > start:
            try:
                json.loads(text[start : end + 1])
                parse_ok = True
            except json.JSONDecodeError:
                parse_ok = False
        ms = int((time.time() - t0) * 1000)
        print(f"{label} OK status={status} parse={parse_ok} len={len(text)} ms={ms}")
        results.append(
            {
                "model": model,
                "think_cfg": think_cfg,
                "ok": True,
                "status": status,
                "parse_ok": parse_ok,
                "text_len": len(text),
                "ms": ms,
                "snippet": text[:200],
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
