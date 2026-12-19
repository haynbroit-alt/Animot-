# ANIMOT sur GitHub — geste exact

Création du dépôt par l'application Muse : refusée le 2026-12-19
(`403 Resource not accessible by integration`), comme pour les dépôts précédents.
Tout est prêt dans ce dossier, séparé de PRISME, jamais mélangé.

## Ton geste, une seule fois
1. GitHub → bouton **+** en haut à droite → **New repository**.
2. Nom exact : **ANIMOT**
3. Description : `ANIMOT — studio dessin animé animaux qui parlent, vidéos 1 à 3 minutes, voix françaises, zéro dépense`
4. **Public**, ne coche rien d'autre (pas de README, pas de .gitignore, pas de licence : tout est déjà prêt ici).
5. **Create repository**, puis dis à Muse : « dépôt ANIMOT créé ».
6. Si GitHub demande quelles applications ont accès : autorise **Muse** sur le dépôt **ANIMOT**.

Ensuite Muse pousse tous les fichiers, relie le site Cloudflare Pages
(projet `animot`, compte qui héberge déjà PRISME) au dépôt, et vérifie en ligne.
Chaque push redéploiera le site tout seul, comme PRISME.

## Fichiers prêts à pousser
- `index.html` — studio simple
- `animot-episode-1.mp4` — épisode 1, 63,5 s
- `scenario.py`, `voix.py`, `moteur.py` — fabrication
- `voix/meta.json` — durées des voix
- `tests/test_animot.py` — 14 vérifications
- `README.md`, `DEPOT-GITHUB.md`, `.gitignore`, `preuve-58.png`
