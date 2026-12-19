// Cloudflare Worker route (see src/worker.js): POST /api/visualize
// Turns a customer's yard photo + idea into a photorealistic landscape concept.
//
// Environment variables (Cloudflare dashboard > Pages project > Settings > Variables):
//   AI_PROVIDER          "gemini" (default) or "openai"
//   GEMINI_API_KEY       Google AI Studio key        (secret)   — needed for gemini
//   GEMINI_IMAGE_MODEL   default "gemini-2.5-flash-image"; set to the newest Gemini image model ID
//   OPENAI_API_KEY       OpenAI key                  (secret)   — needed for openai
//   OPENAI_IMAGE_MODEL   default "gpt-image-1"
//   TURNSTILE_SECRET     optional; turns on Cloudflare Turnstile bot protection
//   DAILY_LIMIT          optional; designs per visitor per day (default 6). Needs KV binding VIZ_KV.

const STYLE_HINTS = {
  'rock-beds': 'clean river-rock beds with steel or paver edging, drought-tolerant shrubs',
  'xeriscape': 'low-water xeriscape with ornamental grasses, boulders, and native perennials suited to Kansas',
  'cottage': 'colorful cottage-garden beds with roses, perennials, and dark hardwood mulch',
  'modern': 'modern minimalist layout with clean lines, large-format pavers, and sculptural plants',
  'patio': 'a paver or flagstone patio with seating area and a fire pit',
  'lawn': 'a lush, freshly sodded, striped tall-fescue lawn with crisp edges',
  'privacy': 'a cedar privacy fence or evergreen screen',
  'trees': 'well-pruned shade or ornamental trees with mulched tree rings',
  'lighting': 'warm low-voltage landscape lighting shown at dusk',
  'deck': 'a new wood or composite deck with railings',
  'holiday': 'professionally installed Christmas lights on the roofline, trees, and shrubs at night',
};

const json = (obj, status = 200) => new Response(JSON.stringify(obj), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
});

export async function onRequestPost({ request, env }) {
  let body;
  try { body = await request.json(); } catch { return json({ error: 'Invalid request.' }, 400); }

  const idea = String(body.prompt || '').slice(0, 800).trim();
  const styles = (Array.isArray(body.styles) ? body.styles : []).filter(s => STYLE_HINTS[s]).slice(0, 5);
  const image = typeof body.image === 'string' ? body.image : null;
  const mode = body.mode === 'text' ? 'text' : 'photo';
  if (!idea && !styles.length) return json({ error: 'Tell us your idea or pick a style.' }, 400);
  if (mode === 'photo' && !image) return json({ error: 'Please upload a photo of your yard.' }, 400);
  if (image && image.length > 4_500_000) return json({ error: 'That photo is too large. Try a smaller one.' }, 413);

  const ip = request.headers.get('CF-Connecting-IP') || 'anon';

  // Optional bot protection
  if (env.TURNSTILE_SECRET) {
    const fd = new FormData();
    fd.append('secret', env.TURNSTILE_SECRET); fd.append('response', body.turnstile || ''); fd.append('remoteip', ip);
    const v = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: fd }).then(r => r.json());
    if (!v.success) return json({ error: 'Please complete the "I am human" check and try again.' }, 403);
  }

  // Optional per-visitor daily limit (protects your API bill)
  if (env.VIZ_KV) {
    const key = `viz:${ip}:${new Date().toISOString().slice(0, 10)}`;
    const used = parseInt(await env.VIZ_KV.get(key) || '0', 10);
    if (used >= parseInt(env.DAILY_LIMIT || '6', 10)) {
      return json({ error: "You've reached today's design limit. Send us your favorite concept and we'll take it from there!" }, 429);
    }
    await env.VIZ_KV.put(key, String(used + 1), { expirationTtl: 60 * 60 * 26 });
  }

  const styleText = styles.map(s => STYLE_HINTS[s]).join('; ');
  const prompt = mode === 'photo'
    ? `You are a professional landscape designer for Sand Creek Outdoor Services, a lawn and landscaping company in Kansas.
Edit this photo of the customer's property to show a realistic, buildable landscape concept.
Customer's idea: ${idea || '(none — use the selected styles)'}
${styleText ? 'Design direction: ' + styleText + '.' : ''}
Rules: keep the house, roofline, windows, doors, driveway, fences, utilities, camera angle, lighting, and season exactly as in the photo unless the customer asks to change them.
Only change the landscaping, lawn, beds, hardscape, or structures the customer describes. Use plants that thrive in USDA zone 6a/6b Kansas conditions.
The result must look like an actual photograph — photorealistic, natural scale, no text, no labels, no watermarks.`
    : `Photorealistic photograph of a residential yard in Kansas after a professional landscaping project by Sand Creek Outdoor Services.
Customer's idea: ${idea || '(none)'}
${styleText ? 'Design direction: ' + styleText + '.' : ''}
Natural daylight, eye-level real-estate photo, believable scale, plants suited to USDA zone 6 Kansas. No text, labels, or watermarks.`;

  try {
    const out = (env.AI_PROVIDER || 'gemini').toLowerCase() === 'openai'
      ? await openaiImage(env, prompt, mode === 'photo' ? image : null)
      : await geminiImage(env, prompt, mode === 'photo' ? image : null);
    return json({ ...out, note: 'AI concept for inspiration only — final design, plants, and pricing confirmed on-site.' });
  } catch (e) {
    console.error('visualize error', e && e.message);
    return json({ error: 'The designer is busy right now. Please try again in a minute.' }, 502);
  }
}

