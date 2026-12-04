#!/usr/bin/env python3
"""Quick one-call quota probe for gemini-pro-latest vs 3.1-pro-preview."""
from __future__ import annotations

import json
import os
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
key = (os.environ.get("GEMINI_API_KEY") or "").strip()
print("key_len", len(key))

prompt = "Return only JSON: {\"ok\": true}"
for model in ("gemini-pro-latest", "gemini-3.1-pro-preview"):
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={key}"
    )
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.0,
            "maxOutputTokens": 64,
            "thinkingConfig": {"thinkingBudget": 128},
        },
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            print(model, "OK", resp.status)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")[:400]
        print(model, "FAIL", e.code, raw[:250])
