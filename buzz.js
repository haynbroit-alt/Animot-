// ANIMOT buzz clipping — choose huge-audience videos, clip 1-3 min, rights first.
// Trend discovery only through official platform surfaces (no scraping, no bots).
// Never republishes other people's content: own / CC BY / written permission,
// or a transformative original-commentary plan only. Unknown rights = blocked.
(function (global) {
  "use strict";
  const clean = s => String(s || "").replace(/[<>&"]/g, "").replace(/\s+/g, " ").trim().slice(0, 160);
  const num = v => { const n = Number(String(v || "").replace(/[^0-9.]/g, "")); return isFinite(n) && n > 0 ? n : 0; };

  // Official discovery doors, opened by the user in the platform itself.
  const SOURCES = [
    { id: "youtube-cc", label: { en: "YouTube · Creative Commons (reuse allowed)", fr: "YouTube · Creative Commons (réutilisation permise)" },
      url: "https://www.youtube.com/results?search_query=talking+animals+cartoon&sp=EgIwAQ%253D%253D" },
    { id: "tiktok-trends", label: { en: "TikTok Creative Center · Trends", fr: "TikTok Creative Center · Tendances" },
      url: "https://ads.tiktok.com/business/creativecenter" },
    { id: "youtube-trending", label: { en: "YouTube · Trending", fr: "YouTube · Tendances" },
      url: "https://www.youtube.com/feed/trending" },
    { id: "wikimedia", label: { en: "Wikimedia Commons · free videos", fr: "Wikimedia Commons · vidéos libres" },
      url: "https://commons.wikimedia.org/w/index.php?search=video&title=Special:MediaSearch&type=video" }
  ];

  // Buzz score from numbers the user reads on the platform (never scraped).
  // Huge audience first, then engagement rate, then freshness.
  function scoreBuzz(c) {
    const views = num(c.views), likes = num(c.likes), comments = num(c.comments),
          shares = num(c.shares), hours = num(c.hours) || 720;
    const audience = Math.min(60, Math.log10(views + 1) * 8);            // 1M views ≈ 48, 100M ≈ 60
    const engagement = views ? Math.min(25, ((likes + comments * 3 + shares * 5) / views) * 250) : 0;
    const velocity = Math.min(15, Math.log10(views / Math.max(hours, 1) + 1) * 4);
    const total = Math.round(Math.min(100, audience + engagement + velocity));
    const tier = views >= 10000000 ? "enorme" : views >= 1000000 ? "tres-grande" :
                 views >= 100000 ? "grande" : "petite";
    return { total, audience: Math.round(audience), engagement: Math.round(engagement),
             velocity: Math.round(velocity), tier, views };
  }

  // Rights gate. This is the law of the feature.
  function verdictDroits(c, lang) {
    const fr = lang === "fr";
    const base = { credit: "", blocked: false };
    switch (c.rights) {
      case "mine":
        return { ...base, code: "MINE", ok: true,
          label: fr ? "Ta vidéo : clip libre, c'est à toi." : "Your video: clip freely, it is yours." };
      case "cc-by":
        return { ...base, code: "CC-BY", ok: true,
          credit: creditLine(c),
          label: fr ? "Creative Commons BY : réutilisation permise avec crédit complet."
                    : "Creative Commons BY: reuse allowed with full credit." };
      case "cc0":
        return { ...base, code: "CC0", ok: true, credit: creditLine(c),
          label: fr ? "CC0 / domaine public : réutilisation permise, crédit gardé par respect."
                    : "CC0 / public domain: reuse allowed, credit kept out of respect." };
      case "permission":
        return { ...base, code: "PERMISSION", ok: true, credit: creditLine(c),
          label: fr ? "Autorisation écrite du créateur : garder la preuve, créditer."
                    : "Written permission from the creator: keep the proof, give credit." };
      case "commentary":
        return { ...base, code: "COMMENTARY-ONLY", ok: false, blocked: true,
          label: fr ? "Vidéo des autres sans autorisation : jamais republiée. Seulement ton commentaire original qui explique pourquoi ça a buzzé, courts extraits au service de ton analyse, lien vers l'original."
                    : "Someone else's video without permission: never republished. Only your original commentary explaining why it went viral, short excerpts serving your analysis, link to the original." };
      default:
        return { ...base, code: "UNKNOWN", ok: false, blocked: true,
          label: fr ? "Droits inconnus : bloqué. Choisis une vidéo à toi, Creative Commons, ou demande l'autorisation écrite."
                    : "Unknown rights: blocked. Choose your own video, a Creative Commons one, or ask for written permission." };
    }
  }
  function creditLine(c) {
    return [clean(c.title) || "Untitled", clean(c.author) || "unknown author",
            clean(c.url), clean(c.license) || "license to verify"].filter(Boolean).join(" · ");
  }

  // Automatic 1-3 minute clip plan: hook first, best moments, subtitles, proof.
  function planClips(c, minutes, lang) {
    const fr = lang === "fr";
    const secs = Math.min(180, Math.max(60, (Number(minutes) || 1) * 60));
    const parts = secs === 60 ? [8, 42, 10] : secs === 120 ? [10, 45, 45, 20] : [10, 55, 55, 40, 20];
    const names = fr ? ["Accroche : le moment le plus fort d'abord", "Meilleur moment 1",
      "Meilleur moment 2", "Ton commentaire original : pourquoi ça a buzzé", "Fin + lien vers l'original"]
      : ["Hook: strongest moment first", "Best moment 1", "Best moment 2",
         "Your original commentary: why it went viral", "Ending + link to the original"];
    let at = 0;
    return parts.map((p, i) => {
      const seg = { name: names[Math.min(i, names.length - 1)], start: at, seconds: p,
        subtitles: fr ? "Sous-titres gros, brûlés, lisibles sans le son" : "Big burned subtitles, readable muted",
        format: "720×1280 vertical 9:16" };
      at += p; return seg;
    }).concat([]);
  }

  function analyser(c, minutes, lang) {
    const fr = lang === "fr";
    const score = scoreBuzz(c), droits = verdictDroits(c, lang);
    const plan = planClips(c, minutes, lang);
    const title = clean(c.title) || (fr ? "Vidéo buzz" : "Buzz video");
    const hook = fr ? "Pourquoi des millions de gens ont regardé ça ?"
                    : "Why did millions of people watch this?";
    const pack = {
      youtube: title + " — " + hook + "\n" +
        (droits.credit ? (fr ? "Crédit : " : "Credit: ") + droits.credit + "\n" : "") +
        (c.url ? (fr ? "Original : " : "Original: ") + clean(c.url) + "\n" : "") +
        "#animot #clipping #buzz",
      tiktok: hook + " " + title + " #animot #buzz #clipping",
      instagram: title + "\n" + hook + "\n#animot #buzz #clipping",
      x: hook + " " + title + " #animot"
    };
    const carte = {
      source: clean(c.url), titre: title, auteur: clean(c.author),
      vues_lues_par_utilisateur: score.views, score_buzz: score.total, audience: score.tier,
      droits: droits.code, republication_autorisee: droits.ok, credit: droits.credit,
      clip_secondes: plan.reduce((a, s) => a + s.seconds, 0),
      statut: droits.ok ? "brouillon préparé, non publié" : "bloqué droits, commentaire original seulement",
      date: new Date().toISOString().slice(0, 10)
    };
    const request = (fr ? "Demande ANIMOT buzz — " : "ANIMOT buzz request — ") + title +
      " · " + minutes + " min · score " + score.total + "/100 · " + droits.code +
      (c.url ? " · " + clean(c.url) : "");
    return { score, droits, plan, pack, carte, request, hook };
  }

  const api = { SOURCES, scoreBuzz, verdictDroits, planClips, analyser, creditLine };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.AnimotBuzz = api;
})(typeof window !== "undefined" ? window : globalThis);
