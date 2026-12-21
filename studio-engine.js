// ANIMOT Studio Engine v2 — 60 FPS Cinema 3D Film Renderer
// Real HD 9:16 cinema film-set backdrops + full-body 3D studio characters (no human face),
// organic squash & stretch, active-speaker spotlight/zoom/bounce, atmospheric lighting integration,
// custom user photo Ken Burns mode, French elision engine, word-by-word cinema subtitles, HD export.
(function (global) {
  "use strict";

  var PRESETS = [
    {
      id: "cinema",
      labelEn: "Cinema Living Room",
      labelFr: "Cinéma 2050 · Salon",
      bg: "assets/studio/bg-cinema.webp",
      sky: ["#120d16", "#261a24", "#4d2f2e", "#8f5138", "#d48a4e"],
      accent: "#ffc766",
      accentSoft: "rgba(255,199,102,0.34)",
      particle: "#ffe0a3",
      particleKind: "mote",
      rim: "rgba(255,196,112,0.44)",
      tint: "rgba(255,174,88,0.08)",
      vignette: "rgba(8,5,12,0.52)",
      grain: 0.032
    },
    {
      id: "storybook",
      labelEn: "Moonlit Attic",
      labelFr: "Conte · Mansarde",
      bg: "assets/studio/bg-storybook.webp",
      sky: ["#0c1124", "#1b2445", "#35375c", "#69515e", "#b58563"],
      accent: "#ffd596",
      accentSoft: "rgba(255,213,150,0.32)",
      particle: "#fff0c4",
      particleKind: "stardust",
      rim: "rgba(186,216,255,0.40)",
      tint: "rgba(130,165,235,0.07)",
      vignette: "rgba(6,8,18,0.55)",
      grain: 0.035
    },
    {
      id: "neon",
      labelEn: "Rainy Night Street",
      labelFr: "Nuit Pluvieuse · Clip",
      bg: "assets/studio/bg-neon.webp",
      sky: ["#060a18", "#0d1630", "#1b2a4d", "#453a4a", "#8a5a3a"],
      accent: "#ffcf70",
      accentSoft: "rgba(255,207,112,0.32)",
      particle: "#ffd98c",
      particleKind: "bokeh",
      rim: "rgba(255,190,96,0.46)",
      tint: "rgba(48,96,178,0.08)",
      vignette: "rgba(4,6,16,0.54)",
      grain: 0.030
    },
    {
      id: "luxury",
      labelEn: "Grand Gold Salon",
      labelFr: "Luxe · Grand Salon",
      bg: "assets/studio/bg-luxury.webp",
      sky: ["#1c1512", "#382920", "#664c38", "#9e7c5a", "#d6b98d"],
      accent: "#f2d28b",
      accentSoft: "rgba(242,210,139,0.34)",
      particle: "#fae3b4",
      particleKind: "mote",
      rim: "rgba(255,222,148,0.45)",
      tint: "rgba(255,212,138,0.07)",
      vignette: "rgba(14,10,8,0.46)",
      grain: 0.028
    },
    {
      id: "watercolor",
      labelEn: "Morning Kitchen",
      labelFr: "Matin · Cuisine",
      bg: "assets/studio/bg-watercolor.webp",
      sky: ["#2c3a32", "#516356", "#889179", "#c7b08a", "#eed7b4"],
      accent: "#ffe59e",
      accentSoft: "rgba(255,229,158,0.34)",
      particle: "#fff5d6",
      particleKind: "mote",
      rim: "rgba(255,235,178,0.46)",
      tint: "rgba(255,220,152,0.08)",
      vignette: "rgba(18,16,12,0.36)",
      grain: 0.026
    },
    {
      id: "starlight",
      labelEn: "Aurora Terrace",
      labelFr: "Nuit Étoilée",
      bg: "assets/studio/bg-starlight.webp",
      sky: ["#040714", "#0a1333", "#122454", "#1c3b6e", "#2b597d"],
      accent: "#8be0ff",
      accentSoft: "rgba(139,224,255,0.34)",
      particle: "#d8f2ff",
      particleKind: "stardust",
      rim: "rgba(138,224,255,0.46)",
      tint: "rgba(86,188,255,0.08)",
      vignette: "rgba(2,5,14,0.52)",
      grain: 0.028
    }
  ];

  var CASTS = {
    fruits:  { left: { id: "ruby",  name: "Ruby",  img: "assets/studio/char-ruby.webp"  }, right: { id: "leo",   name: "Leo",   img: "assets/studio/char-leo.webp"   } },
    animals: { left: { id: "nilo",  name: "Nilo",  img: "assets/studio/char-nilo.webp"  }, right: { id: "piu",   name: "Piu",   img: "assets/studio/char-piu.webp"   } },
    plants:  { left: { id: "mimi",  name: "Mimi",  img: "assets/studio/char-mimi.webp"  }, right: { id: "sunny", name: "Sunny", img: "assets/studio/char-sunny.webp" } },
    objects: { left: { id: "lumi",  name: "Lumi",  img: "assets/studio/char-lumi.webp"  }, right: { id: "tico",  name: "Tico",  img: "assets/studio/char-tico.webp"  } }
  };

  function getPreset(id) {
    for (var i = 0; i < PRESETS.length; i++) {
      if (PRESETS[i].id === id) return PRESETS[i];
    }
    return PRESETS[0];
  }

  function getCast(key) {
    return CASTS[key] || CASTS.fruits;
  }

  // Natural French elision: "que un" -> "qu'un", "que une" -> "qu'une", "de une" -> "d'une", mute h, etc.
  function elideFr(text) {
    var s = String(text || "");
    // Mute-h common words in stories
    var muteH = "(?:histoire|heure|horizon|herbe|hiver|harmonie|ombre|hôtel|horloge|humour|habitude|héritage)";
    var vowel = "[aeiouyàâäéèêëîïôöùûüœæAEIOUYÀÂÄÉÈÊËÎÏÔÖÙÛÜŒÆ]";
    var reQue = new RegExp("\\b([Qq])ue\\s+(?=" + vowel + "|" + muteH + ")", "g");
    var reDe  = new RegExp("\\b([Dd])e\\s+(?=" + vowel + "|" + muteH + ")", "g");
    var reNe  = new RegExp("\\b([Nn])e\\s+(?=" + vowel + "|" + muteH + ")", "g");
    return s
      .replace(reQue, "$1u'")
      .replace(reDe, "$1'")
      .replace(reNe, "$1'");
  }

  function buildStoryScenes(idea, castKey, lang) {
    var cast = getCast(castKey);
    var A = cast.left.name;
    var B = cast.right.name;
    var clean = String(idea || "").trim();
    if (lang === "fr") {
      var sujet = clean || "le secret du salon lumineux";
      return [
        { speaker: 0, name: A, line: elideFr("Regarde cette lumière ce soir ! On dirait que " + sujet + " commence enfin.") },
        { speaker: 1, name: B, line: elideFr("Écoute bien… chaque détail raconte une histoire que personne n'a encore vue.") },
        { speaker: 0, name: A, line: elideFr("Alors on la joue ensemble, plan par plan, avec nos vraies voix.") },
        { speaker: 1, name: B, line: elideFr("Silence plateau ! Le monde entier va nous entendre parler.") }
      ];
    }
    var topic = clean || "the secret of the glowing night";
    return [
      { speaker: 0, name: A, line: "Look at the light tonight! It feels like " + topic + " is finally coming alive." },
      { speaker: 1, name: B, line: "Listen closely… every shadow holds a story nobody has ever filmed before." },
      { speaker: 0, name: A, line: "Then let's tell it together, shot by shot, in our own studio voices." },
      { speaker: 1, name: B, line: "Lights, camera, action! Everyone is about to hear us talk." }
    ];
  }

  function createParticles(count) {
    var arr = [];
    for (var i = 0; i < count; i++) {
      arr.push({
        x: Math.random(),
        y: Math.random(),
        r: 1.5 + Math.random() * 4.5,
        vx: (Math.random() - 0.5) * 0.012,
        vy: -0.005 - Math.random() * 0.014,
        phase: Math.random() * Math.PI * 2,
        alpha: 0.16 + Math.random() * 0.44
      });
    }
    return arr;
  }

  function wrapLines(ctx, words, maxWidth) {
    var lines = [];
    var current = [];
    words.forEach(function (w, idx) {
      var test = current.map(function (c) { return c.word; }).concat(w).join(" ");
      if (current.length && ctx.measureText(test).width > maxWidth) {
        lines.push(current);
        current = [{ word: w, idx: idx }];
      } else {
        current.push({ word: w, idx: idx });
      }
    });
    if (current.length) lines.push(current);
    return lines;
  }

  function preloadAssets() {
    var cache = {};
    if (typeof Image === "undefined") return cache;
    function load(src) {
      if (!src || cache[src]) return;
      var im = new Image();
      im.decoding = "async";
      im.src = src;
      cache[src] = im;
    }
    PRESETS.forEach(function (p) { load(p.bg); });
    Object.keys(CASTS).forEach(function (k) {
      load(CASTS[k].left.img);
      load(CASTS[k].right.img);
    });
    return cache;
  }

  function isReady(im) {
    return Boolean(im && im.complete && im.naturalWidth > 0);
  }

  function createStudio(canvas, voiceEngine) {
    var ctx = canvas.getContext("2d");
    var W = 720, H = 1280;
    canvas.width = W;
    canvas.height = H;

    var assetCache = preloadAssets();
    var presetId = "cinema";
    var castKey = "fruits";
    var lang = "en";
    var scenes = buildStoryScenes("", castKey, lang);
    var sceneIdx = 0;
    var activeWordIdx = 0;
    var playing = false;
    var rafId = null;
    var startTime = performance.now();
    var particles = createParticles(34);
    var customImages = [];
    var onSceneChange = null;
    var onPlayState = null;

    // Subtle film grain tile (generated once)
    var grainCanvas = typeof document !== "undefined" ? document.createElement("canvas") : null;
    if (grainCanvas) {
      grainCanvas.width = 128;
      grainCanvas.height = 128;
      var gctx = grainCanvas.getContext("2d");
      var img = gctx.createImageData(128, 128);
      for (var i = 0; i < img.data.length; i += 4) {
        var v = (Math.random() * 255) | 0;
        img.data[i] = v;
        img.data[i + 1] = v;
        img.data[i + 2] = v;
        img.data[i + 3] = 24;
      }
      gctx.putImageData(img, 0, 0);
    }

    function drawCoverImage(im, zoom, panX) {
      var scale = Math.max(W / im.naturalWidth, H / im.naturalHeight) * zoom;
      var dw = im.naturalWidth * scale;
      var dh = im.naturalHeight * scale;
      var dx = (W - dw) * (0.5 + (panX || 0));
      var dy = (H - dh) * 0.5;
      ctx.drawImage(im, dx, dy, dw, dh);
    }

    function drawBackdrop(t, preset) {
      // 1. User-imported pictures with smooth Ken Burns cinema motion
      if (customImages.length > 0) {
        var imgIdx = Math.floor(t / 4.5) % customImages.length;
        var imgEl = customImages[imgIdx];
        if (isReady(imgEl)) {
          var localT = (t % 4.5) / 4.5;
          drawCoverImage(imgEl, 1.05 + localT * 0.11, (localT - 0.5) * 0.14);
          var veil = ctx.createLinearGradient(0, 0, 0, H);
          veil.addColorStop(0, "rgba(8,10,22,0.28)");
          veil.addColorStop(0.55, "rgba(10,12,24,0.10)");
          veil.addColorStop(1, "rgba(6,8,18,0.72)");
          ctx.fillStyle = veil;
          ctx.fillRect(0, 0, W, H);
          return;
        }
      }

      // 2. Real HD 9:16 cinema film-set backdrop
      var bgImg = assetCache[preset.bg];
      if (isReady(bgImg)) {
        var dolly = 1.03 + Math.sin(t * 0.28) * 0.022;
        var pan = Math.sin(t * 0.19) * 0.06;
        drawCoverImage(bgImg, dolly, pan);
        // Subtle lower-third grounding gradient so subtitles stay ultra-legible
        var grad = ctx.createLinearGradient(0, H * 0.62, 0, H);
        grad.addColorStop(0, "rgba(6,8,18,0)");
        grad.addColorStop(0.65, "rgba(6,8,18,0.38)");
        grad.addColorStop(1, "rgba(4,6,14,0.78)");
        ctx.fillStyle = grad;
        ctx.fillRect(0, H * 0.62, W, H * 0.38);
        return;
      }

      // 3. Silent procedural cinema gradient fallback while image loads
      var sky = ctx.createLinearGradient(0, 0, 0, H);
      preset.sky.forEach(function (c, i) {
        sky.addColorStop(i / (preset.sky.length - 1), c);
      });
      ctx.fillStyle = sky;
      ctx.fillRect(0, 0, W, H);
    }

    function draw3DCharacter(charDef, anchorX, footY, t, state, preset) {
      var im = assetCache[charDef.img];
      var talking = Boolean(state.talking);
      var level = Math.max(0, Math.min(1, state.level || 0));
      var phase = state.phase || 0;

      // Living Pixar-style animation: gentle breathing squash & stretch, natural sway,
      // active-speaker spotlight + subtle zoom-in + voice-synced rhythm bounce.
      var breath = Math.sin(t * 2.1 + phase);
      var talkBounce = talking ? Math.sin(t * 10.5) * (4 + level * 9) : 0;
      var sway = Math.sin(t * 1.15 + phase) * (talking ? 0.022 : 0.011);
      var focusScale = talking ? (1.045 + level * 0.025) : 0.965;
      var scaleX = focusScale * (1 - breath * 0.008 - (talking ? level * 0.018 : 0));
      var scaleY = focusScale * (1 + breath * 0.010 + (talking ? level * 0.024 : 0));

      ctx.save();

      // Realistic soft grounded contact shadow on the set floor
      ctx.fillStyle = "rgba(3, 5, 14, 0.56)";
      ctx.beginPath();
      ctx.ellipse(anchorX, footY - 8, talking ? 114 : 98, 22, 0, 0, Math.PI * 2);
      ctx.fill();

      // Warm cinema backlight / speaker aura behind active character
      if (talking) {
        var auraY = footY - 360;
        var aura = ctx.createRadialGradient(anchorX, auraY, 30, anchorX, auraY, 240);
        aura.addColorStop(0, preset.rim);
        aura.addColorStop(0.55, "rgba(255,210,140,0.12)");
        aura.addColorStop(1, "rgba(255,255,255,0)");
        ctx.fillStyle = aura;
        ctx.beginPath();
        ctx.arc(anchorX, auraY, 240, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.translate(anchorX, footY + talkBounce);
      ctx.rotate(sway);
      ctx.scale(scaleX, scaleY);

      if (isReady(im)) {
        // Tall cinema framing (height ~695px on 720x1280 stage)
        var drawH = 695;
        var drawW = (im.naturalWidth / im.naturalHeight) * drawH;
        // Subtle dimming of non-speaking listener so speaker pops cinematically
        ctx.filter = talking ? "brightness(1.04) contrast(1.03)" : "brightness(0.88) contrast(1.01)";
        ctx.drawImage(im, -drawW / 2, -drawH, drawW, drawH);
        ctx.filter = "none";
      } else {
        // Clean silhouette placeholder only if image hasn't decoded yet
        ctx.fillStyle = "rgba(255,255,255,0.14)";
        ctx.beginPath();
        ctx.ellipse(0, -280, 95, 220, 0, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore();
    }

    function drawParticles(t, preset, level) {
      ctx.save();
      particles.forEach(function (p) {
        p.x = (p.x + p.vx * 0.05 + 1) % 1;
        p.y = (p.y + p.vy * 0.05 + 1) % 1;
        var px = p.x * W;
        var py = p.y * H;
        var pulse = 0.55 + 0.45 * Math.sin(t * 2.0 + p.phase) + level * 0.18;
        ctx.globalAlpha = Math.min(0.75, p.alpha * pulse);
        ctx.fillStyle = preset.particle;
        var rad = preset.particleKind === "bokeh" ? p.r * 2.2 : p.r * 0.7;
        ctx.beginPath();
        ctx.arc(px, py, rad, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.restore();
    }

    function drawSubtitlesAndWave(preset, scene) {
      var words = String(scene.line || "").trim().split(/\s+/).filter(Boolean);
      var wave = voiceEngine ? voiceEngine.getWaveform(24) : [];

      // Subtle glowing audio waveform pill
      var wx = W / 2, wy = H - 246;
      ctx.save();
      ctx.fillStyle = "rgba(8, 10, 22, 0.58)";
      ctx.beginPath();
      ctx.roundRect(wx - 110, wy - 18, 220, 36, 18);
      ctx.fill();
      ctx.strokeStyle = preset.accentSoft;
      ctx.lineWidth = 1.4;
      ctx.stroke();

      for (var i = 0; i < 24; i++) {
        var amp = Math.max(0.10, (wave[i] || 0) * 0.95 + (playing ? 0.08 : 0));
        var bh = 4 + amp * 22;
        var bx = wx - 92 + i * 8;
        ctx.fillStyle = preset.accent;
        ctx.globalAlpha = 0.55 + amp * 0.45;
        ctx.beginPath();
        ctx.roundRect(bx, wy - bh / 2, 4, bh, 2);
        ctx.fill();
      }
      ctx.restore();

      // Cinema lower-third subtitle card
      ctx.save();
      ctx.fillStyle = "rgba(7, 9, 20, 0.74)";
      ctx.beginPath();
      ctx.roundRect(38, H - 196, W - 76, 148, 26);
      ctx.fill();
      ctx.strokeStyle = preset.accentSoft;
      ctx.lineWidth = 1.8;
      ctx.stroke();

      // Speaker tag pill
      ctx.fillStyle = preset.accent;
      ctx.beginPath();
      ctx.roundRect(62, H - 212, 118, 32, 16);
      ctx.fill();
      ctx.fillStyle = "#120e08";
      ctx.font = "900 16px system-ui, -apple-system, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(String(scene.name || "").toUpperCase(), 121, H - 196);

      // Word-by-word kinetic cinema subtitles
      ctx.font = "800 28px system-ui, -apple-system, sans-serif";
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      var lines = wrapLines(ctx, words, W - 132).slice(0, 3);
      var lineH = 38;
      var startY = H - 168 + Math.max(0, (3 - lines.length) * 14);

      lines.forEach(function (line, li) {
        var totalW = 0;
        line.forEach(function (item, wi) {
          totalW += ctx.measureText(item.word + (wi < line.length - 1 ? " " : "")).width;
        });
        var curX = (W - totalW) / 2;
        var curY = startY + li * lineH;
        line.forEach(function (item, wi) {
          var isCurrent = playing && item.idx === activeWordIdx;
          var isSpoken = playing && item.idx < activeWordIdx;
          ctx.fillStyle = isCurrent ? preset.accent : (isSpoken ? "#ffffff" : "rgba(240, 244, 255, 0.88)");
          ctx.shadowColor = isCurrent ? preset.accent : "rgba(0,0,0,0.65)";
          ctx.shadowBlur = isCurrent ? 14 : 6;
          ctx.fillText(item.word, curX, curY);
          curX += ctx.measureText(item.word + (wi < line.length - 1 ? " " : "")).width;
        });
      });
      ctx.restore();
    }

    function renderFrame(now) {
      var t = (now - startTime) * 0.001;
      var preset = getPreset(presetId);
      var cast = getCast(castKey);
      var scene = scenes[sceneIdx] || scenes[0];
      var level = voiceEngine ? voiceEngine.getLevel() : 0;

      drawBackdrop(t, preset);
      drawParticles(t, preset, level);

      // Draw full-body 3D cinema duo standing in medium-full shot
      var leftTalk = scene.speaker === 0;
      var footY = H * 0.895;
      // Draw listener first, speaker on top for depth
      if (leftTalk) {
        draw3DCharacter(cast.right, W * 0.72, footY - 8, t, { talking: false, level: 0, phase: 2.1 }, preset);
        draw3DCharacter(cast.left,  W * 0.29, footY,     t, { talking: playing, level: level, phase: 0 }, preset);
      } else {
        draw3DCharacter(cast.left,  W * 0.29, footY - 8, t, { talking: false, level: 0, phase: 0 }, preset);
        draw3DCharacter(cast.right, W * 0.72, footY,     t, { talking: playing, level: level, phase: 2.1 }, preset);
      }

      // Unifying cinema ambient color grade + vignette so characters blend into the set lighting
      ctx.fillStyle = preset.tint;
      ctx.fillRect(0, 0, W, H);

      var vig = ctx.createRadialGradient(W / 2, H * 0.45, W * 0.36, W / 2, H * 0.5, H * 0.74);
      vig.addColorStop(0, "rgba(0,0,0,0)");
      vig.addColorStop(1, preset.vignette);
      ctx.fillStyle = vig;
      ctx.fillRect(0, 0, W, H);

      // Subtle cinema film grain
      if (grainCanvas) {
        ctx.save();
        ctx.globalAlpha = preset.grain;
        var ox = -((t * 97) % 128);
        var oy = -((t * 61) % 128);
        for (var gx = ox; gx < W; gx += 128) {
          for (var gy = oy; gy < H; gy += 128) {
            ctx.drawImage(grainCanvas, gx, gy);
          }
        }
        ctx.restore();
      }

      // Top discreet studio badge
      ctx.save();
      ctx.fillStyle = "rgba(8,10,22,0.52)";
      ctx.beginPath();
      ctx.roundRect(26, 26, 178, 36, 18);
      ctx.fill();
      ctx.fillStyle = preset.accent;
      ctx.beginPath();
      ctx.arc(46, 44, 5, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 14px system-ui, -apple-system, sans-serif";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText("ANIMOT STUDIO", 60, 44);
      ctx.restore();

      drawSubtitlesAndWave(preset, scene);

      rafId = requestAnimationFrame(renderFrame);
    }

    function playScene(index) {
      if (!playing) return;
      sceneIdx = index % scenes.length;
      activeWordIdx = 0;
      var sc = scenes[sceneIdx];
      onSceneChange && onSceneChange(sceneIdx, scenes.length, sc);
      if (voiceEngine) {
        voiceEngine.playChime(sceneIdx % 2 === 0 ? 523.25 : 659.25);
        voiceEngine.speakLine({
          text: sc.line,
          lang: lang,
          speakerSlot: sc.speaker,
          onWord: function (wIdx) { activeWordIdx = wIdx; },
          onDone: function () {
            if (!playing) return;
            setTimeout(function () {
              if (!playing) return;
              if (sceneIdx + 1 < scenes.length) {
                playScene(sceneIdx + 1);
              } else {
                stop();
              }
            }, 380);
          }
        });
      }
    }

    function play() {
      playing = true;
      onPlayState && onPlayState(true);
      if (voiceEngine) voiceEngine.startAmbience(presetId);
      playScene(0);
    }

    function stop() {
      playing = false;
      onPlayState && onPlayState(false);
      if (voiceEngine) {
        voiceEngine.stopSpeech();
        voiceEngine.stopAmbience();
      }
    }

    function exportPng(filename) {
      return new Promise(function (resolve) {
        if (!canvas.toBlob) { resolve(false); return; }
        canvas.toBlob(function (blob) {
          if (!blob) { resolve(false); return; }
          var url = URL.createObjectURL(blob);
          var a = document.createElement("a");
          a.href = url;
          a.download = filename || "animot-studio-hd.png";
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
          resolve(true);
        }, "image/png");
      });
    }

    function start() {
      if (!rafId) rafId = requestAnimationFrame(renderFrame);
    }

    function dispose() {
      stop();
      if (rafId) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
      customImages = [];
    }

    start();

    return {
      setPreset: function (id) {
        presetId = getPreset(id).id;
        if (playing && voiceEngine) voiceEngine.startAmbience(presetId);
      },
      getPresetId: function () { return presetId; },
      cyclePreset: function () {
        var idx = PRESETS.findIndex(function (p) { return p.id === presetId; });
        presetId = PRESETS[(idx + 1) % PRESETS.length].id;
        if (playing && voiceEngine) voiceEngine.startAmbience(presetId);
        return getPreset(presetId);
      },
      setCast: function (key) {
        castKey = CASTS[key] ? key : "fruits";
      },
      setStory: function (idea, cKey, l) {
        castKey = CASTS[cKey] ? cKey : castKey;
        lang = l === "fr" ? "fr" : "en";
        scenes = buildStoryScenes(idea, castKey, lang);
        sceneIdx = 0;
        activeWordIdx = 0;
      },
      setCustomImages: function (imgs) {
        customImages = Array.isArray(imgs) ? imgs : [];
      },
      play: play,
      stop: stop,
      isPlaying: function () { return playing; },
      exportPng: exportPng,
      onSceneChange: function (fn) { onSceneChange = fn; },
      onPlayState: function (fn) { onPlayState = fn; },
      dispose: dispose
    };
  }

  var api = {
    PRESETS: PRESETS,
    CASTS: CASTS,
    getPreset: getPreset,
    getCast: getCast,
    elideFr: elideFr,
    buildStoryScenes: buildStoryScenes,
    createStudio: createStudio
  };
  global.AnimotStudio = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
