// ANIMOT Studio Voice & Audio Engine — ElevenLabs ready + intelligent local studio fallback.
// Zero hardcoded secrets. Uses server proxy (/api/elevenlabs/*) when deployed on Cloudflare Pages,
// optional user-supplied session key for local testing, and seamless Web Speech + Web Audio fallback.
(function (global) {
  "use strict";

  var STUDIO_VOICES = [
    {
      id: "narrator_cinema",
      labelEn: "Cinema Narrator",
      labelFr: "Narrateur Cinéma",
      tone: "warm-cinematic",
      elevenLabsId: "JBFqnCBsd6RMkjVDRZzb", // George (multilingual warm storyteller)
      partnerId: "XB0fDUnXU5powFXDhCwa",    // Charlotte (multilingual expressive)
      stability: 0.48,
      style: 0.40,
      pitchA: 1.04,
      pitchB: 1.18,
      rate: 0.96
    },
    {
      id: "storybook_soft",
      labelEn: "Storybook Tale",
      labelFr: "Conte Illustré",
      tone: "gentle-tale",
      elevenLabsId: "EXAVITQu4vr4xnSDxMaL", // Sarah (soft expressive)
      partnerId: "TX3LPaxmHKxFdv7VOQHJ",    // Liam (friendly)
      stability: 0.55,
      style: 0.32,
      pitchA: 1.12,
      pitchB: 0.95,
      rate: 0.93
    },
    {
      id: "clip_dynamic",
      labelEn: "Dynamic Clip",
      labelFr: "Clip Dynamique",
      tone: "energetic",
      elevenLabsId: "9BWtsMINqrJLrRacOk9x", // Aria (expressive upbeat)
      partnerId: "IKne3meq5aSn9XLyUdCD",    // Charlie (energetic)
      stability: 0.36,
      style: 0.58,
      pitchA: 1.08,
      pitchB: 1.22,
      rate: 1.05
    },
    {
      id: "duo_cartoon",
      labelEn: "Cartoon Duo",
      labelFr: "Duo Dessin Animé",
      tone: "playful",
      elevenLabsId: "cgSgspJ2msm6clMCkdW9", // Jessica (lively)
      partnerId: "N2lVS1w4EtoT3dr4eOWO",    // Callum (character)
      stability: 0.34,
      style: 0.62,
      pitchA: 1.18,
      pitchB: 0.92,
      rate: 1.02
    }
  ];

  var AMBIENCES = {
    cinema:     { freqs: [220, 277.18, 329.63, 440], sfxPrompt: "Soft warm cinematic golden hour meadow ambience with gentle breeze" },
    storybook:  { freqs: [196, 246.94, 293.66, 392], sfxPrompt: "Magical fairytale evening forest with soft distant chimes" },
    neon:       { freqs: [174.61, 220, 261.63, 349.23], sfxPrompt: "Warm dreamy synth pad atmospheric night pulse" },
    luxury:     { freqs: [261.63, 329.63, 392, 493.88], sfxPrompt: "Minimal warm acoustic studio resonance with soft shimmer" },
    watercolor: { freqs: [246.94, 293.66, 369.99, 493.88], sfxPrompt: "Gentle morning garden breeze with delicate harp harmonic" },
    starlight:  { freqs: [164.81, 246.94, 329.63, 415.30], sfxPrompt: "Peaceful starry night cosmic soft wind and crystalline bells" }
  };

  function getVoiceProfile(id) {
    for (var i = 0; i < STUDIO_VOICES.length; i++) {
      if (STUDIO_VOICES[i].id === id) return STUDIO_VOICES[i];
    }
    return STUDIO_VOICES[0];
  }

  function splitWords(text) {
    return String(text || "").trim().split(/\s+/).filter(Boolean);
  }

  function createEngine() {
    var audioCtx = null;
    var masterGain = null;
    var analyser = null;
    var recordDest = null;
    var padNodes = [];
    var activeAudio = null;
    var activeObjectUrls = [];
    var serverElevenLabs = false;
    var localApiKey = "";
    var muted = false;
    var ambientLevel = 0.28;
    var stability = 0.45;
    var expressivity = 0.42;
    var voiceProfileId = "narrator_cinema";
    var synthEnergy = 0;
    var energyDecayTimer = null;
    var currentUtterance = null;
    var freqData = null;

    function ensureAudio() {
      if (typeof window === "undefined") return null;
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      if (!audioCtx) {
        audioCtx = new AC();
        masterGain = audioCtx.createGain();
        masterGain.gain.value = muted ? 0 : 0.85;
        analyser = audioCtx.createAnalyser();
        analyser.fftSize = 256;
        analyser.smoothingTimeConstant = 0.72;
        freqData = new Uint8Array(analyser.frequencyBinCount);
        masterGain.connect(analyser);
        analyser.connect(audioCtx.destination);
        if (audioCtx.createMediaStreamDestination) {
          recordDest = audioCtx.createMediaStreamDestination();
          masterGain.connect(recordDest);
        }
      }
      if (audioCtx.state === "suspended") {
        audioCtx.resume().catch(function () {});
      }
      return audioCtx;
    }

    function checkServerStatus() {
      if (typeof fetch !== "function" || typeof location === "undefined" || location.protocol === "file:") {
        serverElevenLabs = false;
        return Promise.resolve({ configured: false, mode: getMode() });
      }
      return fetch("/api/elevenlabs/status", { method: "GET", cache: "no-store" })
        .then(function (r) { return r.ok ? r.json() : { configured: false }; })
        .then(function (d) {
          serverElevenLabs = Boolean(d && d.configured);
          return { configured: serverElevenLabs, mode: getMode() };
        })
        .catch(function () {
          serverElevenLabs = false;
          return { configured: false, mode: getMode() };
        });
    }

    function getMode() {
      if (serverElevenLabs) return "elevenlabs-proxy";
      if (localApiKey && localApiKey.trim().length > 10) return "elevenlabs-local";
      return "studio-fallback";
    }

    function setLocalApiKey(key) {
      localApiKey = String(key || "").trim();
      try {
        if (typeof sessionStorage !== "undefined") {
          if (localApiKey) sessionStorage.setItem("animot-el-key", localApiKey);
          else sessionStorage.removeItem("animot-el-key");
        }
      } catch (e) {}
    }

    function loadLocalApiKey() {
      try {
        if (typeof sessionStorage !== "undefined") {
          localApiKey = sessionStorage.getItem("animot-el-key") || "";
        }
      } catch (e) {}
      return Boolean(localApiKey);
    }

    function stopAmbience() {
      padNodes.forEach(function (n) {
        try { n.stop && n.stop(); } catch (e) {}
        try { n.disconnect && n.disconnect(); } catch (e) {}
      });
      padNodes = [];
    }

    function startAmbience(presetId) {
      stopAmbience();
      var ctx = ensureAudio();
      if (!ctx || muted || ambientLevel <= 0.01) return;
      var amb = AMBIENCES[presetId] || AMBIENCES.cinema;
      var padGain = ctx.createGain();
      var now = ctx.currentTime;
      padGain.gain.setValueAtTime(0.0001, now);
      padGain.gain.linearRampToValueAtTime(ambientLevel * 0.16, now + 1.2);

      var filter = ctx.createBiquadFilter();
      filter.type = "lowpass";
      filter.frequency.value = 680;
      filter.Q.value = 1.2;

      padGain.connect(filter);
      filter.connect(masterGain);
      padNodes.push(padGain, filter);

      amb.freqs.forEach(function (f, idx) {
        var osc = ctx.createOscillator();
        var oscGain = ctx.createGain();
        osc.type = idx % 2 === 0 ? "sine" : "triangle";
        osc.frequency.value = f * 0.5;
        osc.detune.value = (idx - 1.5) * 4;
        oscGain.gain.value = 0.25 / amb.freqs.length;
        osc.connect(oscGain);
        oscGain.connect(padGain);
        osc.start(now);
        padNodes.push(osc, oscGain);
      });
    }

    function playChime(freq) {
      var ctx = ensureAudio();
      if (!ctx || muted) return;
      var now = ctx.currentTime;
      var osc = ctx.createOscillator();
      var g = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq || 523.25, now);
      osc.frequency.exponentialRampToValueAtTime((freq || 523.25) * 1.5, now + 0.18);
      g.gain.setValueAtTime(0.001, now);
      g.gain.linearRampToValueAtTime(0.09, now + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, now + 0.42);
      osc.connect(g);
      g.connect(masterGain);
      osc.start(now);
      osc.stop(now + 0.45);
    }

    function revokeUrls() {
      activeObjectUrls.forEach(function (u) {
        try { URL.revokeObjectURL(u); } catch (e) {}
      });
      activeObjectUrls = [];
    }

    function stopSpeech() {
      synthEnergy = 0;
      if (energyDecayTimer) {
        clearInterval(energyDecayTimer);
        energyDecayTimer = null;
      }
      if (activeAudio) {
        try { activeAudio.pause(); } catch (e) {}
        activeAudio = null;
      }
      if (typeof window !== "undefined" && window.speechSynthesis) {
        try { window.speechSynthesis.cancel(); } catch (e) {}
      }
      currentUtterance = null;
      revokeUrls();
    }

    function fetchElevenLabsAudio(text, speakerSlot) {
      var prof = getVoiceProfile(voiceProfileId);
      var voiceId = speakerSlot === 1 ? prof.partnerId : prof.elevenLabsId;
      var body = {
        text: text,
        voiceId: voiceId,
        stability: stability,
        similarity_boost: 0.78,
        style: expressivity,
        model_id: "eleven_multilingual_v2"
      };
      if (serverElevenLabs) {
        return fetch("/api/elevenlabs/tts", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body)
        }).then(function (r) {
          if (!r.ok) throw new Error("Proxy TTS " + r.status);
          return r.blob();
        });
      }
      if (localApiKey) {
        return fetch("https://api.elevenlabs.io/v1/text-to-speech/" + encodeURIComponent(voiceId), {
          method: "POST",
          headers: {
            "xi-api-key": localApiKey,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg"
          },
          body: JSON.stringify({
            text: text,
            model_id: "eleven_multilingual_v2",
            voice_settings: { stability: stability, similarity_boost: 0.78, style: expressivity, use_speaker_boost: true }
          })
        }).then(function (r) {
          if (!r.ok) throw new Error("ElevenLabs TTS " + r.status);
          return r.blob();
        });
      }
      return Promise.reject(new Error("No ElevenLabs backend"));
    }

    function playAudioBlob(blob, words, onWord, onDone) {
      var ctx = ensureAudio();
      var url = URL.createObjectURL(blob);
      activeObjectUrls.push(url);
      var audio = new Audio(url);
      audio.crossOrigin = "anonymous";
      activeAudio = audio;
      if (ctx) {
        try {
          var src = ctx.createMediaElementSource(audio);
          src.connect(masterGain);
        } catch (e) {}
      }
      var lastIdx = -1;
      audio.ontimeupdate = function () {
        if (!audio.duration || !words.length) return;
        var ratio = Math.min(0.999, audio.currentTime / audio.duration);
        var idx = Math.floor(ratio * words.length);
        if (idx !== lastIdx) {
          lastIdx = idx;
          onWord && onWord(idx);
        }
      };
      audio.onended = function () {
        synthEnergy = 0;
        onDone && onDone();
      };
      audio.onerror = function () {
        synthEnergy = 0;
        onDone && onDone();
      };
      audio.play().catch(function () {
        onDone && onDone();
      });
    }

    function pickSpeechVoice(lang) {
      if (typeof window === "undefined" || !window.speechSynthesis) return null;
      var voices = window.speechSynthesis.getVoices() || [];
      var prefix = lang === "fr" ? "fr" : "en";
      var matching = voices.filter(function (v) { return (v.lang || "").toLowerCase().indexOf(prefix) === 0; });
      var premium = matching.filter(function (v) { return /natural|neural|google|samantha|thomas|amelie|daniel/i.test(v.name); });
      return premium[0] || matching[0] || voices[0] || null;
    }

    function speakFallback(text, lang, speakerSlot, words, onWord, onDone) {
      var prof = getVoiceProfile(voiceProfileId);
      var wordCount = Math.max(1, words.length);
      var estMs = Math.max(1900, wordCount * 340);
      var started = Date.now();
      var finished = false;

      function finish() {
        if (finished) return;
        finished = true;
        synthEnergy = 0;
        if (energyDecayTimer) {
          clearInterval(energyDecayTimer);
          energyDecayTimer = null;
        }
        onDone && onDone();
      }

      // Smooth simulated voice envelope + word ticker (works even in headless browsers where speechSynthesis is silent)
      var lastIdx = -1;
      energyDecayTimer = setInterval(function () {
        var elapsed = Date.now() - started;
        var p = Math.min(1, elapsed / estMs);
        var idx = Math.min(wordCount - 1, Math.floor(p * wordCount));
        if (idx !== lastIdx) {
          lastIdx = idx;
          onWord && onWord(idx);
        }
        // Expressive syllable-like mouth cadence
        synthEnergy = 0.25 + 0.65 * Math.abs(Math.sin(elapsed * 0.017) * Math.cos(elapsed * 0.009));
        if (elapsed >= estMs + 240) finish();
      }, 45);

      if (!muted && typeof window !== "undefined" && window.speechSynthesis && typeof SpeechSynthesisUtterance !== "undefined") {
        try {
          var u = new SpeechSynthesisUtterance(text);
          currentUtterance = u;
          u.lang = lang === "fr" ? "fr-FR" : "en-US";
          u.rate = prof.rate;
          u.pitch = speakerSlot === 1 ? prof.pitchB : prof.pitchA;
          var v = pickSpeechVoice(lang);
          if (v) u.voice = v;
          u.onboundary = function (ev) {
            if (ev.name === "word" && typeof ev.charIndex === "number") {
              var before = text.slice(0, ev.charIndex).trim();
              var idx = before ? before.split(/\s+/).length : 0;
              if (idx < wordCount) {
                lastIdx = idx;
                onWord && onWord(idx);
              }
            }
          };
          u.onend = function () { finish(); };
          u.onerror = function () { /* timer fallback completes cleanly */ };
          window.speechSynthesis.speak(u);
        } catch (e) {}
      }
    }

    function speakLine(opts) {
      stopSpeech();
      var text = String((opts && opts.text) || "").trim();
      var lang = (opts && opts.lang) === "fr" ? "fr" : "en";
      var speakerSlot = (opts && opts.speakerSlot) || 0;
      var onWord = opts && opts.onWord;
      var onDone = opts && opts.onDone;
      var words = splitWords(text);
      if (!words.length) {
        onDone && onDone();
        return;
      }
      onWord && onWord(0);

      if (!muted && (serverElevenLabs || localApiKey)) {
        fetchElevenLabsAudio(text, speakerSlot)
          .then(function (blob) { playAudioBlob(blob, words, onWord, onDone); })
          .catch(function () { speakFallback(text, lang, speakerSlot, words, onWord, onDone); });
      } else {
        speakFallback(text, lang, speakerSlot, words, onWord, onDone);
      }
    }

    function getLevel() {
      if (analyser && freqData && activeAudio && !activeAudio.paused) {
        analyser.getByteFrequencyData(freqData);
        var sum = 0;
        var bins = Math.min(28, freqData.length);
        for (var i = 1; i < bins; i++) sum += freqData[i];
        return Math.min(1, (sum / (bins * 165)));
      }
      return synthEnergy;
    }

    function getWaveform(bars) {
      var n = bars || 24;
      var out = new Array(n);
      if (analyser && freqData && activeAudio && !activeAudio.paused) {
        analyser.getByteFrequencyData(freqData);
        for (var i = 0; i < n; i++) {
          out[i] = freqData[Math.min(freqData.length - 1, i + 1)] / 255;
        }
        return out;
      }
      var t = Date.now() * 0.008;
      for (var j = 0; j < n; j++) {
        var center = 1 - Math.abs((j / (n - 1)) * 2 - 1);
        out[j] = synthEnergy * (0.35 + 0.65 * center * Math.abs(Math.sin(t + j * 0.55)));
      }
      return out;
    }

    function setMuted(m) {
      muted = Boolean(m);
      if (masterGain && audioCtx) {
        masterGain.gain.setTargetAtTime(muted ? 0 : 0.85, audioCtx.currentTime, 0.04);
      }
      if (muted) stopSpeech();
    }

    function getRecordStream() {
      ensureAudio();
      return recordDest ? recordDest.stream : null;
    }

    function dispose() {
      stopSpeech();
      stopAmbience();
      if (audioCtx) {
        try { audioCtx.close(); } catch (e) {}
        audioCtx = null;
      }
    }

    loadLocalApiKey();

    return {
      VOICES: STUDIO_VOICES,
      AMBIENCES: AMBIENCES,
      checkServerStatus: checkServerStatus,
      getMode: getMode,
      setLocalApiKey: setLocalApiKey,
      hasLocalApiKey: function () { return Boolean(localApiKey); },
      setVoiceProfile: function (id) { voiceProfileId = getVoiceProfile(id).id; },
      getVoiceProfile: function () { return getVoiceProfile(voiceProfileId); },
      setSettings: function (s) {
        if (!s) return;
        if (typeof s.stability === "number") stability = Math.max(0, Math.min(1, s.stability));
        if (typeof s.expressivity === "number") expressivity = Math.max(0, Math.min(1, s.expressivity));
        if (typeof s.ambientLevel === "number") ambientLevel = Math.max(0, Math.min(1, s.ambientLevel));
      },
      startAmbience: startAmbience,
      stopAmbience: stopAmbience,
      playChime: playChime,
      speakLine: speakLine,
      stopSpeech: stopSpeech,
      getLevel: getLevel,
      getWaveform: getWaveform,
      setMuted: setMuted,
      isMuted: function () { return muted; },
      getRecordStream: getRecordStream,
      dispose: dispose
    };
  }

  var api = {
    STUDIO_VOICES: STUDIO_VOICES,
    AMBIENCES: AMBIENCES,
    getVoiceProfile: getVoiceProfile,
    splitWords: splitWords,
    createEngine: createEngine
  };
  global.AnimotVoice = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
