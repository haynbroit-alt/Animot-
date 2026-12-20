# ANIMOT assemblage d'images — 2026-12-19

Demande de NOVARYS : « Au lieu de creer des vidéos faire des assemblages des
images pour en faire une belle vidéo », légalement.

## Ce qui est fait
- **Application** https://animot.pages.dev/ → Outils → 🖼 Assemblage
  d'images 1 à 3 minutes. Simplicité débutant, forme PRISME, centre libre,
  PRISME intouché.
- **Choix des images** : tes propres images dans l'ordre, ou images libres
  par les portes officielles (Wikimedia Commons, Openverse, NASA Images).
- **Licences vérifiées avant usage** : CC0, domaine public, CC BY acceptées
  avec crédit complet ; NC, ND, SA, GFDL, inconnue refusées, jamais
  utilisées. C'est la loi de la fonction (`assemblage.js`, `assemblage.py`).
- **Assemblage dans le téléphone** : aperçu zoom lent cinéma, fondu entre
  images, sous-titre de l'idée, bouton « Assembler ma vidéo » qui enregistre
  réellement la vidéo verticale avec musique originale douce générée dans le
  téléphone, téléchargeable. Enregistrement en temps réel, arrêt possible.
- **Moteur complet** `assemblage.py` : cherche les images sur Wikimedia
  Commons, lit la licence officielle de chaque fichier, refuse les
  licences non libres, télécharge, assemble ordre + zoom lent + fond flou
  assorti + transitions cinéma + voix Kokoro-82M Apache-2.0 + sous-titres
  brûlés + musique originale en code, vertical 720×1280, carte de preuve
  JSON avec chaque image, auteur, licence, lien et crédit.

## Épisode preuve
`animot-assemblage-images-en.mp4` — « The garden wakes up », images libres
réelles assemblées, voix anglaise, sous-titres entiers, musique originale.
Crédits complets dans `animot-assemblage-images-en-carte-preuve.json` et à
reprendre dans la description à la publication. Images extraites et
regardées : belles, nettes, sous-titres lisibles.

## Honnête
- Les vidéos lourdes restent hors de GitHub : l'épisode assemblage se regarde
  en fichier local ; en ligne, l'app le dit et propose de charger une vidéo.
- Dans le téléphone, la voix n'est pas enregistrée (sous-titres + musique) ;
  la voix complète vient du moteur `assemblage.py` avec Muse.
- Rien publié sans le oui de NOVARYS. Zéro dépense.
