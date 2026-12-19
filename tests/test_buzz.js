// ANIMOT buzz clipping tests — counted, no network.
const assert = require("assert");
const B = require("../buzz.js");
let n = 0; const ok = (c, m) => { assert(c, m); n++; };

const huge = B.scoreBuzz({ views: 50000000, likes: 2000000, comments: 50000, shares: 100000, hours: 48 });
const small = B.scoreBuzz({ views: 500, likes: 10, hours: 720 });
ok(huge.total > small.total, "huge audience scores higher");
ok(huge.tier === "enorme", "50M views = enormous audience");
ok(B.scoreBuzz({ views: 2000000 }).tier === "tres-grande", "2M = very large");
ok(huge.total <= 100 && small.total >= 0, "score bounded 0-100");
ok(B.scoreBuzz({}).total === 0, "no numbers = 0, never invented");

ok(B.verdictDroits({ rights: "mine" }, "en").ok, "own video allowed");
ok(B.verdictDroits({ rights: "cc-by", title: "Cats", author: "Ana", url: "https://x", license: "CC BY 4.0" }, "en").ok, "cc-by allowed");
ok(B.verdictDroits({ rights: "cc-by", title: "Cats", author: "Ana", url: "https://x", license: "CC BY 4.0" }, "en").credit.includes("Ana"), "credit line complete");
ok(B.verdictDroits({ rights: "permission" }, "fr").ok, "written permission allowed");
ok(B.verdictDroits({ rights: "commentary" }, "en").blocked, "others' video never republished");
ok(B.verdictDroits({ rights: "unknown" }, "en").blocked, "unknown rights blocked");
ok(B.verdictDroits({}, "fr").blocked, "missing rights blocked by default");

for (const m of [1, 2, 3]) {
  const plan = B.planClips({}, m, "en");
  ok(plan.reduce((a, s) => a + s.seconds, 0) === m * 60, m + " min plan exact seconds");
  ok(plan[0].name.toLowerCase().includes("hook"), m + " min hook first");
}
ok(B.planClips({}, 9, "en").reduce((a, s) => a + s.seconds, 0) === 180, "clamped to 3 minutes max");

const a = B.analyser({ title: "Talking cat", author: "Ana", url: "https://www.youtube.com/watch?v=x",
  views: 20000000, likes: 900000, rights: "cc-by", license: "CC BY 4.0" }, 2, "en");
ok(a.carte.republication_autorisee === true, "proof card allows cc-by");
ok(a.carte.clip_secondes === 120, "proof card 2 minutes");
ok(a.pack.youtube.includes("Credit:"), "pack carries credit");
ok(a.request.includes("ANIMOT buzz"), "request ready for Muse");
const blocked = B.analyser({ title: "Viral clip", views: 90000000, rights: "unknown" }, 1, "fr");
ok(blocked.carte.republication_autorisee === false, "huge buzz never overrides rights");
ok(blocked.carte.statut.includes("bloqué"), "blocked status honest");
ok(B.SOURCES.length === 4 && B.SOURCES.every(s => s.url.startsWith("https://")), "official sources only");
ok(!B.analyser({ title: "<script>x</script>", rights: "mine" }, 1, "en").carte.titre.includes("<"), "xss stripped");
console.log("buzz:", n, "verifications OK");
