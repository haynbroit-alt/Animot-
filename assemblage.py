#!/usr/bin/env python3
"""ANIMOT assemblage d'images — au lieu de créer des vidéos, assembler des
images légalement libres en une belle vidéo 1 à 3 minutes.

Images : Wikimedia Commons uniquement, licence lue dans les métadonnées
officielles de chaque fichier et vérifiée avant téléchargement.
Acceptées : CC0, domaine public, CC BY (crédit complet gardé).
Refusées : NC, ND, SA, GFDL, inconnue — jamais utilisées.
Assemblage : ordre, zoom lent cinéma (Ken Burns), fond flou assorti,
transitions fondu, voix Kokoro-82M Apache-2.0, sous-titres brûlés,
musique originale générée en code, vertical 720x1280 réseaux sociaux.
Carte de preuve JSON : chaque image, auteur, licence, lien, crédit.

Usage : python3 assemblage.py [minutes=1] [lang=en]
La voix utilise le venv Kokoro existant ; sans lui, sous-titres + musique.
"""
import hashlib, json, math, os, re, struct, subprocess, sys
import urllib.parse, urllib.request, wave

BASE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE, "images-libres")
UA = {"User-Agent": "ANIMOT/1.0 (assemblage images libres; github haynbroit-alt/Animot-)"}

# (requête Commons, phrase dite et sous-titrée) — anglais d'abord.
SCENES_EN = [
    ("sunrise meadow", "Good morning! The garden is waking up."),
    ("sunflower field", "Sunny the sunflower opens his big golden eyes."),
    ("lemon fruit", "Leo the lemon shines like a little sun."),
    ("bee flower", "The bee arrives. Breakfast is served!"),
    ("lavender field", "Mimi the mint breathes the lavender wind."),
    ("red apple fruit", "Ruby dreams of becoming the reddest apple."),
    ("orange fruit", "The oranges roll in, laughing together."),
    ("mint leaves", "Fresh mint whispers: drink some water, friends."),
    ("herb garden", "Every herb has a song. Listen closely."),
    ("butterfly flower", "A butterfly writes a letter in the air."),
    ("ocean sunset", "The day says thank you to the sky."),
    ("sunflower field blue sky", "Tomorrow, the garden will sing again."),
]
SCENES_FR = [
    ("sunrise meadow", "Bonjour ! Le jardin se réveille."),
    ("sunflower field", "Sunny le tournesol ouvre ses grands yeux dorés."),
    ("lemon fruit", "Leo le citron brille comme un petit soleil."),
    ("bee flower", "L'abeille arrive. Le petit déjeuner est servi !"),
    ("lavender field", "Mimi la menthe respire le vent de lavande."),
    ("red apple fruit", "Ruby rêve de devenir la pomme la plus rouge."),
    ("orange fruit", "Les oranges roulent en riant ensemble."),
    ("mint leaves", "La menthe fraîche murmure : buvez de l'eau, les amis."),
    ("herb garden", "Chaque herbe a une chanson. Écoute bien."),
    ("butterfly flower", "Un papillon écrit une lettre dans l'air."),
    ("ocean sunset", "Le jour dit merci au ciel."),
    ("sunflower field blue sky", "Demain, le jardin chantera encore."),
]
TRANSITIONS = ["fade", "smoothleft", "circleopen", "fadeblack", "slideup", "dissolve"]
# Requêtes de secours si la première ne donne aucune image libre vérifiée.
SECOURS = {"sunflower field": ["sunflower", "sunflowers", "Helianthus annuus"],
           "bee flower": ["bee", "honey bee", "Apis mellifera"],
           "red apple fruit": ["apple fruit", "red apple", "Malus domestica"],
           "mint leaves": ["mint plant", "Mentha", "peppermint"],
           "herb garden": ["herbs", "rosemary plant", "basil plant"],
           "butterfly flower": ["butterfly", "butterflies"],
           "ocean sunset": ["sunset sea", "sunset beach"],
           "sunrise meadow": ["sunrise field", "sunrise"],
           "lavender field": ["lavender", "Lavandula"],
           "orange fruit": ["oranges", "Citrus sinensis"],
           "lemon fruit": ["lemon", "Citrus limon"],
           "sunflower field blue sky": ["sunflower sky", "sunflowers field"]}

