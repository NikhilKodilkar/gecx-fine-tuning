#!/usr/bin/env python3
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
models = sys.argv[1:] or [
    "gemini-flash-latest",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-pro-latest",
    "gemini-3.1-pro-preview",
]
prompt = (
    'Return JSON only with keys intent,secondary_intents,outcome,next_step,'
    'next_step_clear,sentiment,disposition_code,summary. '
    'Example values: intent=billing, outcome=resolved, next_step=none, '
    'next_step_clear=true, sentiment=neutral, disposition_code=BILL_RESOLVED, '
    'secondary_intents=[], summary="ok".'
)

for model in models:
    print("===", model, flush=True)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    for label, gen in [
        ("plain", {"temperature": 0, "maxOutputTokens": 512}),
        (
            "think0",
            {
                "temperature": 0,
                "maxOutputTokens": 512,
                "thinkingConfig": {"thinkingBudget": 0},
            },
        ),
    ]:
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": gen,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            cands = payload.get("candidates") or []
            parts = (((cands[0] or {}).get("content") or {}).get("parts")) or [] if cands else []
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
            usage = payload.get("usageMetadata") or {}
            print(
                f"  {label}: OK thoughts={usage.get('thoughtsTokenCount')} "
                f"cand={usage.get('candidatesTokenCount')} text={text[:120]!r}",
                flush=True,
            )
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", errors="replace")[:240]
            print(f"  {label}: HTTP {e.code} {err}", flush=True)
        except Exception as e:
            print(f"  {label}: ERR {e}", flush=True)
