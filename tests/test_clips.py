#!/usr/bin/env python3
"""Tests unitaires clipping intelligent ANIMOT — comptés."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from clips import meilleurs_moments, verdict_bornes, probe

ok = []
def check(nom, cond):
    ok.append(bool(cond)); print(("OK " if cond else "ÉCHEC ") + nom)

# voix forte au milieu -> meilleur moment là, pas au début silencieux
energie = [0.0]*10 + [0.2]*25 + [0.0]*25
moments = meilleurs_moments(energie, [12, 18, 24], 60, 25, 3)
check("3 moments choisis", len(moments) == 3)
check("meilleur moment sur la voix", any(5 <= m[1] <= 15 for m in moments))
check("moments sans doublon", all(abs(a[1]-b[1]) >= 10 for i, a in enumerate(moments) for b in moments[i+1:]))
check("triés dans le temps", [m[1] for m in moments] == sorted(m[1] for m in moments))
v, _ = verdict_bornes([0.0]*60, 10, 25)
check("bornes calmes PROUVÉ", v == "PROUVÉ")
v, _ = verdict_bornes([0.2]*60, 10, 25)
check("bornes en pleine voix INCONNU", v == "INCONNU")
check("silence total ne crash pas", len(meilleurs_moments([0]*30, [], 30, 25, 3)) >= 1)

ici = os.path.join(os.path.dirname(__file__), "..")
carte = os.path.join(ici, "animot-fruits-cinema2050-en-carte-preuve.json")
if os.path.exists(carte):
    c = json.load(open(carte))
    check("carte de preuve 3 clips", len(c["clips"]) == 3)
    check("carte non publiée", "non publié" in c["statut"])
    for clip in c["clips"]:
        check(clip["fichier"] + " existe 20-30s",
              os.path.exists(os.path.join(ici, clip["fichier"])) and
              20 <= probe(os.path.join(ici, clip["fichier"])) <= 30)
print(f"{sum(ok)}/{len(ok)} vérifications clips")
sys.exit(0 if all(ok) else 1)
