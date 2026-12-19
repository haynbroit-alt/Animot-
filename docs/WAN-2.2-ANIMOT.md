# Alibaba WAN 2.2 dans ANIMOT — voie gratuite réelle

## Vérifié le 2026-12-19 (API Hugging Face, lecture seule)
- Modèle officiel `Wan-AI/Wan2.2-TI2V-5B` : licence **apache-2.0**.
- 4 espaces ZeroGPU gratuits **en marche** (zero-a10g) :
  Xaled/wan2-2-ti2v-5b, vg044/wan-reels, mdtbmw/mdtbmw-wan22,
  ABPro123/wan22-zerogpu.
- Espace officiel Wan-AI/Wan-2.2-5B : non accessible (401), non promis.
- Sans compte, ces espaces refusent (403 prouvé le 2026-12-19 dans
  PRISME) : le quota gratuit ZeroGPU exige un compte Hugging Face gratuit.

## Rôle exact dans ANIMOT
WAN 2.2 = **plans spectaculaires muets** de 5 secondes (ouverture, vol,
poursuite, décor qui s'ouvre). Jamais le moteur du dialogue :
- personnage constant seulement **au mieux** : fiche verrouillée mot pour
  mot + même graine par duo, dans `wan.js` ;
- bouche française **non garantie** par WAN : voix Kokoro `ff_siwis` et
  bouche pilotée par la voix restent le dialogue, ajoutés au montage.

## Intégré dans le studio (`index.html` + `wan.js`)
1. « Préparer le plan » : demande complète (prompt, prompt négatif,
   480×832 vertical, 5 s, 24 images/s, graine) + file d'attente locale
   gardée sur le téléphone (20 plans max).
2. « Copier la demande » : à coller à la main dans un espace gratuit.
3. Liens des 4 espaces. **Le jeton ne part jamais vers eux.**
4. Espace personnel optionnel : adresse `https://…hf.space` validée,
   jeton gardé sur le téléphone, envoyé seulement vers cet espace,
   bouton « Oublier mon jeton ».
5. Import du résultat : la vidéo téléchargée s'affiche dans le studio,
   prête à envoyer à Muse pour voix, bouche, sous-titres, montage.

Aucune fausse génération : tant qu'aucune vidéo n'est importée, aucun
plan WAN n'est présenté comme fait.

## Geste exact de Lhassan (seul blocage)
1. Compte gratuit sur huggingface.co (par Google, comme d'habitude).
2. Ouvrir un des 4 espaces depuis ANIMOT, coller la demande copiée,
   lancer, télécharger la vidéo.
3. L'importer dans ANIMOT, l'envoyer à Muse pour le montage parlé.
Option durable : son propre espace ZeroGPU gratuit, puis coller son
adresse `…hf.space` dans ANIMOT. Jeton lecture seule créé dans
Réglages → Jetons d'accès, collé dans ANIMOT seulement, jamais en
conversation. Zéro dépense, aucun compte créé par Muse.
