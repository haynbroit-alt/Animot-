#!/usr/bin/env python3
"""ANIMOT phone layout checks: beginner on a small screen must be able to type."""
from pathlib import Path

html = (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
checks = [
    ("media query phone", "@media (max-width:520px)" in html),
    ("idea field full row on phone", ".saisie input{order:-1;flex:1 1 100%" in html),
    ("create bigger than tools on phone", "#outils{flex:1}#creer{flex:2}" in html),
    ("tagline hidden on phone, no squeeze", "header small{display:none}" in html),
    ("touch targets 52px kept", "min-height:52px" in html),
    ("viewport fit cover", "viewport-fit=cover" in html),
]
for name, ok in checks:
    print(("OK " if ok else "FAIL ") + name)
assert all(ok for _, ok in checks)
print(f"{len(checks)}/{len(checks)} vérifications mobile")
