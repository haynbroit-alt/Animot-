// ANIMOT Studio offline shell — caches core studio & HD 3D assets, API calls always hit network.
const CACHE = "animot-v7-cinema";
const SHELL = [
  "./",
  "index.html",
  "studio-engine.js",
  "voice-engine.js",
  "social.js",
  "buzz.js",
  "assemblage.js",
  "wan.js",
  "modeles.js",
  "manifest.webmanifest",
  "icon.svg",
  "assets/studio/bg-cinema.webp",
  "assets/studio/bg-storybook.webp",
  "assets/studio/bg-neon.webp",
  "assets/studio/bg-luxury.webp",
  "assets/studio/bg-watercolor.webp",
  "assets/studio/bg-starlight.webp",
  "assets/studio/char-ruby.webp",
  "assets/studio/char-leo.webp",
  "assets/studio/char-nilo.webp",
  "assets/studio/char-piu.webp",
  "assets/studio/char-mimi.webp",
  "assets/studio/char-sunny.webp",
  "assets/studio/char-lumi.webp",
  "assets/studio/char-tico.webp"
];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.pathname.startsWith("/api/") || url.pathname.endsWith(".mp4")) return;
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(res => {
      if (res.ok && res.type === "basic") {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
      }
      return res;
    }).catch(() => caches.match("index.html")))
  );
});
