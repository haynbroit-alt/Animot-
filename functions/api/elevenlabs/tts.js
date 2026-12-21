// Cloudflare Pages Function — POST /api/elevenlabs/tts
// Server-side proxy for ElevenLabs Text-to-Speech. Keeps ELEVENLABS_API_KEY 100% server-side.
const ALLOWED_VOICE_ID = /^[A-Za-z0-9]{10,40}$/;

export async function onRequestPost(context) {
  const apiKey = context.env && context.env.ELEVENLABS_API_KEY;
  if (!apiKey) {
    return new Response(JSON.stringify({ error: "ELEVENLABS_API_KEY not configured on server" }), {
      status: 503,
      headers: { "Content-Type": "application/json" }
    });
  }

  let payload;
  try {
    payload = await context.request.json();
  } catch {
    return new Response(JSON.stringify({ error: "Invalid JSON body" }), {
      status: 400,
      headers: { "Content-Type": "application/json" }
    });
  }

  const text = String(payload.text || "").trim().slice(0, 1200);
  const voiceId = String(payload.voiceId || "JBFqnCBsd6RMkjVDRZzb").trim();
  if (!text || !ALLOWED_VOICE_ID.test(voiceId)) {
    return new Response(JSON.stringify({ error: "Missing text or invalid voiceId" }), {
      status: 400,
      headers: { "Content-Type": "application/json" }
    });
  }

  const stability = Math.max(0, Math.min(1, Number(payload.stability ?? 0.45)));
  const similarity_boost = Math.max(0, Math.min(1, Number(payload.similarity_boost ?? 0.78)));
  const style = Math.max(0, Math.min(1, Number(payload.style ?? 0.35)));
  const model_id = payload.model_id === "eleven_flash_v2_5" ? "eleven_flash_v2_5" : "eleven_multilingual_v2";

  const upstream = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voiceId}`, {
    method: "POST",
    headers: {
      "xi-api-key": apiKey,
      "Content-Type": "application/json",
      "Accept": "audio/mpeg"
    },
    body: JSON.stringify({
      text,
      model_id,
      voice_settings: { stability, similarity_boost, style, use_speaker_boost: true }
    })
  });

  if (!upstream.ok) {
    return new Response(JSON.stringify({ error: "Upstream ElevenLabs error", status: upstream.status }), {
      status: upstream.status,
      headers: { "Content-Type": "application/json" }
    });
  }

  return new Response(upstream.body, {
    status: 200,
    headers: {
      "Content-Type": "audio/mpeg",
      "Cache-Control": "no-store"
    }
  });
}
