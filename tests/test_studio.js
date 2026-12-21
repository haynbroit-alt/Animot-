#!/usr/bin/env node
"use strict";
const assert = require("assert");
const fs = require("fs");
const path = require("path");

const studio = require("../studio-engine.js");
const voice = require("../voice-engine.js");

const root = path.resolve(__dirname, "..");
let n = 0;
function ok(cond, msg) {
  assert(cond, msg);
  n++;
}

// 1. Presets & HD cinema backdrops
ok(Array.isArray(studio.PRESETS) && studio.PRESETS.length === 6, "6 cinema presets");
for (const p of studio.PRESETS) {
  ok(p.id && p.labelEn && p.labelFr && p.bg, "preset fields " + p.id);
  const bgFile = path.join(root, p.bg);
  ok(fs.existsSync(bgFile), "backdrop exists: " + p.bg);
  const sz = fs.statSync(bgFile).size;
  ok(sz > 15000 && sz < 260000, "backdrop lightweight WebP (" + sz + "B): " + p.bg);
}
ok(studio.getPreset("unknown").id === "cinema", "fallback preset is cinema");

// 2. 4 expressive 3D casts (8 characters)
ok(Object.keys(studio.CASTS).length === 4, "4 casts");
for (const k of ["fruits", "animals", "plants", "objects"]) {
  const c = studio.getCast(k);
  for (const slot of [c.left, c.right]) {
    ok(slot && slot.id && slot.name && slot.img, "char fields " + k);
    const charFile = path.join(root, slot.img);
    ok(fs.existsSync(charFile), "char asset exists: " + slot.img);
    const sz = fs.statSync(charFile).size;
    ok(sz > 12000 && sz < 200000, "char asset lightweight WebP (" + sz + "B): " + slot.img);
  }
}

// 3. French elision engine
ok(studio.elideFr("On dirait que un jardin magique") === "On dirait qu'un jardin magique", "que un -> qu'un");
ok(studio.elideFr("On dirait que une étoile") === "On dirait qu'une étoile", "que une -> qu'une");
ok(studio.elideFr("On dirait que histoire commence") === "On dirait qu'histoire commence", "que + mute h -> qu'h");
ok(studio.elideFr("On dirait que le soleil brille") === "On dirait que le soleil brille", "que le unchanged");
ok(studio.elideFr("On parle de une aventure") === "On parle d'une aventure", "de une -> d'une");

// 4. Story generator EN & FR (with elision)
const enScenes = studio.buildStoryScenes("a glowing moon", "animals", "en");
ok(enScenes.length === 4, "4 EN scenes");
ok(enScenes[0].name === "Nilo" && enScenes[1].name === "Piu", "EN duo alternates");
ok(enScenes[0].line.includes("a glowing moon"), "EN story uses user idea");

const frScenes = studio.buildStoryScenes("un jardin magique sous les étoiles", "fruits", "fr");
ok(frScenes.length === 4, "4 FR scenes");
ok(frScenes[0].name === "Ruby" && frScenes[1].name === "Leo", "FR duo alternates");
ok(frScenes[0].line.includes("qu'un jardin magique"), "FR elision applied in dialogue");
ok(!frScenes[0].line.includes("que un"), "no 'que un' elision bug");

// 5. Voice engine
ok(Array.isArray(voice.STUDIO_VOICES) && voice.STUDIO_VOICES.length === 4, "4 studio voice profiles");
for (const v of voice.STUDIO_VOICES) {
  ok(v.id && v.elevenLabsId && v.partnerId && v.labelEn && v.labelFr, "voice profile " + v.id);
}
ok(voice.splitWords("  Hello   world  cinema ").length === 3, "splitWords normalizes whitespace");
const eng = voice.createEngine();
ok(eng.getMode() === "studio-fallback", "default mode is studio-fallback");
eng.setLocalApiKey("el_test_key_1234567890");
ok(eng.getMode() === "elevenlabs-local", "local key switches mode");
eng.setLocalApiKey("");
ok(eng.getMode() === "studio-fallback", "clearing local key returns to studio-fallback");
eng.dispose();

// 6. Cloudflare Pages Functions static verification
for (const rel of [
  "functions/api/elevenlabs/status.js",
  "functions/api/elevenlabs/tts.js",
  "functions/api/elevenlabs/sfx.js"
]) {
  const src = fs.readFileSync(path.join(root, rel), "utf8");
  ok(src.includes("ELEVENLABS_API_KEY"), rel + " uses server env ELEVENLABS_API_KEY");
  ok(!/sk_[a-zA-Z0-9]{20,}/.test(src), rel + " has no hardcoded secret");
}

console.log("studio v2 + 3D assets + elision + voice + functions: " + n + " verifications OK");
