#!/usr/bin/env python3
"""ANIMOT radical simplicity: beginner understands in one second.
Surface = cartoon + one line + idea + Tools + Create. Everything else
hides behind a 4-choice menu, one panel at a time."""
import re
from pathlib import Path

html = (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
body = html.split("<body>")[1].split("<script src=")[0]
# Visible words on the resting surface (drawer closed): header + main + bottom bar.
surface = body.split('class="tiroir"')[0] + body.split('class="saisie"')[1]
surface_text = re.sub(r"<[^>]+>", " ", surface)
surface_words = [w for w in surface_text.split() if w not in ("EN", "FR", "+")]

checks = [
    ("one short instruction EN", 'consigne:"Write your idea. Touch Create."' in html),
    ("one short instruction FR", 'consigne:"Écris ton idée. Touche Créer."' in html),
    ("resting surface under 12 words", len(surface_words) < 12),
    ("bottom bar: idea + tools + create only",
     body.count('class="saisie"') == 1 and 'id="plus"' not in body),
    ("tools menu has exactly 4 choices",
     len(re.findall(r'<button data-panel="p-(qui|videos|images|plus)" id="m-', body)) == 4),
    ("buzz and WAN buried under More",
     'id="m-buzz"' in body and 'id="m-wan"' in body
     and body.index('id="p-plus"') < body.index('id="m-buzz"')),
    ("one panel at a time", "function montrer(id)" in html
     and '.panneau{display:none}' in html and '.panneau.visible{display:block}' in html),
    ("every panel has a back button", body.count('class="retour"') >= 6),
    ("no long explanation paragraphs left",
     all(len(s) < 170 for s in re.findall(r'(?:buzzText|assemblageText|wanText):"([^"]+)"', html))),
    ("social texts behind copy buttons, not displayed",
     "data-copie" in html and "plateformes.map(([nom,texte]" not in html),
    ("create opens one result panel", 'ouvrirTiroir("p-resultat")' in html),
    ("drawer capped, centre stays free", "max-height:48dvh" in html),
    ("video smaller, centre breathes", "width:min(230px,64vw)" in html),
]
for name, ok in checks:
    print(("OK " if ok else "FAIL ") + name)
assert all(ok for _, ok in checks), [n for n, ok in checks if not ok]
print(f"{len(checks)}/{len(checks)} vérifications simplicité")
