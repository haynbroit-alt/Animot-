#!/usr/bin/env python3
"""ANIMOT moteur — dessin animé animaux qui parlent, 100 % local, zéro dépense.
Personnages originaux dessinés en code (calques), bouche pilotée par l'enveloppe
de la voix (RMS image par image), décors en couches, sous-titres brûlés,
musique originale générée en code. Rendu en flux vers FFmpeg (RAM basse)."""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 720, 1280, 12
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_TITRE = ImageFont.truetype(FONT, 64)
F_SOUS = ImageFont.truetype(FONT, 40)
F_NOM = ImageFont.truetype(FONT, 34)

DECORS = {  # ciel haut, ciel bas, sol, colline
    "aube":    ((255, 183, 120), (255, 226, 170), (92, 160, 92), (70, 135, 80)),
    "foret":   ((140, 210, 235), (220, 245, 220), (70, 150, 80), (52, 120, 66)),
    "colline": ((120, 200, 245), (215, 242, 255), (105, 185, 95), (80, 155, 78)),
    "riviere": ((110, 195, 240), (205, 240, 255), (95, 175, 95), (70, 145, 80)),
    "nuit":    ((18, 24, 64), (52, 60, 120), (34, 66, 58), (26, 52, 48)),
    "lever":   ((255, 170, 110), (255, 235, 190), (98, 168, 92), (76, 140, 80)),
}

def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def fond(d, decor, t, scene_i):
    haut, bas, sol, colline = DECORS[decor]
    for y in range(0, H, 16):
        d.rectangle([0, y, W, y + 16], fill=lerp(haut, bas, y / H))
    # soleil ou lune
    if decor == "nuit":
        d.ellipse([520, 90, 630, 200], fill=(245, 240, 210))
        d.ellipse([555, 80, 650, 185], fill=lerp(haut, bas, 0.12))
        for i in range(70):
            x = (i * 137 + scene_i * 31) % W; y = (i * 89) % 520
            r = 2 + (i % 3)
            if math.sin(t * 3 + i) > -0.2: d.ellipse([x, y, x + r, y + r], fill=(255, 255, 230))
    else:
        sx, sy = 560, 150 + int(18 * math.sin(t * 0.7))
        for r, c in [(86, (255, 220, 130)), (64, (255, 205, 90)), (46, (255, 190, 60))]:
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=c)
    # nuages qui dérivent (parallaxe)
    for i, (cx, cy, s) in enumerate([(140, 170, 1.0), (430, 110, 0.7), (250, 300, 0.55)]):
        x = (cx + t * (14 + i * 7)) % (W + 260) - 130
        col = (255, 255, 255) if decor != "nuit" else (70, 80, 130)
        for dx, dy, r in [(0, 0, 46), (44, 8, 36), (-44, 10, 34), (10, -20, 34)]:
            d.ellipse([x + (dx - r) * s, cy + (dy - r) * s, x + (dx + r) * s, cy + (dy + r) * s], fill=col)
    # collines + sol
    d.ellipse([-260, 760, 520, 1240], fill=colline)
    d.ellipse([300, 800, 1020, 1280], fill=lerp(colline, sol, 0.5))
    d.rectangle([0, 1010, W, H], fill=sol)
    d.ellipse([-160, 960, 880, 1160], fill=sol)
    # arbres
    for i, tx in enumerate([70, 620, 150, 540]):
        ty = 1010 - (i % 2) * 40; th = 190 + (i * 37) % 90
        d.rectangle([tx - 11, ty - th // 2, tx + 11, ty], fill=(110, 74, 44))
        vert = (44, 130, 70) if decor != "nuit" else (30, 80, 60)
        for dx, dy, r in [(0, -th, 74), (-52, -th + 46, 54), (52, -th + 46, 54)]:
            d.ellipse([tx + dx - r, ty + dy - r, tx + dx + r, ty + dy + r], fill=vert)
    if decor == "riviere":
        for k in range(4):
            y = 1060 + k * 52
            pts = [(x, y + 12 * math.sin(x / 60 + t * 4 + k)) for x in range(0, W + 40, 40)]
            d.line(pts, fill=(90, 190, 235), width=20)
    # fleurs / herbe
    for i in range(46):
        x = (i * 173 + scene_i * 57) % W; y = 1030 + (i * 67) % 220
        d.line([x, y, x - 4, y - 18], fill=(52, 140, 70), width=4)
        if i % 4 == 0:
            c = [(255, 120, 160), (255, 210, 80), (200, 150, 255)][i % 3]
            d.ellipse([x - 8, y - 30, x + 8, y - 14], fill=c)

def accessoire(d, acc, t, cx, cy):
    if acc == "graine":
        pulse = 1 + 0.18 * math.sin(t * 6)
        for r, c in [(58, (255, 230, 150)), (40, (255, 205, 80)), (24, (255, 180, 40))]:
            rr = r * pulse; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)
        d.ellipse([cx - 13, cy - 20, cx + 13, cy + 20], fill=(190, 120, 30))
    elif acc == "pelle":
        d.line([cx, cy + 60, cx + 66, cy - 70], fill=(140, 95, 55), width=16)
        d.polygon([(cx + 40, cy - 96), (cx + 96, cy - 70), (cx + 70, cy - 18), (cx + 28, cy - 40)], fill=(170, 180, 195))
    elif acc == "goutte":
        for i in range(5):
            x = cx - 90 + i * 45; y = cy - 40 + ((t * 260 + i * 70) % 190)
            d.polygon([(x, y - 26), (x - 15, y + 12), (x + 15, y + 12)], fill=(90, 190, 245))
            d.ellipse([x - 15, y - 2, x + 15, y + 24], fill=(90, 190, 245))
    elif acc == "lune":
        d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(245, 240, 210))
        d.ellipse([cx - 18, cy - 62, cx + 72, cy + 42], fill=(40, 48, 100))
    elif acc == "arbre":
        d.rectangle([cx - 16, cy - 60, cx + 16, cy + 130], fill=(120, 80, 46))
        for dx, dy, r in [(0, -170, 105), (-82, -105, 74), (82, -105, 74), (0, -80, 84)]:
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=(70, 185, 95))
        for i in range(16):
            x = cx + int(105 * math.sin(i * 2.4)); y = cy - 150 + int(85 * math.cos(i * 1.7))
            pulse = 6 + 4 * math.sin(t * 5 + i)
            d.ellipse([x - pulse, y - pulse, x + pulse, y + pulse], fill=(255, 215, 90))

