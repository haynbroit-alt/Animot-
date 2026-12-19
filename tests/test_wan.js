#!/usr/bin/env node
// Vérifications WAN 2.2 dans ANIMOT, comptées.
const W = require("../wan.js");
let ok = [];
const check = (nom, cond) => { ok.push(!!cond); console.log((cond ? "OK " : "ÉCHEC ") + nom); };

const d = W.construireDemande("Nilo le renard et Piu le hibou", "ils cherchent la lune", "ouverture");
check("prompt contient la fiche verrouillée Nilo+Piu", d.prompt.includes("Nilo") && d.prompt.includes("Piu"));
check("même graine à chaque demande (personnage constant au mieux)",
  W.construireDemande("Nilo le renard et Piu le hibou", "autre idée", "autre plan").graine === d.graine);
check("vertical 480x832, 5 s, 24 images/s", d.largeur === 480 && d.hauteur === 832 && d.dureeSecondes === 5 && d.imagesParSeconde === 24);
check("prompt négatif anti-humain/texte", d.promptNegatif.includes("human") && d.promptNegatif.includes("text"));
check("note honnête voix Kokoro, pas WAN", d.note.includes("Kokoro"));
const copie = W.demandeCopiable(d);
check("demande copiable complète", copie.includes("WAN 2.2") && copie.includes("Prompt :") && copie.includes("graine"));
check("4 espaces publics gratuits listés", W.ESPACES_PUBLICS.length === 4 && W.ESPACES_PUBLICS.every(u => u.startsWith("https://huggingface.co/spaces/")));
check("espace personnel hf.space accepté", W.espacePersonnelValide("https://lhassan-animot.hf.space"));
check("espace public refusé pour le jeton", !W.espacePersonnelValide("https://huggingface.co/spaces/Xaled/wan2-2-ti2v-5b"));
check("http refusé pour le jeton", !W.espacePersonnelValide("http://lhassan-animot.hf.space"));
check("animal inconnu = repli Nilo+Piu sans crash", W.construireDemande("?", "", "").prompt.includes("Nilo"));
console.log(ok.filter(Boolean).length + "/" + ok.length + " vérifications WAN");
process.exit(ok.every(Boolean) ? 0 : 1);
