// Cloudflare Worker entry: serves the static site (assets) and the two API routes.
import * as visualize from '../functions/api/visualize.js';
import * as quote from '../functions/api/quote.js';

const routes = { '/api/visualize': visualize, '/api/quote': quote };

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    const mod = routes[pathname.replace(/\/$/, '')];
    if (mod) {
      const handler = request.method === 'POST' ? mod.onRequestPost : mod.onRequestGet;
      if (!handler) return new Response('Method not allowed', { status: 405 });
      return handler({ request, env, ctx, waitUntil: ctx.waitUntil.bind(ctx) });
    }
    return env.ASSETS.fetch(request);
  },
};