def bouche(d, cx, cy, ouvre, large=34):
    h = 4 + ouvre * 30
    d.ellipse([cx - large, cy - h / 2, cx + large, cy + h / 2], fill=(120, 40, 40))
    if ouvre > 0.35:
        d.ellipse([cx - large * 0.55, cy + h * 0.08, cx + large * 0.55, cy + h * 0.48], fill=(240, 120, 140))

def yeux(d, cx, cy, ecart, r, cligne, regard=0):
    for s in (-1, 1):
        x = cx + s * ecart
        if cligne:
            d.line([x - r, cy, x + r, cy], fill=(40, 32, 28), width=7)
        else:
            d.ellipse([x - r, cy - r * 1.25, x + r, cy + r * 1.25], fill=(255, 255, 255))
            d.ellipse([x - r * 0.52 + regard, cy - r * 0.62, x + r * 0.52 + regard, cy + r * 0.62], fill=(40, 32, 28))
            d.ellipse([x - 5 + regard, cy - r * 0.5, x + 5 + regard, cy - r * 0.5 + 10], fill=(255, 255, 255))

def nilo(d, cx, cy, t, ouvre, action, parle):
    bounce = abs(math.sin(t * 5)) * (26 if action in ("saute", "danse", "creuse") else 10)
    if action == "dort": bounce = math.sin(t * 1.6) * 4
    cy -= bounce
    d.ellipse([cx - 130, 972, cx + 130, 1012], fill=(62, 128, 72))
    wag = math.sin(t * 7) * 26
    # queue
    d.polygon([(cx + 105, cy + 120), (cx + 235, cy + 40 + wag), (cx + 250, cy + 150 + wag), (cx + 120, cy + 185)], fill=(235, 125, 45))
    d.polygon([(cx + 205, cy + 62 + wag), (cx + 235, cy + 40 + wag), (cx + 250, cy + 150 + wag), (cx + 218, cy + 128 + wag)], fill=(255, 244, 230))
    # corps + pattes
    d.ellipse([cx - 118, cy + 30, cx + 118, cy + 215], fill=(245, 140, 55))
    d.ellipse([cx - 70, cy + 80, cx + 70, cy + 212], fill=(255, 236, 214))
    pas = math.sin(t * 9) * (22 if action in ("entre", "creuse", "arrose") else 6)
    for s, ph in [(-1, pas), (1, -pas)]:
        d.ellipse([cx + s * 78 - 34, cy + 196 + max(0, ph), cx + s * 78 + 34, cy + 240 + max(0, ph)], fill=(200, 100, 38))
    # bras
    leve = -70 if action in ("salue", "danse") else 30
    d.line([cx - 105, cy + 95, cx - 168, cy + 95 + (leve if action == "salue" else 55)], fill=(235, 125, 45), width=34)
    d.line([cx + 105, cy + 95, cx + 168, cy + 95 + leve], fill=(235, 125, 45), width=34)
    # oreilles
    for s in (-1, 1):
        d.polygon([(cx + s * 62, cy - 108), (cx + s * 118, cy - 238), (cx + s * 128, cy - 78)], fill=(235, 125, 45))
        d.polygon([(cx + s * 82, cy - 112), (cx + s * 112, cy - 200), (cx + s * 116, cy - 96)], fill=(255, 205, 180))
    # tête
    d.ellipse([cx - 132, cy - 150, cx + 132, cy + 92], fill=(250, 152, 62))
    d.ellipse([cx - 92, cy - 22, cx + 92, cy + 92], fill=(255, 240, 220))
    cligne = (t % 3.1) < 0.14 or action == "dort"
    yeux(d, cx, cy - 62, 52, 21, cligne, regard=int(6 * math.sin(t * 1.3)))
    d.ellipse([cx - 20, cy - 6, cx + 20, cy + 22], fill=(52, 38, 34))
    bouche(d, cx, cy + 52, ouvre if parle else 0.06, 36)
    # joues
    for s in (-1, 1): d.ellipse([cx + s * 104 - 24, cy + 6, cx + s * 104 + 24, cy + 38], fill=(255, 170, 140))

