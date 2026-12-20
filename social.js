// ANIMOT social pack — prepared, never published without NOVARYS's yes.
// Distilled: Clip-preuve (vertical clips + proof card), Agent- (accessibility:
// big burned subtitles, plain words), Toon-o-Matic (series rhythm, styles),
// Hive studio (one production line). No code copied from those repos.
(function (global) {
  "use strict";
  const CAST = {
    animals: { en: "Nilo the fox + Piu the owl", fr: "Nilo le renard + Piu le hibou",
      tags: ["#talkinganimals", "#cartoon", "#kidsstories", "#animation"] },
    fruits: { en: "Ruby the strawberry + Leo the lemon", fr: "Ruby la fraise + Leo le citron",
      tags: ["#talkingfruits", "#cartoon", "#healthykids", "#animation"] },
    plants: { en: "Mimi the mint + Sunny the sunflower", fr: "Mimi la menthe + Sunny le tournesol",
      tags: ["#talkingplants", "#garden", "#cartoon", "#animation"] },
    objects: { en: "Living objects that talk", fr: "Objets vivants qui parlent",
      tags: ["#talkingobjects", "#cartoon", "#animation", "#funny"] }
  };
  const clean = s => String(s || "").replace(/[<>&"]/g, "").replace(/\s+/g, " ").trim().slice(0, 120);
  function titre(cast, idea, lang) {
    const i = clean(idea) || (lang === "fr" ? "ils plantent une graine qui parle" : "they plant a talking seed");
    const cap = i.charAt(0).toUpperCase() + i.slice(1);
    return lang === "fr" ? cap + " ! | ANIMOT" : cap + "! | ANIMOT";
  }
  function pack(castKey, idea, minutes, lang) {
    const cast = CAST[castKey] || CAST.animals;
    const who = lang === "fr" ? cast.fr : cast.en;
    const t = titre(castKey, idea, lang);
    const tags = cast.tags.concat(["#animot", "#shorts"]).join(" ");
    const desc = lang === "fr"
      ? who + " parlent, chantent et apprennent. Dessin animé " + minutes + " minute(s), voix et sous-titres. Fait avec ANIMOT. Dessin animé généré par IA."
      : who + " talk, sing and learn. A " + minutes + "-minute cartoon with voices and subtitles. Made with ANIMOT. AI-generated cartoon.";
    const hook = lang === "fr" ? "Attends la fin, la graine parle !" : "Wait for the end — the seed talks!";
    return {
      title: t, description: desc, hashtags: tags, hook: hook,
      youtube: t + "\n\n" + desc + "\n" + hook + "\n\n" + tags,
      tiktok: t + " " + hook + " " + tags,
      instagram: t + "\n" + desc + "\n" + tags,
      x: t + " " + hook + " " + cast.tags.slice(0, 2).join(" "),
      // Clip plan distilled from Clip-preuve: 20-30 s vertical clips, proof card.
      clips: [0, 1, 2].map(i => ({
        name: "clip-" + (i + 1), seconds: 25,
        note: lang === "fr" ? "Clip vertical 9:16, sous-titres brûlés, carte de preuve à la fin"
                            : "Vertical 9:16 clip, burned subtitles, proof card at the end"
      })),
      request: (lang === "fr" ? "Demande ANIMOT — " : "ANIMOT request — ") + who +
        " · " + minutes + " min · " + (lang === "fr" ? "français" : "English") +
        " · " + (clean(idea) || "talking seed")
    };
  }
  const api = { CAST, pack, titre };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  global.AnimotSocial = api;
})(typeof window !== "undefined" ? window : globalThis);
