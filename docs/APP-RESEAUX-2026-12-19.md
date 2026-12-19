# ANIMOT app réseaux sociaux — décorticage et distillation (2026-12-19)

PRISME non touché, projets séparés. Rien supprimé : suppression des autres
dépôts seulement sur le mot explicite de Lhassan, dépôt par dépôt.

## Ses dépôts décortiqués (lecture seule)
- **Clip-preuve** : vidéo longue → 1 clip vertical 20–90 s + carte de preuve
  (source, timestamps, citations, verdicts PROUVÉ/INCONNU/CONFLIT, falsificateur
  anti hors-contexte, intégrité SHA-256, tests). Distillé : meilleurs moments,
  carte de preuve JSON, verdict bornes, brouillon non publié, « autre moment ».
- **Toon-o-Matic** (archivé, aucune licence déclarée : inspiration seulement,
  aucun code repris) : usine série animée, fiche personnage figée reconnaissable
  en 0,5 s, scénario vérifié avant production, EN écrit directement pas traduit,
  banque de situations anti-répétition, clip réaction vertical, kit publication
  avec mention contenu IA (ajoutée au pack), revue humaine Valider/Refaire.
- **Agent-** : 5 vidéos tests accessibilité, aucune code : grille distillée
  clavier/tactile, contraste, lecteur d'écran, images décrites, zoom.
- **Hive** : pipeline studio invisible une phrase → vidéo sous-titrée contrôlée
  → validation humaine téléphone, double sous-titrage, vitesse lecture
  ≤15-17 car/s, scène ≥2,5 s, gros texte lisible, plafond 0 €.

## Recherche skills et outils nouveaux (avant de coder)
Skills Muse trouvés et utilisés comme méthode : short_form_character_series,
character_consistency_kit, free_video_editing_pipeline (FFmpeg),
free_voice_audio_studio (Kokoro), free_music_sound_legal, social_publishing
(publier seulement après approbation du texte exact), transcribe_recordings.
ECC et task-observer : méthode déjà appliquée sur PRISME (examen chirurgical,
observations), reprise ici : tests unitaires comptés, défauts d'abord.

Clipping open source 2026, licences lues dans les résultats de recherche :
- QuiK-Clip (MIT) : RMS audio + faster-whisper + PySceneDetect, score viralité,
  coupes calées sur phrases/scènes, Publish Kits.
- AutoClip (MIT) : local, Whisper + Ollama, indices de mots pas timestamps,
  aucun post direct.
- ClipForge (MIT) : score 12 dimensions lisible, ouvre sur la seconde forte.
- Agent Opus (MIT) : heuristique locale + captions mot à mot.
- Operator Clipper (GPL-3.0) : écarté pour le cœur, licence copyleft.
Distillé sans copier de code : énergie voix RMS + changements de scène +
silence pénalisé + score expliqué + carte de preuve. Whisper mot à mot =
étape suivante (transcription), dite honnêtement.

## L'application (forme PRISME, projet séparé)
Barre haut légère ANIMOT + EN/FR, centre strictement libre (le dessin animé
seul + une consigne), barre bas saisie « + idée Outils Créer », Outils =
tiroir feuille courte : qui parle (animaux, fruits/légumes, herbes/plantes,
objets vivants), durée 1/2/3 min, épisodes, clips meilleurs moments, WAN 2.2.
Un geste Créer → demande prête + pack réseaux YouTube/TikTok/Instagram/X
(titre, description, hashtags, accroche, boutons Copier) + plan clips.
Rien n'est publié sans le oui de Lhassan. PWA installable, hors ligne
(coquille), anglais d'abord.

## Clipping intelligent prouvé
`clips.py episode.mp4 25 3` : énergie voix par seconde, scènes ffmpeg,
meilleurs moments sans doublon, clips 720×1280 fondus, carte de preuve
JSON avec verdict PROUVÉ/INCONNU et empreinte SHA-256.

## Limites honnêtes
- Le studio prépare, Muse fabrique la vidéo ; génération dans le navigateur
  pas encore là. WAN 2.2 = plans muets via compte gratuit.
- Clipping : pas encore transcription mot à mot ni suivi de visage ;
  verdict INCONNU quand la borne tombe en pleine voix.
- Dépôt haynbroit-alt/Animot- : autorisation Muse toujours manquante (403),
  fichiers prêts, site en ligne dès autorisation + Cloudflare relié.
