# ANIMOT Cinéma 2050 — distillation et assemblage

Recherche du 2026-12-19. Principe : aucun modèle seul ne gagne partout.
ANIMOT assemble le meilleur de chacun, avec le moteur local garanti en socle.

## Modèles vidéo comparés

| Modèle | Force réelle | Licence | Blocage exact | Rôle ANIMOT |
|---|---|---|---|---|
| LTX-2.5 (Lightricks) | Vidéo + audio synchronisés, jusqu'à 4K, multi-plans, keyframes | Code Apache-2.0, poids LTX-2.x Community : gratuit sous 10 M$ de revenus annuels, payant au-dessus | Poids gated (compte gratuit + acceptation), GPU fort (24-32 Go), démo gratuite officielle avec compte | Plans spectaculaires + ambiance sonore, quand le compte gratuit de Lhassan est prêt |
| WAN 2.2 A14B / TI2V-5B (Alibaba) | Meilleur tout-terrain ouvert, image→vidéo fidèle au personnage, 720p 24 i/s | Apache-2.0, la plus propre | 24 Go GPU (5B officiel) ou espaces ZeroGPU gratuits avec compte, muet | Plans personnage constant, licence commerciale sans plafond |
| LongCat-Video (Meituan) | Une minute 720p 30 i/s | MIT | GPU haut de gamme | Plans longs continus, plus tard |
| FramePack | Longue durée anti-dérive, 6 Go GPU annoncés | Apache-2.0 | Qualité sous WAN/LTX | Rallonger un plan sans perdre le personnage |
| SkyReels V2 | Durée illimitée par chaînage, début+fin | Licence Skywork communautaire, à relire | Qualité 540/720p, licence non standard | Secours durée, seulement après relecture licence |
| HunyuanVideo 1.5 | Mouvement cinéma, 14 Go avec offload, 1080p par upscale | Tencent Community : **ne s'applique pas dans l'Union européenne** | **Interdit pour Lhassan en France** | Écarté |
| MiniMax H3 | Audio stéréo, 2K | Communauté : exclut UE, UK, US, Corée du Sud | **Interdit en France** | Écarté |
| CogVideoX / Mochi | Anciens, dépassés en qualité | 2B Apache / 5B licence propre ; Mochi Apache-2.0, ~60 Go | Qualité ou GPU | Écartés |

## Assemblage ANIMOT Cinéma 2050

1. **Personnage constant** : fiche verrouillée mot pour mot + image de départ
   + même graine, WAN 2.2 image→vidéo (Apache-2.0) ou LTX-2.5 keyframes.
2. **Plan spectaculaire + son d'ambiance** : LTX-2.5, meilleur que WAN sur
   l'audio et la résolution, gratuit sous le plafond de revenus.
3. **Durée** : FramePack ou LongCat pour rallonger sans dérive.
4. **Voix** : Kokoro-82M Apache-2.0, voix anglaises libres, jamais clonées.
5. **Bouche** : pilotée par l'enveloppe de la voix aujourd'hui ;
   Rhubarb Lip Sync MIT (formes de bouche phonétiques) = étape suivante.
6. **Lumière, caméra, décors en couches, étalonnage** : moteur local
   `moteur_cinema.py`, principes distillés d'OpenToonz (BSD), Blender
   Grease Pencil (GPL), Synfig (GPL) — aucun code copié.
7. **Montage, sous-titres, musique originale, normalisation** : FFmpeg,
   musique générée en code, zéro risque de droits.

## Preuve et honnêteté

Épisode preuve local : `animot-fruits-cinema2050-en.mp4`, fruits qui
parlent en anglais, rendu par le moteur local assemblé. Aucun plan
LTX/WAN n'est présenté comme fait tant qu'aucune vidéo générée n'est
importée : ces modèles exigent un compte gratuit (LTX, ZeroGPU) ou un
GPU que cette machine n'a pas. Zéro dépense, aucun compte créé.

## Objet personnel inventé : la Graine-Mot

Signature unique ANIMOT, inventée ici : graine dorée ailée vivante, elle
vole en orbite au-dessus des personnages, pulse et ouvre la bouche avec
la voix, laisse une traînée de lettres-lumière, anneaux de voix, couronne
qui se transforme par scène (soleil, goutte, pousse, lune). Pouvoir :
chaque mot parlé la fait briller. Présente dans l'intro, chaque scène
et la fin de l'épisode preuve.