def piu(d, cx, cy, t, ouvre, action, parle):
    vol = math.sin(t * 6) * (20 if action in ("vole", "plonge") else 8)
    cy += vol - (60 if action == "vole" else 0)
    flap = math.sin(t * (11 if action in ("vole", "plonge") else 4)) * 46
    for s in (-1, 1):
        d.ellipse([cx + s * 150 - 58, cy - 30 - flap, cx + s * 150 + 58, cy + 130 - flap], fill=(38, 150, 160))
    d.ellipse([cx - 128, cy - 130, cx + 128, cy + 190], fill=(52, 178, 188))
    d.ellipse([cx - 82, cy - 6, cx + 82, cy + 182], fill=(225, 248, 240))
    for i in range(3):
        d.arc([cx - 52, cy + 36 + i * 42, cx + 52, cy + 96 + i * 42], 15, 165, fill=(120, 205, 200), width=7)
    # aigrettes
    for s in (-1, 1):
        d.polygon([(cx + s * 70, cy - 118), (cx + s * 118, cy - 198), (cx + s * 124, cy - 92)], fill=(38, 150, 160))
    cligne = (t % 2.7) < 0.14 or action == "dort"
    for s in (-1, 1):
        d.ellipse([cx + s * 56 - 46, cy - 108, cx + s * 56 + 46, cy - 16], fill=(255, 255, 255))
    yeux(d, cx, cy - 62, 56, 24, cligne, regard=int(5 * math.sin(t * 1.1)))
    # bec = bouche
    h = 12 + (ouvre * 34 if parle else 4)
    d.polygon([(cx - 30, cy - 12), (cx + 30, cy - 12), (cx, cy - 12 + h)], fill=(255, 176, 48))
    for s in (-1, 1):
        d.ellipse([cx + s * 62 - 30, cy + 188, cx + s * 62 + 30, cy + 220], fill=(255, 176, 48))