def licence_ok(lic):
    """Vérification licence : CC0 / domaine public / CC BY seulement."""
    l = (lic or "").strip().lower()
    if not l or "nc" in l or "nd" in l or "-sa" in l or "share" in l or "gfdl" in l:
        return False
    return l.startswith("cc0") or "public domain" in l or bool(re.match(r"cc by( \d|/|$)", l))

def credit_line(img):
    return " · ".join(x for x in [img.get("titre", ""), img.get("auteur", ""),
                                  img.get("licence", ""), img.get("page", "")] if x)

def plan_assemblage(images, minutes):
    """Plan exact : ordre, secondes par image, zoom, transition. Total borné 1-3 min."""
    secs = min(180, max(60, int(minutes or 1) * 60))
    n = max(1, len(images))
    base, reste = divmod(secs, n)
    plan, at = [], 0
    for i, img in enumerate(images):
        d = base + (1 if i < reste else 0)
        plan.append({"ordre": i + 1, "titre": img.get("titre", ""), "debut_s": at,
                     "secondes": d, "zoom": "avant" if i % 2 == 0 else "arriere",
                     "transition": TRANSITIONS[i % len(TRANSITIONS)],
                     "licence": img.get("licence", ""), "credit": credit_line(img)})
        at += d
    return plan

def _get_json(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))

def chercher_image(query, deja_vues):
    """Première image Commons libre vérifiée, assez grande, jamais un doublon."""
    params = {"action": "query", "format": "json", "generator": "search",
              "gsrsearch": f"filetype:bitmap {query}", "gsrnamespace": "6", "gsrlimit": "30",
              "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": "1080"}
    data = _get_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(),
                   key=lambda p: p.get("index", 99))
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        lic = (em.get("LicenseShortName", {}) or {}).get("value", "")
        titre = p.get("title", "")
        if titre in deja_vues or not licence_ok(lic):
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if (ii.get("width") or 0) < 900 or (ii.get("height") or 0) < 600:
            continue
        auteur = re.sub("<[^>]+>", "", (em.get("Artist", {}) or {}).get("value", ""))
        auteur = re.sub(r"\s+", " ", auteur).strip()[:80] or "auteur Commons"
        return {"titre": titre.replace("File:", ""), "auteur": auteur, "licence": lic,
                "page": ii.get("descriptionurl", ""), "url": ii.get("thumburl") or ii.get("url"),
                "largeur": ii.get("width"), "hauteur": ii.get("height"), "requete": query}
    return None

def telecharger(img, dest):
    req = urllib.request.Request(img["url"], headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())
    return os.path.getsize(dest)

def voix_kokoro(phrases, lang, dossier):
    """Voix par phrase via le venv Kokoro ; retourne [(wav, duree)] ou None."""
    venv = os.path.expanduser("~/workspace/tools/kokoro/venv/bin/python")
    if not os.path.exists(venv):
        return None
    script = os.path.join(dossier, "dire.py")
    with open(script, "w") as f:
        f.write(
            "import json,sys\n"
            "from kokoro_onnx import Kokoro\nimport soundfile as sf\n"
            "phrases=json.load(open(sys.argv[1])); lang=sys.argv[2]; out=sys.argv[3]\n"
            "k=Kokoro('/home/hatch/workspace/tools/kokoro/kokoro-v1.0.onnx',"
            "'/home/hatch/workspace/tools/kokoro/voices-v1.0.bin')\n"
            "voice,code=('af_heart','en-us') if lang=='en' else ('ff_siwis','fr-fr')\n"
            "meta=[]\n"
            "for i,t in enumerate(phrases):\n"
            "    s,sr=k.create(t,voice=voice,speed=0.98,lang=code)\n"
            "    p=f'{out}/voix-{i:02d}.wav'; sf.write(p,s,sr,subtype='PCM_16')\n"
            "    meta.append({'wav':p,'duree':round(len(s)/sr,3)})\n"
            "json.dump(meta,open(f'{out}/voix-meta.json','w'))\n")
    entree = os.path.join(dossier, "phrases.json")
    json.dump(phrases, open(entree, "w"), ensure_ascii=False)
    subprocess.check_call([venv, script, entree, lang, dossier])
    meta = json.load(open(os.path.join(dossier, "voix-meta.json")))
    return [(m["wav"], m["duree"]) for m in meta]

