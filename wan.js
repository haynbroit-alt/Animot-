// ANIMOT + Alibaba WAN 2.2 (Apache-2.0) — plans spectaculaires seulement.
// Le dialogue reste Kokoro + bouche pilotée : WAN ne garantit ni le même
// animal d'un plan à l'autre, ni une bouche française juste.
(function (global) {
  "use strict";

  // Fiches personnages verrouillées : même description mot pour mot à
  // chaque plan + même graine = personnage constant au mieux.
  var PERSONNAGES = {
    "Nilo le renard et Piu le hibou": {
      graine: 20261219,
      fiche: "Nilo, a small orange fox cub with a cream belly, big amber eyes, " +
        "a green leaf scarf; Piu, a round teal baby owl with huge golden eyes " +
        "and tiny wings. Same two characters, same colors, same proportions in every shot."
    },
    "Milo le chat et Lulu la tortue": {
      graine: 20261220,
      fiche: "Milo, a slim grey kitten with white paws, blue eyes and a red collar; " +
        "Lulu, a gentle green baby turtle with a warm yellow shell pattern. " +
        "Same two characters, same colors, same proportions in every shot."
    },
    "Ruby the strawberry and Leo the lemon": {
      graine: 20261222,
      fiche: "Ruby, a cute red strawberry girl with green leaf hair and big kind eyes; " +
        "Leo, a round yellow lemon boy with a green leaf hat and a cheerful smile. " +
        "Same two characters, same colors, same proportions in every shot."
    },
    "Mimi the mint and Sunny the sunflower": {
      graine: 20261223,
      fiche: "Mimi, a fresh green mint plant girl with a crown of round leaves and big kind eyes; " +
        "Sunny, a tall sunflower boy with golden petals and a warm brown face. " +
        "Same two characters, same colors, same proportions in every shot."
    },
    "Bibi le lapin et Gigi la grenouille": {
      graine: 20261221,
      fiche: "Bibi, a white baby rabbit with long pink-lined ears and a blue bow; " +
        "Gigi, a bright green baby frog with big kind eyes and a yellow belly. " +
        "Same two characters, same colors, same proportions in every shot."
    }
  };

  var STYLE = "2D animated film for children, flat colors, clean outlines, " +
    "soft painted background, warm light, smooth camera move, vertical 9:16, " +
    "no text, no watermark, no humans, no photorealism";

  var NEGATIF = "photorealistic, 3d render, human, hands, text, watermark, " +
    "logo, deformed, extra limbs, extra eyes, blurry, dark, scary";

  // Espaces ZeroGPU gratuits sondés le 2026-12-19 : en marche, mais ils
  // refusent sans compte Hugging Face (403 prouvé dans PRISME). On n'y
  // envoie JAMAIS le jeton de NOVARYS : demande copiable à coller à la main.
  var ESPACES_PUBLICS = [
    "https://huggingface.co/spaces/Xaled/wan2-2-ti2v-5b",
    "https://huggingface.co/spaces/vg044/wan-reels",
    "https://huggingface.co/spaces/mdtbmw/mdtbmw-wan22",
    "https://huggingface.co/spaces/ABPro123/wan22-zerogpu"
  ];

  function construireDemande(animal, idee, plan) {
    var p = PERSONNAGES[animal] || PERSONNAGES["Nilo le renard et Piu le hibou"];
    var action = (idee || "ils plantent une graine qui parle").trim();
    var moment = (plan || "plan spectaculaire d'ouverture").trim();
    return {
      moteur: "Alibaba WAN 2.2 TI2V-5B (Apache-2.0)",
      animaux: animal,
      idee: action,
      plan: moment,
      prompt: p.fiche + " Scene: " + action + ". Shot: " + moment + ". " + STYLE + ".",
      promptNegatif: NEGATIF,
      largeur: 480,
      hauteur: 832,
      imagesParSeconde: 24,
      dureeSecondes: 5,
      graine: p.graine,
      note: "Silent spectacular shot. Voices and mouth are added by ANIMOT (Kokoro), not by WAN."
    };
  }

  function demandeCopiable(d) {
    return [
      "ANIMOT — plan WAN 2.2 (Alibaba, Apache-2.0)",
      "Animaux : " + d.animaux,
      "Idée : " + d.idee,
      "Plan : " + d.plan,
      "Prompt : " + d.prompt,
      "Prompt négatif : " + d.promptNegatif,
      "Format : " + d.largeur + "x" + d.hauteur + " vertical, " +
        d.dureeSecondes + " s, " + d.imagesParSeconde + " images/s, graine " + d.graine,
      d.note
    ].join("\n");
  }

  // Le jeton ne part QUE vers l'espace personnel de NOVARYS (*.hf.space),
  // jamais vers un espace public d'un autre.
  function espacePersonnelValide(url) {
    try {
      var u = new URL(url);
      return u.protocol === "https:" && /\.hf\.space$/.test(u.hostname);
    } catch (e) { return false; }
  }

  var api = {
    PERSONNAGES: PERSONNAGES,
    ESPACES_PUBLICS: ESPACES_PUBLICS,
    construireDemande: construireDemande,
    demandeCopiable: demandeCopiable,
    espacePersonnelValide: espacePersonnelValide
  };
  global.AnimotWan = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
