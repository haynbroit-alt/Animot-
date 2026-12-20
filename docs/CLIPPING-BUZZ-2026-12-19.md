# ANIMOT — Clipping buzz automatique 1 à 3 minutes

Demande de NOVARYS, 2026-12-19 : choisir les meilleures vidéos qui ont fait
du buzz, énorme audience, et faire des clips de 1 à 3 minutes automatiques.

## Comment ça marche, simplicité débutant

1. Outils → 🔥 Clipping buzz. Quatre portes officielles seulement :
   YouTube Creative Commons, TikTok Creative Center Tendances,
   YouTube Tendances, Wikimedia Commons. Aucun scraping, aucun bot,
   aucune copie automatique depuis les plateformes.
2. NOVARYS colle titre, lien et nombre de vues lu sur la plateforme,
   et dit à qui est la vidéo. Aucun chiffre inventé : sans vues, score 0.
3. Score buzz sur 100 : audience énorme d'abord, engagement, vitesse.
4. Porte des droits, la loi de la fonction :
   - à moi, Creative Commons BY, CC0, autorisation écrite : clip permis,
     crédit complet dans le pack et la carte de preuve ;
   - vidéo des autres sans autorisation : jamais republiée, seulement
     commentaire original qui explique pourquoi ça a buzzé, courts
     extraits au service de l'analyse, lien vers l'original ;
   - droits inconnus : bloqué, même à 90 millions de vues.
5. Plan automatique 1, 2 ou 3 minutes : accroche moment le plus fort,
   meilleurs moments, commentaire original, fin avec lien original.
   Vertical 720×1280, sous-titres gros brûlés, pack réseaux, carte de
   preuve JSON. Rien publié sans le oui de NOVARYS.
6. Fabrication locale : `clips.py video.mp4 60 1` jusqu'à `180`,
   meilleurs moments par énergie de voix et changements de scène,
   droits dans la carte via `ANIMOT_DROITS` et `ANIMOT_CREDIT`.

## Règles plateformes tenues

- Découverte tendances uniquement par les surfaces officielles.
- Contenu réutilisé YouTube : commentaire original significatif exigé,
  les compilations sans récit sont refusées à la monétisation.
- Creative Commons : vérifier la licence sur la vidéo elle-même,
  crédit titre, auteur, source, licence, changements indiqués.
- Jamais republier le contenu des autres sans autorisation.

## Fichiers

`buzz.js`, section buzz dans `index.html`, `clips.py` étendu 60-180 s,
`tests/test_buzz.js`. PRISME intouché, projets séparés.
