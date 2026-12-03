#!/usr/bin/env python3
import json
import os
import sys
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
model = sys.argv[1] if len(sys.argv) > 1 else "gemini-3.8-flash"
print("model", model, flush=True)
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
body = {
    "contents": [{"role": "user", "parts": [{"text": 'Return JSON only: {"intent":"billing","secondary_intents":[],"outcome":"resolved","next_step":"none","next_step_clear":true,"sentiment":"neutral","disposition_code":"BILL_RESOLVED","summary":"ok"}'}]}],
    "generationConfig": {
        "temperature": 0,
        "maxOutputTokens": 512,
        "thinkingConfig": {"thinkingBudget": 0},
    },
}
req = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
print("requesting...", flush=True)
try:
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = resp.read().decode("utf-8")
except Exception as e:
    print("ERROR", type(e), e, flush=True)
    raise
payload = json.loads(raw)
print("keys", list(payload.keys()), flush=True)
cands = payload.get("candidates") or []
parts = (((cands[0] or {}).get("content") or {}).get("parts")) or [] if cands else []
text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
print("usage", payload.get("usageMetadata"), flush=True)
print("text", text[:500], flush=True)
