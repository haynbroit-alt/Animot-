// ANIMOT social pack tests — counted, no network.
const assert = require("assert");
const { pack, CAST } = require("../social.js");
let n = 0; const ok = (c, m) => { assert(c, m); n++; };

for (const key of Object.keys(CAST)) {
  const p = pack(key, "they look for the moon", "2", "en");
  ok(p.title.includes("ANIMOT"), key + " title");
  ok(p.youtube.includes("#animot"), key + " youtube tags");
  ok(p.tiktok.length <= 300, key + " tiktok short");
  ok(p.x.length <= 280, key + " x fits");
  ok(p.clips.length === 3 && p.clips[0].seconds === 25, key + " clips");
  ok(p.request.includes("2 min"), key + " request");
}
const fr = pack("fruits", "ils cherchent la lune", "1", "fr");
ok(fr.description.includes("parlent"), "fr description");
ok(fr.request.includes("français"), "fr request");
const xss = pack("animals", "<script>alert(1)</script>", "1", "en");
ok(!xss.title.includes("<"), "xss stripped");
ok(pack("inconnu", "", "3", "en").title.length > 5, "fallback cast");
console.log("social:", n, "verifications OK");
