#!/usr/bin/env python3
import json
import os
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
url = f"https://generativelanguage.googleapis.com/v1beta/models?key={key}"
with urllib.request.urlopen(url, timeout=60) as r:
    data = json.loads(r.read().decode())
for m in sorted(data.get("models") or [], key=lambda x: x.get("name", "")):
    methods = m.get("supportedGenerationMethods") or []
    if "generateContent" not in methods:
        continue
    name = (m.get("name") or "").replace("models/", "")
    print(name)