def fruit(d, cx, cy, t, ouvre, action, parle, kind):
    """Fruits et légumes qui parlent : Ruby la fraise, Leo le citron."""
    bounce = abs(math.sin(t * 5)) * (26 if action in ("saute", "danse", "creuse") else 10)
    if action == "dort": bounce = math.sin(t * 1.6) * 4
    if action in ("vole", "plonge"): bounce += 46 + math.sin(t * 6) * 18
    cy -= bounce
    d.ellipse([cx - 120, 972, cx + 120, 1010], fill=(62, 128, 72))
    pas = math.sin(t * 9) * (22 if action in ("entre", "creuse", "arrose") else 6)
    for sgn, ph in [(-1, pas), (1, -pas)]:
        d.ellipse([cx + sgn * 66 - 32, cy + 210 + max(0, ph), cx + sgn * 66 + 32, cy + 252 + max(0, ph)],
                  fill=(70, 60, 90))
    leve = -78 if action in ("salue", "danse") else 52
    bras = (46, 150, 80) if kind == "fraise" else (210, 175, 40)
    d.line([cx - 105, cy + 70, cx - 172, cy + 70 + (leve if action == "salue" else 58)], fill=bras, width=30)
    d.line([cx + 105, cy + 70, cx + 172, cy + 70 + leve], fill=bras, width=30)
    if kind == "fraise":
        # corps fraise : pointe en bas
        d.polygon([(cx - 128, cy - 88), (cx + 128, cy - 88), (cx + 72, cy + 118), (cx, cy + 212), (cx - 72, cy + 118)],
                  fill=(232, 48, 72))
        d.ellipse([cx - 132, cy - 128, cx + 132, cy - 18], fill=(240, 62, 86))
        for i in range(34):  # graines
            x = cx + int(96 * math.sin(i * 2.39)); y = cy - 70 + (i * 53) % 230
            if abs(x - cx) < 118 - max(0, y - cy) * 0.34:
                d.ellipse([x - 6, y - 9, x + 6, y + 9], fill=(255, 226, 150))
        for sgn in (-1, 0, 1):  # feuilles
            d.polygon([(cx + sgn * 58, cy - 116), (cx + sgn * 96, cy - 196), (cx + sgn * 22, cy - 150)],
                      fill=(52, 168, 84))
        d.line([cx, cy - 128, cx + 14, cy - 196], fill=(44, 140, 70), width=14)
        joues = (255, 150, 160)
    else:  # citron
        d.ellipse([cx - 126, cy - 150, cx + 126, cy + 205], fill=(250, 205, 52))
        d.ellipse([cx - 96, cy - 122, cx + 62, cy + 120], fill=(255, 222, 96))
        d.ellipse([cx - 30, cy - 178, cx + 30, cy - 128], fill=(238, 190, 40))
        d.ellipse([cx - 24, cy + 182, cx + 24, cy + 228], fill=(238, 190, 40))
        d.polygon([(cx + 8, cy - 160), (cx + 108, cy - 216), (cx + 92, cy - 128)], fill=(62, 178, 88))
        for i in range(22):  # pores
            x = cx + int(92 * math.sin(i * 3.1)); y = cy - 110 + (i * 61) % 280
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(232, 182, 42))
        joues = (255, 176, 92)
    cligne = (t % 3.0) < 0.14 or action == "dort"
    yeux(d, cx, cy - 52, 50, 21, cligne, regard=int(6 * math.sin(t * 1.3)))
    bouche(d, cx, cy + 44, ouvre if parle else 0.06, 36)
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * 98 - 24, cy + 2, cx + sgn * 98 + 24, cy + 34], fill=joues)


