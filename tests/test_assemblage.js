// ANIMOT assemblage d'images tests — counted, no network.
const assert = require("assert");
const A = require("../assemblage.js");
let n = 0; const ok = (c, m) => { assert(c, m); n++; };

ok(A.verdictLicence("CC0", "en").ok, "CC0 allowed");
ok(A.verdictLicence("Public domain", "en").ok, "public domain allowed");
ok(A.verdictLicence("CC BY 4.0", "fr").ok, "CC BY allowed");
ok(A.verdictLicence("CC BY 2.0", "en").ok, "CC BY 2.0 allowed");
ok(A.verdictLicence("mine", "en").ok, "own images allowed");
ok(A.verdictLicence("CC BY-SA 4.0", "en").blocked, "SA refused in this simple flow");
ok(A.verdictLicence("CC BY-NC 4.0", "en").blocked, "NC refused");
ok(A.verdictLicence("CC BY-ND 4.0", "en").blocked, "ND refused");
ok(A.verdictLicence("GFDL 1.2", "en").blocked, "GFDL refused");
ok(A.verdictLicence("", "fr").blocked, "unknown license blocked");
ok(A.verdictLicence(undefined, "en").blocked, "missing license blocked");

const images = [
  { title: "Sunrise", author: "Ana", license: "CC BY 4.0", url: "https://commons.wikimedia.org/x" },
  { title: "Bee", author: "Bob", license: "CC0", url: "https://commons.wikimedia.org/y" },
  { title: "Stolen", author: "Eve", license: "CC BY-NC 4.0", url: "https://example.com/z" },
  { title: "Lemon", author: "Leo", license: "Public domain", url: "https://commons.wikimedia.org/w" }
];
for (const m of [1, 2, 3]) {
  const plan = A.planAssemblage(images, m, "en");
  ok(plan.length === 3, m + " min: refused image excluded");
  ok(plan.reduce((a, s) => a + s.secondes, 0) === m * 60, m + " min plan exact seconds");
  ok(plan[0].ordre === 1 && plan[0].zoom === "avant", m + " min order + zoom in first");
  ok(plan[1].zoom === "arriere", m + " min zoom alternates");
  ok(plan.every(s => s.credit.includes("commons.wikimedia.org")), m + " min credits complete");
}
ok(A.planAssemblage(images, 9, "en").reduce((a, s) => a + s.secondes, 0) === 180, "clamped to 3 minutes");
ok(A.planAssemblage([], 1, "en").length === 0, "no images, no plan invented");

const a = A.analyser(images, 2, "en", "The garden wakes up");
ok(a.carte.images_utilisees === 3 && a.carte.images_refusees === 1, "proof card counts honest");
ok(a.carte.duree_s === 120, "proof card 2 minutes");
ok(a.pack.youtube.includes("Ana") && a.pack.youtube.includes("CC BY 4.0"), "pack carries credits");
ok(!a.pack.youtube.includes("Stolen"), "refused image never in pack");
ok(a.request.includes("ANIMOT picture assembly"), "request ready");
const fr = A.analyser(images, 1, "fr", "");
ok(fr.request.includes("assemblage") && fr.carte.titre.includes("jardin"), "french ready");
ok(A.SOURCES.length === 3 && A.SOURCES.every(s => s.url.startsWith("https://")), "official sources only");
ok(!A.analyser([{ title: "<script>x</script>", license: "CC0" }], 1, "en").carte.credits.join("").includes("<"), "xss stripped");
console.log("assemblage:", n, "verifications OK");
