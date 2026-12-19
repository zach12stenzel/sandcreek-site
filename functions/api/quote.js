// Cloudflare Worker route (see src/worker.js): POST /api/quote
// Emails each quote request from the contact form to the business via Resend (https://resend.com, free tier).
//
// Set these in Cloudflare Pages > Settings > Variables and Secrets (never in this file):
//   RESEND_API_KEY   secret; from resend.com > API Keys
//   QUOTE_TO_EMAIL   the inbox that receives quote requests
//   QUOTE_FROM       optional; e.g. "Sand Creek Website <quotes@sandcreekoutdoorservicesinc.ai>" once the
//                    domain is verified in Resend. Default: Resend's test sender (can only mail your own Resend account).
//
// Until RESEND_API_KEY and QUOTE_TO_EMAIL are set this answers 503, and the site falls back to opening a text message.

const MAX_FIELD = 4000;

export async function onRequestPost({ request, env }) {
  if (!env.RESEND_API_KEY || !env.QUOTE_TO_EMAIL) return json({ error: 'not_configured' }, 503);

  let fd;
  try { fd = await request.formData(); } catch { return json({ error: 'bad_request' }, 400); }
  if (fd.get('_gotcha')) return json({ ok: true }); // honeypot: quietly drop bots

  const get = (k) => String(fd.get(k) || '').trim().slice(0, MAX_FIELD);
  const name = get('name'), phone = get('phone'), email = get('email');
  if (!name || !phone) return json({ error: 'Name and phone are required.' }, 400);
  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json({ error: 'Please check the email address.' }, 400);

  const services = fd.getAll('services').map(String).join(', ') || 'Not specified';
  const rows = [
    ['Name', name], ['Phone', phone], ['Email', email || '—'], ['Address', get('address') || '—'],
    ['Services', services], ['Property type', get('property_type')], ['Timeline', get('timeline')],
    ['Details', get('message') || '—'],
  ];
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const html = `<h2>New quote request</h2><table cellpadding="6" style="border-collapse:collapse;font-family:sans-serif">${
    rows.map(([k, v]) => `<tr><td style="font-weight:bold;vertical-align:top">${k}</td><td style="white-space:pre-wrap">${esc(v)}</td></tr>`).join('')
  }</table><p style="color:#666;font-size:12px">Sent from the website quote form.</p>`;
  const text = rows.map(([k, v]) => `${k}: ${v}`).join('\n');

  // An AI Design Studio concept arrives as a small data: URL; attach it to the email.
  const attachments = [];
  const thumb = String(fd.get('design_thumb') || '');
  const m = thumb.match(/^data:image\/(png|jpe?g|webp);base64,([A-Za-z0-9+/=]+)$/);
  if (m && m[2].length < 2_000_000) attachments.push({ filename: `ai-design.${m[1] === 'jpeg' ? 'jpg' : m[1]}`, content: m[2] });

  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env.QUOTE_FROM || 'Sand Creek Website <onboarding@resend.dev>',
      to: [env.QUOTE_TO_EMAIL],
      ...(email ? { reply_to: email } : {}),
      subject: `Quote request: ${name} (${services.slice(0, 80)})`,
      html, text, attachments,
    }),
  });
  if (!r.ok) return json({ error: 'send_failed' }, 502);
  return json({ ok: true });
}

export const onRequestGet = () => json({ error: 'method_not_allowed' }, 405);

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json' } });
}