def plante(d, cx, cy, t, ouvre, action, parle, kind):
    """Herbes et plantes qui parlent : Mimi la menthe, Sunny le tournesol."""
    bounce = abs(math.sin(t * 5)) * (24 if action in ("saute", "danse", "creuse") else 9)
    if action == "dort": bounce = math.sin(t * 1.6) * 4
    if action in ("vole", "plonge"): bounce += 40 + math.sin(t * 6) * 16
    cy -= bounce
    sway = math.sin(t * 2.2) * 10
    d.ellipse([cx - 115, 972, cx + 115, 1010], fill=(62, 128, 72))
    # tige + feuilles-bras
    d.line([cx, cy + 60, cx + sway, cy + 238], fill=(44, 140, 70), width=26)
    leve = -72 if action in ("salue", "danse") else 50
    for sgn, dy in [(-1, 58), (1, leve)]:
        ex, ey = cx + sgn * 168, cy + 96 + dy
        d.line([cx, cy + 120, ex, ey], fill=(52, 160, 84), width=24)
        d.ellipse([ex - 52, ey - 26, ex + 52, ey + 26], fill=(74, 190, 104))
    if kind == "menthe":
        for ang in range(0, 360, 45):  # couronne de feuilles
            x = cx + int(104 * math.cos(math.radians(ang))); y = cy - 52 + int(88 * math.sin(math.radians(ang)))
            d.ellipse([x - 58, y - 34, x + 58, y + 34], fill=(64, 184, 108))
        d.ellipse([cx - 104, cy - 140, cx + 104, cy + 92], fill=(96, 214, 132))
        for i in range(18):  # nervures
            x = cx + int(78 * math.sin(i * 2.7)); y = cy - 104 + (i * 47) % 170
            d.line([x - 16, y, x + 16, y - 8], fill=(64, 184, 108), width=5)
        joues = (150, 240, 180)
    else:  # tournesol
        for ang in range(0, 360, 24):  # pétales
            x = cx + int(128 * math.cos(math.radians(ang) + t * 0.05)); y = cy - 40 + int(128 * math.sin(math.radians(ang) + t * 0.05))
            d.ellipse([x - 44, y - 26, x + 44, y + 26], fill=(252, 196, 44))
        d.ellipse([cx - 112, cy - 152, cx + 112, cy + 72], fill=(122, 82, 40))
        d.ellipse([cx - 88, cy - 130, cx + 88, cy + 50], fill=(146, 102, 52))
        for i in range(26):  # graines
            x = cx + int(72 * math.sin(i * 2.9)); y = cy - 112 + (i * 43) % 140
            d.ellipse([x - 7, y - 10, x + 7, y + 10], fill=(96, 64, 30))
        joues = (255, 196, 110)
    cligne = (t % 3.0) < 0.14 or action == "dort"
    yeux(d, cx, cy - 58, 48, 20, cligne, regard=int(6 * math.sin(t * 1.3)))
    bouche(d, cx, cy + 18, ouvre if parle else 0.06, 34)
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * 84 - 22, cy - 16, cx + sgn * 84 + 22, cy + 14], fill=joues)


def sous_titre(d, nom, texte):
    # bandeau bas, texte centré, 2 lignes max
    mots, lignes, cur = texte.split(), [], ""
    for m in mots:
        if d.textlength(cur + " " + m, font=F_SOUS) > W - 90 and cur:
            lignes.append(cur); cur = m
        else: cur = (cur + " " + m).strip()
    if cur: lignes.append(cur)
    if len(lignes) > 3:
        lignes = lignes[:2] + [' '.join(lignes[2:])]
    bh = 54 + len(lignes) * 50
    d.rounded_rectangle([26, H - bh - 26, W - 26, H - 26], 28, fill=(16, 18, 34))
    d.text((48, H - bh - 8), nom, font=F_NOM, fill=(255, 205, 90))
    y = H - bh + 34
    for l in lignes:
        x = (W - d.textlength(l, font=F_SOUS)) / 2
        d.text((x, y), l, font=F_SOUS, fill=(255, 255, 255)); y += 50

