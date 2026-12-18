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
4. Until you verify a domain in Resend, it can only deliver to the email address on your Resend account, so sign up
   with the inbox you want quotes sent to. Step 4b shows how to send from your own `scosinc.com` address instead.

---

## Step 4: Connect sandcreekoutdoorservicesinc.ai from Squarespace Domains (15 minutes + DNS wait)
The domain stays **registered and paid for at Squarespace**. Only its DNS (where it points) moves to Cloudflare,
which is free and is the only way the bare address (without `www`) can reach a Cloudflare Pages site.

> **Why not host the site itself on Squarespace?** Squarespace can't import a hand-built site like this one, and it
> can't run the AI Design Studio or the quote emailer. You'd have to rebuild every page in its editor and lose those
> features. Squarespace stays your domain registrar; Cloudflare hosts the site.

1. **Cloudflare:** dash.cloudflare.com → **Add a domain** → `sandcreekoutdoorservicesinc.ai` → **Free** plan.
   Cloudflare imports any existing records and shows you **two nameservers** (like `ada.ns.cloudflare.com`).
2. **Squarespace:** account.squarespace.com → **Domains** → `sandcreekoutdoorservicesinc.ai` → **DNS**:
   * If **DNSSEC** is on, turn it **off** first (otherwise the switch breaks the domain for a day or two).
   * **Domain Nameservers → Use custom nameservers** → enter Cloudflare's two nameservers → Save.
   * Squarespace's own DNS records stop being used after this, so anything you need, add it in Cloudflare instead.
3. Wait for Cloudflare to email you that the domain is **Active**. `.ai` domains usually take a few hours, up to 24.
4. **Cloudflare → your Pages project → Custom domains → Set up a custom domain** → add `sandcreekoutdoorservicesinc.ai`,
   then add `www.sandcreekoutdoorservicesinc.ai` too. Cloudflare creates the DNS records itself.
5. HTTPS is automatic. The site is live at https://sandcreekoutdoorservicesinc.ai
6. Optional, later: once DNSSEC is off and the domain is on Cloudflare, you can re-enable DNSSEC from Cloudflare
   (DNS → Settings) and paste the DS record it gives you back into Squarespace.

---

## Step 4b: Buy scosinc.com and set up zach@scosinc.com (20 minutes)
1. **Buy the domain:** account.squarespace.com → **Domains → Get a domain** → search `scosinc.com`. If it's taken,
   try `scos-inc.com` or `sandcreekos.com`. Keeping it at Squarespace puts both domains in one account.
2. **Add Google Workspace at checkout, or right after** (Domains → `scosinc.com` → **Email → Google Workspace**).
   It's the same Gmail you use now, on your own address. Choose the Business Starter plan and create the user
   **zach@scosinc.com**. Squarespace adds the mail (MX) records for you because this domain keeps Squarespace DNS.
3. In Google Workspace (admin.google.com), finish the sign-in, then turn on **Gmail → Authenticate email (DKIM)**
   so your emails don't land in spam. Squarespace may add this record automatically; if not, copy the record into
   Squarespace → `scosinc.com` → DNS → Custom records.
4. **Put the new email to work on the website:**
   * Cloudflare Pages secret `QUOTE_TO_EMAIL` = `zach@scosinc.com` (quote requests go there).
   * To show the email on the site, rebuild with `SITE_EMAIL=zach@scosinc.com python3 build.py` and push
     (or ask Claude to do it).
   * Optional: make the quote emails come from your own domain. In Resend → **Domains**, add `scosinc.com` and copy
     its records into Squarespace DNS. Then set the secret `QUOTE_FROM` = `Sand Creek Website <quotes@scosinc.com>`.
5. Update your Google Business Profile, Facebook and Instagram with the new email.

Cheaper option: Squarespace and Cloudflare both offer **free email forwarding** (for example zach@scosinc.com to your
Gmail). It only receives, though; replying from the business address still needs Google Workspace or a similar service.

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
