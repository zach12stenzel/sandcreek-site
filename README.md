# Sand Creek Outdoor Services: website

A static, multi-page site with an AI landscape design tool. The site is built to deploy as a **Cloudflare Worker with static assets** (`wrangler.toml`, `src/worker.js`), which hosts the static files and runs `/api/visualize` and `/api/quote`. It's free for this size of site.

## Pages
| File | Tab |
|---|---|
| index.html | Home: B-roll hero, service categories, crew reels, social feeds |
| lawn-care.html | Mowing · Fertilizing · Aeration · Seeding · Sod · Renovations |
| landscaping.html | Landscape install & maintenance · Shrub trimming/removal · Irrigation repair & controls |
| tree-services.html | Tree trimming · Tree removal · Stump grinding · Land clearing |
| construction.html | Decks & fences · Excavation/drainage/grading · Driveways · Minor demolition |
| seasonal.html | Leaf removal & fall cleanup · Snow removal · Christmas light installation |
| snow-removal-newton-ks.html | Snow removal search landing page (linked from Seasonal and the footer) |
| property-services.html | Junk removal · Handyman repairs |
| gallery.html | Filterable photo gallery, lightbox, B-roll reels |
| design-studio.html | AI Design Studio |
| contact.html | Quote form (pre-fills from service buttons and AI designs) |
| privacy.html | Privacy policy (linked in the footer) |
| 404.html | Shown by Cloudflare for any missing page |

## 1. Fill in your business details
Open `build.py`, edit the `CONFIG` block (phone, city, Facebook / Instagram / Google Business links, review link), then run:
```
python3 build.py
```
All pages, `sitemap.xml`, `robots.txt`, `site.webmanifest` and `_headers` are regenerated. Service descriptions live in `GROUPS` in the same file.

**Email address (optional).** No email is stored in the code. To show one on the site, build with it set:
`SITE_EMAIL=you@yourbusiness.com python3 build.py`. Without it, the site shows "Text us" links instead.

## 2. Social plugins
* **Facebook**: the official Page Plugin. It works once `facebook_url` points to a public Facebook Page.
* **Instagram**: shows a photo grid that links to your profile. For a live feed, either paste post URLs into `instagram_posts` (official embed) or create a free feed at behold.so and paste its id into `behold_feed_id`.
* **Google Business Profile**: a Maps embed, a "Write a review" button (`google_review_url`, from Google Business → Ask for reviews), and LocalBusiness structured data with `sameAs` links so Google ties the site to your profile.
* Optional: Google Analytics 4 (`ga4_id`).

## 3. Quote form (`functions/api/quote.js`)
The form posts to the built-in `/api/quote` function, which emails each request to you through Resend (free tier: 3,000 emails/month). The reply-to is the customer's email, and AI Design Studio concepts arrive as an attachment.

In Cloudflare → Workers & Pages → sandcreek-site → Settings → Variables and secrets, add:
| Variable | Value |
|---|---|
| `RESEND_API_KEY` (secret) | From resend.com → API Keys |
| `QUOTE_TO_EMAIL` (secret) | The inbox that should receive quote requests |
| `QUOTE_FROM` | Optional, e.g. `Sand Creek Website <quotes@sandcreekoutdoorservicesinc.ai>` after you verify the domain in Resend |

Until those are set, the form opens a text message to your phone with the request filled in, so no lead is lost.

## 4. AI Design Studio (`functions/api/visualize.js`)
Customers upload a yard photo and describe their idea. The function asks an image-editing model to change **only the landscaping** and keep the house, angle and lighting. The page then shows a before/after slider and a "Get a quote for this design" button.

**Recommended model: Google Gemini image editing ("Nano Banana").** It is strong at changing only what was asked while staying faithful to the original photo, which is the key requirement for a real yard. It is also fast and low-cost per image. OpenAI GPT Image is built in as a backup (`AI_PROVIDER=openai`).

Cloudflare Pages → Settings → Variables and secrets:
| Variable | Value |
|---|---|
| `GEMINI_API_KEY` (secret) | Key from aistudio.google.com |
| `GEMINI_IMAGE_MODEL` | The newest Gemini image model ID (default `gemini-2.5-flash-image`; check Google's model list) |
| `AI_PROVIDER` | `gemini` (default) or `openai` |
| `OPENAI_API_KEY` / `OPENAI_IMAGE_MODEL` | Only if you use OpenAI |
| `TURNSTILE_SECRET` | Optional bot protection (also set `turnstile_site_key` in build.py) |
| `DAILY_LIMIT` | Designs per visitor per day (default 6), set in `wrangler.toml`. Requires a KV namespace bound as `VIZ_KV` (see DEPLOY.md) |

Strongly recommended before launch: Turnstile plus the KV daily limit, so bots can't run up your API bill.

## 5. Deploy
See **[DEPLOY.md](DEPLOY.md)** for the full step-by-step launch checklist (Cloudflare Pages, secrets, custom domain, Google/Facebook hookups).

Local test with the functions: `npx wrangler pages dev .`

## Logos
* `assets/img/logo-horizontal`: header (light background) · `logo-white`: footer (dark background) · `logo-with-phone`: contact page · `logo-stacked` and `logo-gold`: spares for print or social.
* `badge-*.png`, `apple-touch-icon.png`, `favicon.ico`: browser tab and phone home-screen icons. `og-image.jpg`: the preview image shown when the site is shared on Facebook or in a text.

## Media
* `assets/video/broll-*.mp4`: B-roll reels. Your photos were animated with slow zoom/pan moves and crossfaded with your own footage.
* `assets/video/*.mp4`: your phone clips, trimmed and compressed for the web.
* Videos pause off-screen and respect "reduce motion" / data-saver settings.
