// ANIMOT assemblage d'images — au lieu de créer des vidéos, assembler des
// images légalement libres en une belle vidéo 1 à 3 minutes.
// Licences vérifiées avant usage : CC0 / domaine public / CC BY acceptées,
// NC / ND / SA / inconnue refusées. Crédits complets toujours gardés.
(function (global) {
  "use strict";
  const clean = s => String(s || "").replace(/[<>&"]/g, "").replace(/\s+/g, " ").trim().slice(0, 160);
  const TRANSITIONS = ["fade", "smoothleft", "circleopen", "fadeblack", "slideup", "dissolve"];

  // Portes officielles d'images libres, ouvertes par l'utilisateur.
  const SOURCES = [
    { id: "commons", label: { en: "Wikimedia Commons · free images", fr: "Wikimedia Commons · images libres" },
      url: "https://commons.wikimedia.org/w/index.php?search=fruit+garden&title=Special:MediaSearch&type=image" },
    { id: "openverse", label: { en: "Openverse · CC images", fr: "Openverse · images CC" },
      url: "https://openverse.org/search/image?q=garden%20fruit&license_type=all-cc" },
    { id: "nasa", label: { en: "NASA Images · public domain", fr: "NASA Images · domaine public" },
      url: "https://images.nasa.gov/" }
  ];

  function verdictLicence(licence, lang) {
    const fr = lang === "fr";
    const l = clean(licence).toLowerCase();
    const ok = l.startsWith("cc0") || l.includes("public domain") ||
               l.includes("domaine public") || /^cc by( \d|\/|$)/.test(l) ||
               l === "mine" || l === "à moi";
    if (ok) return { ok: true, blocked: false, code: l === "mine" || l === "à moi" ? "MINE" : "LIBRE",
      label: fr ? "Image libre vérifiée : assemblage permis, crédit gardé."
                : "Verified free image: assembly allowed, credit kept." };
    return { ok: false, blocked: true, code: "REFUSEE",
      label: fr ? "Licence refusée ou inconnue : image jamais utilisée. Choisis CC0, domaine public, CC BY, ou tes propres images."
                : "Refused or unknown license: image never used. Choose CC0, public domain, CC BY, or your own images." };
  }

  function creditLine(img) {
    return [clean(img.title || img.titre), clean(img.author || img.auteur),
            clean(img.license || img.licence), clean(img.url || img.page)]
      .filter(Boolean).join(" · ");
  }

  // Plan exact d'assemblage : ordre gardé, secondes par image, zoom, transition.
  function planAssemblage(images, minutes, lang) {
    const fr = lang === "fr";
    const list = (images || []).filter(img => verdictLicence(img.license || img.licence, lang).ok);
    const secs = Math.min(180, Math.max(60, (Number(minutes) || 1) * 60));
    const n = Math.max(1, list.length);
    const base = Math.floor(secs / n), reste = secs - base * n;
    let at = 0;
    return list.map((img, i) => {
      const d = base + (i < reste ? 1 : 0);
      const seg = { ordre: i + 1, title: clean(img.title || img.titre), debut_s: at,
        secondes: d, zoom: i % 2 === 0 ? "avant" : "arriere",
        transition: TRANSITIONS[i % TRANSITIONS.length],
        licence: clean(img.license || img.licence), credit: creditLine(img),
        subtitles: fr ? "Sous-titres gros, brûlés, lisibles sans le son"
                      : "Big burned subtitles, readable muted",
        format: "720×1280 vertical 9:16" };
      at += d; return seg;
    });
  }

  function analyser(images, minutes, lang, idee) {
    const fr = lang === "fr";
    const toutes = images || [];
    const plan = planAssemblage(toutes, minutes, lang);
    const refusees = toutes.filter(img => !verdictLicence(img.license || img.licence, lang).ok);
    const credits = plan.map(p => p.credit).filter(Boolean);
    const titre = clean(idee) || (fr ? "Le jardin se réveille" : "The garden wakes up");
    const pack = {
      youtube: titre + "\n" + (fr ? "Images libres assemblées par ANIMOT. Crédits :\n"
                                   : "Free images assembled by ANIMOT. Credits:\n") +
        credits.join("\n") + "\n#animot #images #jardin",
      tiktok: titre + " #animot #images #garden",
      instagram: titre + "\n" + credits.join("\n") + "\n#animot",
      x: titre + " #animot"
    };
    const carte = { projet: "ANIMOT assemblage d'images", titre,
      images_utilisees: plan.length, images_refusees: refusees.length,
      duree_s: plan.reduce((a, s) => a + s.secondes, 0), credits,
      statut: plan.length ? "brouillon préparé, non publié" : "bloqué : aucune image libre vérifiée",
      date: new Date().toISOString().slice(0, 10) };
    const request = (fr ? "Demande ANIMOT assemblage — " : "ANIMOT picture assembly request — ") +
      titre + " · " + minutes + " min · " + plan.length +
      (fr ? " images libres vérifiées" : " verified free images");
    return { plan, refusees: refusees.length, credits, pack, carte, request };
  }

  const api = { SOURCES, TRANSITIONS, verdictLicence, creditLine, planAssemblage, analyser };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.AnimotAssemblage = api;
})(typeof window !== "undefined" ? window : globalThis);
