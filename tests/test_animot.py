#!/usr/bin/env python3
"""ANIMOT counted checks: English first, animals + fruits/veggies + herbs/plants."""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ICI)
ok = []
def check(nom, cond):
    ok.append(bool(cond)); print(("OK " if cond else "ÉCHEC ") + nom)

EPISODES = [
    ("en animaux", "scenario_en", "voix-en", "animot-episode-1-en.mp4", 13),
    ("en fruits", "scenario_fruits_en", "voix-fruits-en", "animot-fruits-episode-1-en.mp4", 12),
    ("en plantes", "scenario_plantes_en", "voix-plantes-en", "animot-plantes-episode-1-en.mp4", 12),
    ("fr animaux", "scenario", "voix", "animot-episode-1.mp4", 13),
]
for nom, mod, voixdir, video, n in EPISODES:
    scenes = __import__(mod).SCENES
    check(f"{nom} {n} scènes", len(scenes) == n)
    check(f"{nom} scènes différentes", len({(s[2], s[3]) for s in scenes}) >= 10)
    check(f"{nom} deux personnages parlent", len({s[0] for s in scenes}) == 2)
    meta_path = os.path.join(ICI, voixdir, "meta.json")
    if os.path.exists(meta_path):
        meta = json.load(open(meta_path))
        check(f"{nom} meta {n} entrées", len(meta) == n)
        check(f"{nom} voix totale 35-60 s", 35 < sum(m["duree"] for m in meta) < 60)
        if all(os.path.exists(m["wav"]) for m in meta):
            check(f"{nom} voix wav > 10 Ko", all(os.path.getsize(m["wav"]) > 10000 for m in meta))
    chemin = os.path.join(ICI, video)
    if os.path.exists(chemin):
        check(f"{nom} vidéo > 1 Mo", os.path.getsize(chemin) > 1_000_000)
        probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-show_entries", "stream=codec_name,width,height",
            "-of", "json", chemin], text=True)
        p = json.loads(probe)
        check(f"{nom} durée 50-75 s", 50 < float(p["format"]["duration"]) < 75)
        check(f"{nom} 720x1280", any(s.get("width") == 720 and s.get("height") == 1280 for s in p["streams"]))
        check(f"{nom} h264 + aac", {s["codec_name"] for s in p["streams"]} == {"h264", "aac"})

html = open(os.path.join(ICI, "index.html")).read()
for mot in ["ANIMOT", 'lang="en"', "everything talks", "Fruits & veggies", "Herbs & plants",
            "animot-episode-1-en.mp4", "animot-fruits-episode-1-en.mp4",
            "animot-plantes-episode-1-en.mp4", "Living objects", "lang-fr",
            "social.js", "studio-engine.js", "voice-engine.js",
            "manifest.webmanifest", "Nothing is published without your yes"]:
    check(f"studio contient {mot}", mot in html)
wan = open(os.path.join(ICI, "wan.js")).read()
for mot in ["Ruby the strawberry", "Mimi the mint", "ESPACES_PUBLICS", "espacePersonnelValide"]:
    check(f"wan contient {mot}", mot in wan)
print(f"{sum(ok)}/{len(ok)} vérifications")
sys.exit(0 if all(ok) else 1)