def musique_originale(duree, dest, sr=44100):
    """Nappe douce originale en code : accords lents, aucun droit tiers."""
    accords = [(261.63, 329.63, 392.00), (220.00, 261.63, 329.63),
               (174.61, 220.00, 261.63), (196.00, 246.94, 293.66)]
    frames = bytearray()
    for n in range(int(duree * sr)):
        t = n / sr
        accord = accords[int(t // 4) % len(accords)]
        fondu = min(1.0, (t % 4) / 0.8, (4 - t % 4) / 0.8)
        v = sum(math.sin(2 * math.pi * f * t) for f in accord) / 3
        v += 0.35 * math.sin(2 * math.pi * accord[0] * 2 * t + 0.6 * math.sin(2 * math.pi * 0.25 * t))
        e = int(max(-1, min(1, v * 0.16 * fondu)) * 32767)
        frames += struct.pack("<hh", e, e)
    with wave.open(dest, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(bytes(frames))
    return dest

def ass_sous_titres(phrases, debuts, durees, dest):
    def ts(s):
        return f"{int(s//3600)}:{int(s//60)%60:02d}:{s%60:05.2f}"
    lignes = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 720", "PlayResY: 1280", "",
              "[V4+ Styles]",
              "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, MarginL, MarginR, MarginV, Outline, Shadow",
              "Style: ANIMOT,DejaVu Sans,44,&H00FFFFFF,&H0014100A,&H90000000,-1,2,36,36,120,3,1", "",
              "[Events]", "Format: Layer, Start, End, Style, Text"]
    for phrase, d, duree in zip(phrases, debuts, durees):
        lignes.append(f"Dialogue: 0,{ts(d+0.15)},{ts(d+duree-0.1)},ANIMOT,{phrase}")
    with open(dest, "w") as f:
        f.write("\n".join(lignes) + "\n")
    return dest

def assembler(minutes=1, lang="en"):
    scenes = SCENES_EN if lang == "en" else SCENES_FR
    os.makedirs(IMG_DIR, exist_ok=True)
    images, phrases, vues = [], [], set()
    for query, phrase in scenes:
        img = chercher_image(query, vues)
        for secours in SECOURS.get(query, []):
            if img: break
            img = chercher_image(secours, vues)
        if not img:
            print("aucune image libre vérifiée pour:", query); continue
        vues.add(img["titre"])
        dest = os.path.join(IMG_DIR, f"{len(images):02d}.jpg")
        img["fichier"] = dest; img["octets"] = telecharger(img, dest)
        img["phrase"] = phrase
        images.append(img); phrases.append(phrase)
        print(len(images), img["titre"], "|", img["licence"], "|", img["auteur"])
    if len(images) < 6:
        raise SystemExit(f"pas assez d'images libres vérifiées: {len(images)}")
    plan = plan_assemblage(images, minutes)
    total = sum(p["secondes"] for p in plan)
    travail = os.path.join(BASE, "assemblage-travail"); os.makedirs(travail, exist_ok=True)
    voix = voix_kokoro(phrases, lang, travail)
    # Segments vidéo : fond flou assorti + image nette, zoom lent cinéma.
    segments = []
    for i, (img, p) in enumerate(zip(images, plan)):
        seg = os.path.join(travail, f"seg-{i:02d}.mp4")
        duree_seg = p["secondes"] + (0.6 * (len(plan) - 1) if i == len(plan) - 1 else 0)
        frames = int(duree_seg * 24)
        # Zoom lent cinéma : échelle animée image par image, recadrée au centre.
        if p["zoom"] == "avant":
            zoom = f"scale=w='720*(1+0.16*t/{duree_seg})':h='1280*(1+0.16*t/{duree_seg})':eval=frame,crop=720:1280"
        else:
            zoom = f"scale=w='720*(1.16-0.16*t/{duree_seg})':h='1280*(1.16-0.16*t/{duree_seg})':eval=frame,crop=720:1280"
        vf = (f"[0:v]split=2[bg][fg];"
              f"[bg]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
              f"gblur=sigma=42,eq=brightness=-0.08:saturation=1.15[fond];"
              f"[fg]scale=1080:1920:force_original_aspect_ratio=decrease[nette];"
              f"[fond][nette]overlay=(W-w)/2:(H-h)/2,{zoom},"
              f"eq=saturation=1.12:contrast=1.04,vignette=PI/5,format=yuv420p[v]")
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img["fichier"],
                               "-filter_complex", vf, "-map", "[v]", "-t", str(duree_seg), "-r", "24",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", seg])
        segments.append(seg)
    # Transitions fondu enchaîné entre segments.
    entrees = []
    for s in segments:
        entrees += ["-i", s]
    filtres, courant, offset = [], "[0:v]", 0
    for i in range(1, len(segments)):
        offset += plan[i - 1]["secondes"] - 0.6
        trans = TRANSITIONS[i % len(TRANSITIONS)]
        filtres.append(f"{courant}[{i}:v]xfade=transition={trans}:duration=0.6:offset={offset:.2f}[x{i}]")
        courant = f"[x{i}]"
    duree_video = float(total)  # fondus absorbés par le dernier segment
    debuts, at = [], 0.0
    for p in plan:
        debuts.append(at); at += p["secondes"] - 0.6
    ass = ass_sous_titres(phrases, debuts, [p["secondes"] for p in plan],
                          os.path.join(travail, "sous-titres.ass"))
    filtres.append(f"{courant}subtitles={ass}:fontsdir=/usr/share/fonts[vout]")
    musique = musique_originale(duree_video, os.path.join(travail, "musique.wav"))
    sortie = os.path.join(BASE, f"animot-assemblage-images-{lang}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error"] + entrees + ["-i", musique]
    audio_filtres = [f"[{len(segments)}:a]volume=0.55[mus]"]
    if voix:
        for wav, _ in voix:
            cmd += ["-i", wav]
        delais = []
        for i, (wav, _) in enumerate(voix):
            ms = int((debuts[i] + 0.35) * 1000)
            audio_filtres.append(f"[{len(segments)+1+i}:a]adelay={ms}:all=1[v{i}]")
            delais.append(f"[v{i}]")
        audio_filtres.append("".join(delais) +
            f"amix=inputs={len(voix)}:normalize=0,volume=1.6[voix]")
        audio_filtres.append("[mus][voix]amix=inputs=2:normalize=0,"
                             "loudnorm=I=-14:TP=-1.5[aout]")
    else:
        audio_filtres.append("[mus]loudnorm=I=-14:TP=-1.5[aout]")
    cmd += ["-filter_complex", ";".join(filtres + audio_filtres),
            "-map", "[vout]", "-map", "[aout]", "-t", f"{duree_video:.2f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", sortie]
    subprocess.check_call(cmd)
    carte = {"projet": "ANIMOT assemblage d'images", "langue": lang,
             "duree_s": round(duree_video, 1), "format": "720x1280 vertical 9:16",
             "methode": "images libres assemblées, zoom lent, transitions cinéma, "
                        "voix Kokoro-82M Apache-2.0, musique originale en code",
             "images": [{k: img[k] for k in ("titre", "auteur", "licence", "page", "phrase")}
                        for img in images],
             "credits": [credit_line(img) for img in images],
             "plan": plan, "statut": "brouillon préparé, non publié",
             "sha256_16": hashlib.sha256(open(sortie, "rb").read()).hexdigest()[:16]}
    carte_path = os.path.join(BASE, f"animot-assemblage-images-{lang}-carte-preuve.json")
    json.dump(carte, open(carte_path, "w"), ensure_ascii=False, indent=2)
    print("vidéo:", sortie, round(duree_video, 1), "s | images:", len(images))
    print("carte de preuve:", carte_path)
    return sortie, carte

if __name__ == "__main__":
    assembler(int(sys.argv[1]) if len(sys.argv) > 1 else 1,
              sys.argv[2] if len(sys.argv) > 2 else "en")