def rms_par_image(wav, duree_scene):
    with wave.open(wav) as w:
        sr, n = w.getframerate(), w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    frames = int(duree_scene * FPS)
    out = np.zeros(frames)
    for f in range(frames):
        a = int(f / FPS * sr); b = int((f + 1) / FPS * sr)
        seg = data[a:b]
        if len(seg): out[f] = float(np.sqrt(np.mean(seg ** 2)))
    # normaliser + lisser
    pic = max(out.max(), 1e-4)
    out = np.clip(out / pic * 1.25, 0, 1)
    return np.convolve(out, [0.25, 0.5, 0.25], mode="same")

CONFIGS = {
    ("en", "animaux"): {"meta": "voix-en", "out": "animot-episode-1-en.mp4",
        "titre": "The Talking Seed", "fin": "See you soon!",
        "noms": {"nilo": "Nilo the fox", "piu": "Piu the owl"}, "pitch": {"nilo": 1.06, "piu": 0.94}},
    ("fr", "animaux"): {"meta": "voix", "out": "animot-episode-1.mp4",
        "titre": "La graine qui parle", "fin": "À bientôt !",
        "noms": {"nilo": "Nilo le renard", "piu": "Piu le hibou"}, "pitch": {"nilo": 1.14, "piu": 0.88}},
    ("en", "fruits"): {"meta": "voix-fruits-en", "out": "animot-fruits-episode-1-en.mp4",
        "titre": "The Singing Garden", "fin": "See you soon!",
        "noms": {"ruby": "Ruby the strawberry", "leo": "Leo the lemon"}, "pitch": {"ruby": 1.08, "leo": 0.96}},
    ("fr", "fruits"): {"meta": "voix-fruits-fr", "out": "animot-fruits-episode-1-fr.mp4",
        "titre": "Le jardin qui chante", "fin": "À bientôt !",
        "noms": {"ruby": "Ruby la fraise", "leo": "Léo le citron"}, "pitch": {"ruby": 1.14, "leo": 0.9}},
    ("en", "plantes"): {"meta": "voix-plantes-en", "out": "animot-plantes-episode-1-en.mp4",
        "titre": "The Herb Garden Party", "fin": "See you soon!",
        "noms": {"mimi": "Mimi the mint", "sunny": "Sunny the sunflower"}, "pitch": {"mimi": 1.08, "sunny": 0.95}},
    ("fr", "plantes"): {"meta": "voix-plantes-fr", "out": "animot-plantes-episode-1-fr.mp4",
        "titre": "La fête du jardin d'herbes", "fin": "À bientôt !",
        "noms": {"mimi": "Mimi la menthe", "sunny": "Sunny le tournesol"}, "pitch": {"mimi": 1.14, "sunny": 0.9}},
}

def dessiner(d, perso, cx, cy, t, ouvre, action, parle):
    if perso == "nilo": nilo(d, cx, cy, t, ouvre, action, parle)
    elif perso == "piu": piu(d, cx, cy, t, ouvre, action, parle)
    elif perso == "ruby": fruit(d, cx, cy, t, ouvre, action, parle, "fraise")
    elif perso == "leo": fruit(d, cx, cy, t, ouvre, action, parle, "citron")
    elif perso == "mimi": plante(d, cx, cy, t, ouvre, action, parle, "menthe")
    elif perso == "sunny": plante(d, cx, cy, t, ouvre, action, parle, "tournesol")

