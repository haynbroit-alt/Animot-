// Cloudflare Pages Function — POST /api/elevenlabs/sfx
// Server-side proxy for ElevenLabs Sound Effects generation.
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

  const text = String(payload.text || "").trim().slice(0, 400);
  const duration_seconds = Math.max(1, Math.min(12, Number(payload.duration_seconds ?? 4)));
  if (!text) {
    return new Response(JSON.stringify({ error: "Missing sound prompt" }), {
      status: 400,
      headers: { "Content-Type": "application/json" }
    });
  }

  const upstream = await fetch("https://api.elevenlabs.io/v1/sound-generation", {
    method: "POST",
    headers: {
      "xi-api-key": apiKey,
      "Content-Type": "application/json",
      "Accept": "audio/mpeg"
    },
    body: JSON.stringify({ text, duration_seconds, prompt_influence: 0.45 })
  });

  if (!upstream.ok) {
    return new Response(JSON.stringify({ error: "Upstream ElevenLabs SFX error", status: upstream.status }), {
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
