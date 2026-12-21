#!/usr/bin/env python3
"""Verify PWA integrity, zero personal mentions, and clean service worker."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
checks = []
def ck(name, cond):
    checks.append((name, bool(cond)))
    print(("OK " if cond else "FAIL ") + name)

# 1. PWA files exist and are valid
icon = ROOT / "icon.svg"
ck("icon.svg exists", icon.exists() and "<svg" in icon.read_text(encoding="utf-8"))
manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
ck("manifest has name + icon.svg", bool(manifest.get("name")) and manifest["icons"][0]["src"] == "icon.svg")
sw = (ROOT / "sw.js").read_text(encoding="utf-8")
for asset in ["studio-engine.js", "voice-engine.js", "icon.svg", "/api/"]:
    ck(f"sw.js handles {asset}", asset in sw)

# 2. Zero broken hardcoded mp4 src on initial <video>
html = (ROOT / "index.html").read_text(encoding="utf-8")
ck("no eager broken mp4 src on video tag", 'id="lecteur" controls playsinline preload="metadata" hidden' in html)
ck("favicon links icon.svg", 'href="icon.svg"' in html)

# 3. Zero personal mentions across all tracked text files
forbidden = re.compile(r"lhassan|charfa|19891501", re.IGNORECASE)
hits = []
for p in ROOT.rglob("*"):
    if ".git" in p.parts or p.is_dir() or p.suffix in (".png", ".jpg", ".mp4", ".wav", ".webp"):
        continue
    if p.name == "test_privacy_and_pwa.py":
        continue
    try:
        txt = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    if forbidden.search(txt):
        hits.append(str(p.relative_to(ROOT)))
ck("zero personal mentions (Lhassan/Charfa/19891501)", len(hits) == 0)
if hits:
    print("HITS:", hits)

print(f"{sum(c for _, c in checks)}/{len(checks)} vérifications PWA & confidentialité")
assert all(c for _, c in checks)
