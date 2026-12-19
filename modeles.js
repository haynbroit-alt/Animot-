// ANIMOT Cinéma 2050 — registre distillé des modèles, licences vérifiées 2026-12-19.
// Aucun modèle seul : assemblage. HunyuanVideo et MiniMax H3 exclus en France (UE).
window.ANIMOT_MODELES = [
  { id:"ltx25", nom:"LTX-2.5", role:"spectacular shot + synced sound, up to 4K",
    licence:"LTX-2.x Community, free under $10M yearly revenue",
    blocage:"free account + strong GPU, gated weights", meilleurQueWan:true },
  { id:"wan22", nom:"WAN 2.2", role:"character-faithful image-to-video, silent",
    licence:"Apache-2.0", blocage:"24 GB GPU or free ZeroGPU account" },
  { id:"longcat", nom:"LongCat-Video", role:"one-minute 720p continuous shot",
    licence:"MIT", blocage:"high-end GPU" },
  { id:"framepack", nom:"FramePack", role:"extend a shot without drift, low GPU",
    licence:"Apache-2.0", blocage:"quality below WAN/LTX" },
  { id:"kokoro", nom:"Kokoro-82M", role:"English voices, never cloned",
    licence:"Apache-2.0", blocage:"none, runs locally" },
  { id:"rhubarb", nom:"Rhubarb Lip Sync", role:"phonetic mouth shapes",
    licence:"MIT", blocage:"next step, not installed yet" },
  { id:"local", nom:"ANIMOT local cinema engine", role:"light, camera, layers, grade, subtitles, music",
    licence:"original code", blocage:"none, guaranteed today" },
];
window.ANIMOT_EXCLUS_FRANCE = ["HunyuanVideo 1.5 (licence does not apply in the EU)",
  "MiniMax H3 (licence excludes the EU)"];
