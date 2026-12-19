#!/usr/bin/env python3
"""ANIMOT voices, free — Kokoro-82M Apache-2.0.
Usage: voix.py [en|fr] [animaux|fruits]   (default: en animaux, English first)
EN voices: am_puck / af_heart (Apache-2.0). FR: ff_siwis (SIWIS CC BY 4.0, credit)."""
import importlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
CAST = sys.argv[2] if len(sys.argv) > 2 else "animaux"
assert LANG in ("en", "fr") and CAST in ("animaux", "fruits", "plantes")
MOD = {("en", "animaux"): "scenario_en", ("fr", "animaux"): "scenario",
       ("en", "fruits"): "scenario_fruits_en", ("fr", "fruits"): "scenario_fruits_fr",
       ("en", "plantes"): "scenario_plantes_en", ("fr", "plantes"): "scenario_plantes_fr"}[(LANG, CAST)]
SCENES = importlib.import_module(MOD).SCENES
if LANG == "en":
    VOICES = {"nilo": ("am_puck", "en-us", 1.05), "piu": ("af_heart", "en-us", 0.95),
              "ruby": ("af_bella", "en-us", 1.06), "leo": ("am_puck", "en-us", 0.98),
              "mimi": ("af_sarah", "en-us", 1.06), "sunny": ("am_fenrir", "en-us", 0.97)}
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       {"animaux": "voix-en", "fruits": "voix-fruits-en", "plantes": "voix-plantes-en"}[CAST])
else:
    VOICES = {p: ("ff_siwis", "fr-fr", s) for p, s in
              [("nilo", 1.08), ("piu", 0.92), ("ruby", 1.1), ("leo", 0.98),
               ("mimi", 1.12), ("sunny", 0.95)]}
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       {"animaux": "voix", "fruits": "voix-fruits-fr", "plantes": "voix-plantes-fr"}[CAST])
from kokoro_onnx import Kokoro
import soundfile as sf

BASE = "/home/hatch/workspace/tools/kokoro"
os.makedirs(OUT, exist_ok=True)
k = Kokoro(f"{BASE}/kokoro-v1.0.onnx", f"{BASE}/voices-v1.0.bin")
meta = []
for i, (perso, texte, decor, action, acc) in enumerate(SCENES):
    voice, lang, speed = VOICES[perso]
    samples, sr = k.create(texte, voice=voice, speed=speed, lang=lang)
    path = os.path.join(OUT, f"{i:02d}-{perso}.wav")
    sf.write(path, samples, sr, subtype="PCM_16")
    duree = len(samples) / sr
    meta.append({"i": i, "perso": perso, "texte": texte, "decor": decor,
                 "action": action, "acc": acc, "wav": path, "duree": round(duree, 3),
                 "lang": LANG, "cast": CAST, "voice": voice})
    print(i, perso, voice, round(duree, 2), "s")
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False, indent=1)
print("total voix", LANG, CAST, round(sum(m["duree"] for m in meta), 2), "s")