async function geminiImage(env, prompt, imageB64) {
  if (!env.GEMINI_API_KEY) throw new Error('GEMINI_API_KEY not set');
  const model = env.GEMINI_IMAGE_MODEL || 'gemini-2.5-flash-image';
  const parts = [{ text: prompt }];
  if (imageB64) parts.push({ inline_data: { mime_type: 'image/jpeg', data: imageB64 } });
  const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'x-goog-api-key': env.GEMINI_API_KEY },
    body: JSON.stringify({ contents: [{ role: 'user', parts }], generationConfig: { responseModalities: ['TEXT', 'IMAGE'] } }),
  });
  if (!r.ok) throw new Error(`Gemini ${r.status}: ${(await r.text()).slice(0, 300)}`);
  const data = await r.json();
  const img = (data.candidates?.[0]?.content?.parts || []).find(p => p.inlineData || p.inline_data);
  const d = img && (img.inlineData || img.inline_data);
  if (!d) throw new Error('Gemini returned no image');
  return { image: d.data, mime: d.mimeType || d.mime_type || 'image/png' };
}

async function openaiImage(env, prompt, imageB64) {
  if (!env.OPENAI_API_KEY) throw new Error('OPENAI_API_KEY not set');
  const model = env.OPENAI_IMAGE_MODEL || 'gpt-image-1';
  let r;
  if (imageB64) {
    const bytes = Uint8Array.from(atob(imageB64), c => c.charCodeAt(0));
    const fd = new FormData();
    fd.append('model', model); fd.append('prompt', prompt); fd.append('size', 'auto');
    fd.append('image', new Blob([bytes], { type: 'image/jpeg' }), 'yard.jpg');
    r = await fetch('https://api.openai.com/v1/images/edits', { method: 'POST', headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}` }, body: fd });
  } else {
    r = await fetch('https://api.openai.com/v1/images/generations', {
      method: 'POST', headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ model, prompt, size: '1536x1024' }),
    });
  }
  if (!r.ok) throw new Error(`OpenAI ${r.status}: ${(await r.text()).slice(0, 300)}`);
  const data = await r.json();
  return { image: data.data[0].b64_json, mime: 'image/png' };
}

export const onRequestGet = () => json({ error: 'Use POST' }, 405);
