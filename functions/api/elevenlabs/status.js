// Cloudflare Pages Function — GET /api/elevenlabs/status
// Checks whether ELEVENLABS_API_KEY is configured server-side (never exposes the key).
export async function onRequestGet(context) {
  const configured = Boolean(context.env && context.env.ELEVENLABS_API_KEY && String(context.env.ELEVENLABS_API_KEY).trim().length > 10);
  return new Response(JSON.stringify({
    provider: "elevenlabs",
    configured,
    models: ["eleven_multilingual_v2", "eleven_flash_v2_5"],
    features: { tts: configured, sfx: configured }
  }), {
    status: 200,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store"
    }
  });
}
