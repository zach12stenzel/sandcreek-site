# Launch checklist: sandcreekoutdoorservicesinc.ai

The site is finished and lives in GitHub at `zach12stenzel/sandcreek-site`. These steps put it live on
**Cloudflare Pages** (free) and connect your domain. Every later push to the `main` branch updates the live
site automatically within a minute or two.

---

## Step 1: Create the Cloudflare Pages project (about 5 minutes)
1. Sign up or log in at **dash.cloudflare.com**.
2. Go to **Workers & Pages → Create → Pages → Connect to Git**.
3. Connect your GitHub account and pick the repo **zach12stenzel/sandcreek-site**.
4. Build settings:
   | Setting | Value |
   |---|---|
   | Production branch | `main` |
   | Framework preset | `None` |
   | Build command | *(leave empty)* |
   | Build output directory | `/` |
5. Click **Save and Deploy**. You get a free address like `sandcreek-site.pages.dev`. Open it and click around.

> The pages are already generated and committed, so Cloudflare doesn't need to run `build.py`.
> Plain settings (like `DAILY_LIMIT`) live in `wrangler.toml`; only secrets (API keys) are added in the dashboard.
> Cloudflare also serves `/contact` for `contact.html` automatically, and shows `404.html` for missing pages.

---

## Step 2: Turn on the AI Design Studio (about 5 minutes)
1. Get a Gemini API key at **aistudio.google.com → Get API key**. Turn on billing in Google Cloud for
   image generation; each design costs a few cents.
2. In Cloudflare: **your Pages project → Settings → Variables and Secrets → Add**
   * `GEMINI_API_KEY`: type **Secret**, paste the key.
3. **Strongly recommended:** add a daily limit so nobody can run up your bill:
   * **Workers & Pages → KV → Create namespace** named `viz-limits`, and copy its **ID**.
   * Because this repo has a `wrangler.toml`, Cloudflare reads bindings from that file, not the dashboard. Open
     `wrangler.toml`, uncomment the `[[kv_namespaces]]` block at the bottom, paste the ID, then commit and push
     (or give Claude the ID and ask it to do this).
   * Each visitor then gets 6 designs per day. Change it with `DAILY_LIMIT` in `wrangler.toml`.
4. Optional bot protection: create a **Turnstile** widget in Cloudflare. Put the *site key* in `build.py` →
   `turnstile_site_key`, and add the *secret key* as a Pages secret named `TURNSTILE_SECRET`.
5. **Deployments → Retry deployment** (secrets apply to new deployments). Then try the Design Studio with a yard photo.

---

## Step 3: Get quote requests by email (about 10 minutes)
Until this is done, the quote form opens a **text message to (316) 416-5496** with the request filled in,
so leads still reach you.
1. Sign up at **resend.com** (free: 3,000 emails/month) and create an API key.
2. In the Pages project → **Settings → Variables and Secrets**, add:
   * `RESEND_API_KEY`: Secret, the key from Resend.
   * `QUOTE_TO_EMAIL`: Secret, the inbox that should get quote requests.
3. Retry the deployment and send yourself a test request from the Contact page.
4. Later, once your domain is on Cloudflare (Step 4): in Resend → **Domains**, add `sandcreekoutdoorservicesinc.ai`
   and copy the DNS records it shows into Cloudflare DNS. Then add one more **Secret**:
   `QUOTE_FROM` = `Sand Creek Website <quotes@sandcreekoutdoorservicesinc.ai>`.
   Until then, Resend can only deliver to the email address on your Resend account, so sign up with the inbox you want quotes sent to.

---

## Step 4: Connect sandcreekoutdoorservicesinc.ai (10 minutes + DNS wait)
1. In the Pages project → **Custom domains → Set up a custom domain** → enter `sandcreekoutdoorservicesinc.ai`.
2. Cloudflare will ask you to **add the domain to Cloudflare**. Follow it: it gives you **two nameservers**.
3. Log in where you bought the domain, find **Nameservers**, and replace them with Cloudflare's two.
   `.ai` domains can take a few hours, occasionally up to 24, to switch.
4. Back in Pages → Custom domains, also add `www.sandcreekoutdoorservicesinc.ai` so both addresses work.
5. HTTPS is automatic. When the domain shows **Active**, the site is live at https://sandcreekoutdoorservicesinc.ai

---

## Step 5: Connect Google and Facebook (15 minutes)
* **Google Business Profile** (business.google.com) → Edit profile → **Website**: `https://sandcreekoutdoorservicesinc.ai`
  Also set the "Book"/"Quote" link to `https://sandcreekoutdoorservicesinc.ai/contact#quote`.
* **Google Search Console** (search.google.com/search-console) → add the domain → verify through Cloudflare (one click)
  → **Sitemaps** → submit `sitemap.xml`. This gets your pages into Google search faster.
* **Facebook:** the home page's Facebook feed needs your page's full address (like `facebook.com/SandCreekOutdoorServices`),
  not a share link. Open your page in a browser, copy the address bar, then ask Claude to put it in
  `build.py` → `facebook_url`, rebuild and push. Also add the website link to your Facebook and Instagram bios.
* **Review cards:** `assets/qr/review-card-4x6.pdf` is print-ready for leaving with customers after a job.

---

## Step 6: Final check after launch
- [ ] Every menu tab opens, and videos play on phone and computer
- [ ] "Call now" on a phone dials (316) 416-5496
- [ ] AI Design Studio makes a design from a yard photo
- [ ] A test quote request arrives (by email after Step 3, otherwise as a text)
- [ ] https://sandcreekoutdoorservicesinc.ai/anything-wrong shows the friendly 404 page
- [ ] Sharing the link in a text shows the Sand Creek preview image

## Making changes later
Edit `build.py` (services, photos, wording), run `python3 build.py`, then commit and push to `main`.
Cloudflare redeploys automatically.