def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "en"
    cast = sys.argv[2] if len(sys.argv) > 2 else "animaux"
    cfg = CONFIGS[(lang, cast)]
    meta = json.load(open(os.path.join(ICI, cfg["meta"], "meta.json")))
    pause = 1.05
    for m in meta: m["scene_duree"] = m["duree"] + pause
    intro, outro = 2.2, 2.4
    total = intro + sum(m["scene_duree"] for m in meta) + outro
    print(f"durée totale {total:.1f} s, {len(meta)} scènes")
    # piste audio : voix pitchées par personnage + musique originale douce
    sr = 24000
    audio = np.zeros(int(total * sr), dtype=np.float32)
    # musique : accords doux en boucle (do-mi-sol / la-do-mi), générée en code
    for i in range(len(audio)):
        t = i / sr
        accord = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6)][int(t // 4) % 2]
        env = 0.5 + 0.5 * math.sin(2 * math.pi * t / 4)
        audio[i] = 0.028 * env * sum(math.sin(2 * math.pi * f * t) for f in accord) / 3
    curseur = intro
    for m in meta:
        m["debut"] = curseur
        with wave.open(m["wav"]) as w:
            data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        # hauteur par personnage : rééchantillonnage simple (Nilo plus aigu, Piu plus grave)
        facteur = cfg["pitch"].get(m["perso"], 1.0)
        idx = np.arange(0, len(data), facteur)
        voix = np.interp(idx, np.arange(len(data)), data).astype(np.float32)
        m["voix_duree"] = len(voix) / sr
        a = int(curseur * sr)
        audio[a:a + len(voix)] += voix * 0.92
        m["rms"] = rms_par_image(m["wav"], m["scene_duree"])
        curseur += m["scene_duree"]
    audio = np.clip(audio, -0.97, 0.97)
    pcm = (audio * 32767).astype(np.int16)
    with wave.open(os.path.join(ICI, f"audio-{lang}-{cast}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

    sortie = os.path.join(ICI, cfg["out"])
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", os.path.join(ICI, f"audio-{lang}-{cast}.wav"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", sortie],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n_frames = int(total * FPS)
    for f in range(n_frames):
        t = f / FPS
        img = Image.new("RGB", (W, H), (20, 24, 48))
        d = ImageDraw.Draw(img)
        if t < intro:
            fond(d, "lever", t, 0)
            accessoire(d, "arbre", t, W // 2, 560)
            dessiner(d, meta[0]["perso"], 205, 700, t, 0, "salue", False)
            dessiner(d, meta[1]["perso"], 515, 640, t, 0, "vole", False)
            for txt, y, col in [("ANIMOT", 180, (255, 255, 255)), (cfg["titre"], 262, (255, 220, 130))]:
                x = (W - d.textlength(txt, font=F_TITRE)) / 2
                d.text((x + 3, y + 3), txt, font=F_TITRE, fill=(30, 30, 60))
                d.text((x, y), txt, font=F_TITRE, fill=col)
        elif t >= total - outro:
            fond(d, "lever", t, 99)
            accessoire(d, "arbre", t, W // 2, 520)
            dessiner(d, meta[0]["perso"], 205, 720, t, 0, "danse", False)
            dessiner(d, meta[1]["perso"], 515, 660, t, 0, "vole", False)
            for txt, y in [(cfg["fin"], 170), ("ANIMOT", 252)]:
                x = (W - d.textlength(txt, font=F_TITRE)) / 2
                d.text((x, y), txt, font=F_TITRE, fill=(255, 255, 255))
        else:
            m = next(m for m in meta if m["debut"] <= t < m["debut"] + m["scene_duree"])
            lt = t - m["debut"]
            fond(d, m["decor"], t, m["i"])
            parle = lt < m["voix_duree"]
            ouvre = float(m["rms"][min(int(lt * FPS), len(m["rms"]) - 1)]) if parle else 0
            # entrée glissée du personnage qui parle, l'autre écoute en petit
            entree = min(1.0, lt / 0.55)
            ease = 1 - (1 - entree) ** 3
            autres = [p for p in cfg["noms"] if p != m["perso"]]
            if m["perso"] == meta[0]["perso"]:
                cx = int(-160 + ease * 380)
                dessiner(d, m["perso"], cx, 640, t, ouvre, m["action"], parle)
                dessiner(d, autres[0], 545, 700, t, 0, "calme", False)
            else:
                cx = int(W + 160 - ease * 380)
                dessiner(d, m["perso"], cx, 610, t, ouvre, m["action"], parle)
                dessiner(d, autres[0], 175, 690, t, 0, "calme", False)
            nom = cfg["noms"][m["perso"]]
            accessoire(d, m["acc"], t, W // 2, 945)
            sous_titre(d, nom, m["texte"])
        ff.stdin.write(img.tobytes())
        if f % 120 == 0: print(f"image {f}/{n_frames}")
    ff.stdin.close(); ff.wait()
    print("OK", sortie, os.path.getsize(sortie), "octets")

if __name__ == "__main__":
    main()
