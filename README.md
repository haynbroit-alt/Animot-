# ANIMOT — everything talks

NOVARYS's project: 1–3 minute cartoons where **animals, fruits & vegetables,
herbs & plants** talk. **English first**, international audience, French
available. Ultra simple for beginners, zero spend, no human face.
Working method like PRISME, and better: research first, licences checked,
centre free, surgical exam, live tests, counted verifications.

## Episodes proved
- `animot-episode-1-en.mp4` — Animals EN, "The Talking Seed", Nilo the fox +
  Piu the owl, 62 s, 13 different scenes.
- `animot-fruits-episode-1-en.mp4` — Fruits & Veggies EN, "The Singing
  Garden", Ruby the strawberry + Leo the lemon, 64,5 s, 12 scenes.
- `animot-plantes-episode-1-en.mp4` — Herbs & Plants EN, "The Herb Garden
  Party", Mimi the mint + Sunny the sunflower, 57,3 s, 12 scenes.
- `animot-episode-1.mp4` — Animaux FR, « La graine qui parle », 63,5 s.
All 720×1280 vertical, voices, mouth following the words, burned subtitles,
original music. Living objects: cast choice ready in the studio, episode next.

## How it works
1. `scenario*.py` — story per language/cast, one line = one different scene.
2. `voix.py [en|fr] [animaux|fruits|plantes]` — Kokoro-82M (Apache-2.0).
   EN voices am_puck / af_heart / af_bella / af_sarah / am_fenrir.
   FR ff_siwis (SIWIS corpus CC BY 4.0: credit in description).
3. `moteur.py [en|fr] [animaux|fruits|plantes]` — original characters drawn
   in code, layered backdrops, mouth from voice envelope, stream render to
   FFmpeg, sound normalised -14 LUFS, MP4 H.264/AAC.
4. `index.html` — simple studio, English first, EN/FR toggle, episode choice,
   cast choice (animals, fruits & veggies, herbs & plants, living objects),
   duration 1/2/3 minutes, one-sentence idea.
5. `wan.js` — Alibaba WAN 2.2 (Apache-2.0) spectacular silent shots only,
   locked character sheets (animals, fruits, plants), copyable request,
   local queue, result import. Never the dialogue engine.

## Honest limits
- Clean flat style drawn in code, not Pixar.
- Mouth follows voice volume, not phonemes yet (Rhubarb MIT = next step).
- Studio prepares the request, Muse makes the video. No in-browser generation yet.
- GitHub repo haynbroit-alt/Animot- exists; Muse app not yet authorised on
  it (403), files ready to push, no retry loop.

## Rebuild an episode
```
~/workspace/tools/kokoro/venv/bin/python voix.py en plantes
python3 moteur.py en plantes
python3 tests/test_animot.py && node tests/test_wan.js
```

## Cinéma 2050 (distilled assembly, better than WAN 2.2 alone)
`moteur_cinema.py` renders the fruits episode at 720x1280, 24 fps: layered
parallax sets, camera dolly, volumetric-style light, depth-of-field
foreground, shaded constant characters, voice-driven mouth, subtitles,
original music, cinema grade. Model distillation in
`docs/MOTEUR-CINEMA-2050.md`, registry in `modeles.js`: LTX-2.5 for
spectacular shots with synced sound (free under $10M revenue, gated,
strong GPU), WAN 2.2 Apache-2.0 for character-faithful shots, FramePack /
LongCat for duration, Kokoro voices, Rhubarb mouth next. HunyuanVideo and
MiniMax H3 are excluded: their licences do not apply in the EU (France).
No generated shot is claimed until a real generated video is imported.

## App réseaux sociaux (2026-12-19)
Forme PRISME, projet séparé, PRISME non touché : barre haut légère, centre
strictement libre, barre bas « + idée Outils Créer », tiroir Outils (qui
parle, durée, épisodes, clips, WAN 2.2). Un geste Créer → pack réseaux
YouTube/TikTok/Instagram/X prêt à copier (`social.js`), rien publié sans le
oui de NOVARYS. PWA installable (`manifest.webmanifest`, `sw.js`, `icon.svg`).
Clipping intelligent `clips.py` : meilleurs moments (énergie voix + scènes),
clips verticaux 25 s, carte de preuve JSON verdict PROUVÉ/INCONNU — distillé
de Clip-preuve et des clippers open source MIT 2026, code réécrit.
Détail : `docs/APP-RESEAUX-2026-12-19.md`. Tests : `tests/test_social.js`
28, `tests/test_clips.py` 12, `tests/test_wan.js` 11, `tests/test_animot.py` 53.

## Assemblage d'images (2026-12-19)
Au lieu de créer des vidéos : assembler des images légalement libres en une
belle vidéo 1 à 3 minutes. `assemblage.js` dans l'app (choix images, aperçu
zoom cinéma, enregistrement réel dans le téléphone, musique originale),
`assemblage.py` moteur complet (Wikimedia Commons, licence officielle lue
et vérifiée par fichier : CC0 / domaine public / CC BY seulement, NC / ND /
SA / inconnue refusées, crédits complets, voix Kokoro, sous-titres brûlés,
transitions cinéma, carte de preuve JSON). Épisode preuve
`animot-assemblage-images-en.mp4`. Détail :
`docs/ASSEMBLAGE-IMAGES-2026-12-19.md`. Tests : `tests/test_assemblage.js`
36, `tests/test_assemblage.py` 28.
