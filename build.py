#!/usr/bin/env python3
"""Static site generator for Sand Creek Outdoor Services.

Edit CONFIG below (phone, email, social links, etc.), then run:
    python3 build.py
Every .html page in this folder is regenerated from this file.
"""
import html, json, os, pathlib, urllib.parse

SLOGAN = "If It’s Outside, Make One Call, We’ll Take Care of It All"

ROOT = pathlib.Path(__file__).parent

# ---------------------------------------------------------------------------
# CONFIG — fill in the TODO values before going live
# ---------------------------------------------------------------------------
CONFIG = {
    "name": "Sand Creek Outdoor Services",
    "legal_name": "Sand Creek Outdoor Services, Inc.",
    "domain": "sandcreekoutdoorservicesinc.ai",
    "phone": "(316) 416-5496",
    "email": os.environ.get("SITE_EMAIL", ""),  # optional: set SITE_EMAIL when building to show an email address
    "city": "Newton",
    "region": "KS",
    "postal_code": "67114",
    "geo": (38.0467, -97.3450),          # Newton, KS (center of the service radius)
    "service_area": "Newton, KS and surrounding towns",
    "hours": "Mon–Sat 7am–7pm · 24/7 emergency tree & snow response",
    # Service radius by type (miles from Newton) + example towns (approximate, straight-line)
    "radius_mowing": 20,
    "radius_extended": 45,   # tree work, land clearing, landscaping
    "towns_20": ["Newton", "North Newton", "Hesston", "Halstead", "Walton", "Sedgwick", "Burrton", "Whitewater",
                 "Goessel", "Moundridge", "Peabody", "Valley Center", "Park City"],
    "towns_45": ["Wichita", "Bel Aire", "Maize", "Andover", "Derby", "Haysville", "McPherson", "Hutchinson", "Buhler",
                 "Inman", "Hillsboro", "Marion", "El Dorado", "Augusta", "Cheney", "Lindsborg"],
    # Social / Google Business Profile ------------------------------------
    "facebook_url": "https://www.facebook.com/share/1E8VKgZz9T/",   # TIP: replace with the full page URL (facebook.com/yourpage) so the feed plugin loads
    "instagram_url": "https://www.instagram.com/sand_creek_outdoor_services/",
    "google_business_url": "https://maps.app.goo.gl/gZrrSvVkxMMavcS38",
    "google_review_url": "https://g.page/r/CSd5OOOBCFT2EBE/review",
    "google_maps_query": "Sand Creek Outdoor Services, Newton, KS",             # used for the Maps embed
    # Paste individual Instagram post URLs to show official embeds (optional)
    "instagram_posts": [],  # e.g. ["https://www.instagram.com/p/XXXXXXXX/"]
    # Optional live IG feed widget (Behold.so, free tier): paste your feed id
    "behold_feed_id": "",
    # Quote form backend. "/api/quote" is the built-in Cloudflare function (functions/api/quote.js), which
    # emails requests once RESEND_API_KEY and QUOTE_TO_EMAIL are set. Until then the form falls back to a text message.
    "form_endpoint": "/api/quote",
    # Cloudflare Turnstile site key for the AI Design Studio (optional)
    "turnstile_site_key": "",
    # Google Analytics 4 measurement id (optional)
    "ga4_id": "",
}

# ---------------------------------------------------------------------------
# SERVICE GROUPS — one page tab per group
# ---------------------------------------------------------------------------
IMG = "assets/img/"
VID = "assets/video/"

GROUPS = [
  {
    "slug": "lawn-care", "radius": "radius_mowing", "nav": "Lawn Care", "title": "Lawn Care",
    "tagline": "Thick, green, striped turf — from weekly mowing to complete renovations.",
    "broll": "broll-lawn", "icon": "lawn", "card_img": "lawn-stripes-back.jpg",
    "services": [
      ("Lawn Mowing", "lawn-mowing", "lawn-stripes-brick-front.jpg", None,
       "Weekly or bi-weekly mowing with sharp blades, crisp edging, string trimming and blow-off of every hard surface. Signature striping included.",
       ["Residential & commercial routes", "Edging along walks, drives & beds", "Clippings blown off all hard surfaces", "Consistent crew & schedule"]),
      ("Fertilizing", "fertilizing", "lawn-diamond-stripes.jpg", None,
       "Seasonal fertilization and weed-control programs timed for Kansas cool-season turf so your lawn greens up early and stays thick through summer stress.",
       ["Pre-emergent crabgrass control", "Broadleaf weed control", "Slow-release seasonal feedings", "Soil-friendly product choices"]),
      ("Aeration", "aeration", None, "stripes-commercial",
       "Core aeration relieves compaction so water, air and nutrients reach the roots. Best paired with overseeding every fall.",
       ["Core (plug) aeration", "Ideal for clay soils", "Fall & spring scheduling", "Bundle with seeding & discount"]),
      ("Seeding", "seeding", "topsoil-seed-path.jpg", None,
       "Overseeding and slit-seeding with premium tall fescue blends to fill thin areas and thicken your turf.",
       ["Overseeding & slit seeding", "Premium turf-type tall fescue", "Starter fertilizer", "Watering plan provided"]),
      ("Sod Installation", "sod-install", "lawn-stripes-front.jpg", None,
       "Instant lawn. We grade, prep and lay fresh-cut sod with tight seams for a finished look the same day.",
       ["Old turf removal", "Soil prep & fine grading", "Fresh-cut local sod", "Rolling & first watering"]),
      ("Lawn Renovations", "lawn-renovations", "topsoil-seed-porch.jpg", None,
       "Complete turnarounds for tired, weedy or bare lawns: kill-off, grading, soil amendment, and new seed or sod.",
       ["Full kill-off & removal", "Topsoil & grading", "Seed or sod finish", "Follow-up care program"]),
    ],
  },
  {
    "slug": "landscaping", "radius": "radius_extended", "nav": "Landscaping", "title": "Landscaping & Irrigation",
    "tagline": "Rock beds, plantings, mulch and the sprinkler systems that keep them alive.",
    "broll": "broll-landscape", "icon": "leaf", "card_img": "side-yard-river-rock.jpg",
    "services": [
      ("Landscaping Installation", "landscape-installation", "xeriscape-boulder-bed.jpg", None,
       "Design-and-build landscape beds: river rock, mulch, natural stone borders, edging and plants chosen to thrive in Kansas heat and wind.",
       ["River rock & mulch beds", "Natural stone walls & borders", "Steel, paver & brick edging", "Shrubs, perennials & ornamental grasses"]),
      ("Landscape Maintenance", "landscape-maintenance", "mulch-bed-arborvitae.jpg", None,
       "Keep beds looking like day one: weeding, mulch refresh, perennial cut-backs, rock cleanup and seasonal flower color.",
       ["Weeding & bed clean-ups", "Mulch & rock refresh", "Spring & fall clean-ups", "Seasonal annual color"]),
      ("Shrub Trimming & Removal", "shrub-trimming", "boxwood-globes-trimmed.jpg", None,
       "Shaping, hedge trimming and full removal of overgrown or dead shrubs — roots included — with haul-off.",
       ["Hedge & shrub shaping", "Rejuvenation pruning", "Removal with root extraction", "Debris haul-off"]),
      ("Irrigation Repair & Controls", "irrigation", "stepping-stone-utility.jpg", None,
       "Sprinkler repair, head and valve replacement, zone adjustments, smart Wi-Fi controllers, spring start-up and fall winterization.",
       ["Broken heads, lines & valves", "Smart Wi-Fi controller installs", "Spring start-up & blowouts", "Coverage & water-use tune-ups"]),
    ],
  },
  {
    "slug": "tree-services", "radius": "radius_extended", "nav": "Tree Services", "title": "Tree Services & Land Clearing",
    "tagline": "24/7 emergency tree service, safe trimming, clean removals, stump grinding and overgrown lot clearing.",
    "broll": "broll-trees", "icon": "tree", "card_img": "birch-trim-front.jpg",
    "services": [
      ("24/7 Emergency Tree Service", "emergency-tree-service", "street-tree-prune.jpg", None,
       "Storm knocked a tree onto your house, car, fence or driveway? Call (316) 416-5496 any time, day or night, 7 days a week. We respond fast to make it safe, remove the hazard and clean up the mess.",
       ["Answered 24 hours a day, 7 days a week", "Fallen & split trees on homes, cars and fences", "Blocked driveways, roads & lots cleared", "Storm cleanup & haul-off"]),
      ("Tree Trimming", "tree-trimming", "birch-trim-street.jpg", None,
       "Structural pruning, crown raising over roofs, drives and sidewalks, deadwood removal and storm-damage cleanup for residential and commercial properties.",
       ["Crown raising & clearance", "Deadwood & storm damage", "Ornamental & fruit tree pruning", "Commercial lot & street trees"]),
      ("Tree Removal", "tree-removal", "weeping-tree-trim.jpg", None,
       "Controlled removal of dead, hazardous or unwanted trees with complete cleanup and haul-off.",
       ["Hazard & dead tree removal", "Sectional takedowns", "Full debris cleanup", "Firewood available on request"]),
      ("Stump Grinding", "stump-grinding", "stump-grinding-track-loader.jpg", None,
       "Grind stumps below grade so you can reseed, sod or plant again. Chips removed or left as mulch — your call.",
       ["Below-grade grinding", "Surface root chasing", "Chip removal or mulch", "Topsoil & seed backfill"]),
      ("Land Clearing", "land-clearing", "brush-cutter-track-loader.jpg", None,
       "Clearing brush, volunteer trees, overgrown fence lines and lots so you can build, fence or finally use that space.",
       ["Brush & volunteer tree removal", "Fence-line clearing", "Lot & acreage clean-up", "Mulching or haul-off"]),
    ],
  },
  {
    "slug": "construction", "nav": "Construction", "title": "Hardscape, Excavation & Construction",
    "tagline": "Decks, fences, driveways, drainage, grading and the dirt work behind every great yard.",
    "broll": "broll-build", "icon": "build", "card_img": "new-deck-railing.jpg",
    "services": [
      ("Deck & Fence Construction and Repair", "decks-fences", "deck-lights-night.jpg", None,
       "New wood and composite decks, privacy and ornamental fences, pergolas and screens — plus board, post and gate repairs.",
       ["Wood & composite decks", "Privacy, picket & ornamental fence", "Pergolas & privacy screens", "Post, board & gate repair"]),
      ("Excavation, Drainage & Grading", "excavation-drainage-grading", None, "skid-steer-grading",
       "Compact equipment work for tight yards: grading for positive drainage, French drains, downspout extensions, dry creek beds and pad prep.",
       ["Grading & positive slope", "French drains & dry creek beds", "Downspout & sump extensions", "Pad & footing excavation"]),
      ("Driveways", "driveways", "gravel-driveway-track-loader.jpg", None,
       "Gravel and rock driveways, driveway extensions and parking pads, base prep and re-grading of washed-out drives.",
       ["Gravel & rock driveways", "Parking pads & extensions", "Base prep & compaction", "Re-grading & culverts"]),
      ("Minor Demolition", "minor-demolition", "mini-loader-grapple-dig.jpg", None,
       "Removal of old decks, sheds, fences, small concrete pads and retaining walls — demo and haul-off in one visit.",
       ["Old decks & sheds", "Fence & wall removal", "Small concrete slabs", "Complete haul-off"]),
    ],
  },
  {
    "slug": "seasonal", "nav": "Seasonal", "title": "Fall Cleanup, Snow & Christmas Lights",
    "tagline": "Leaves hauled in the fall, snow cleared in the winter, and stress-free holiday lighting.",
    "broll": "broll-snow", "icon": "snow", "card_img": "snow-plow-truck-night.jpg",
    "services": [
      ("Leaf Removal & Fall Cleanup", "leaf-removal", "leaf-removal-trailer.jpg", None,
       "Leaves blown, mulched and vacuumed from lawns, beds and gutters, loaded into our dump trailer and hauled away. One-time cleanups or scheduled visits through the fall.",
       ["Leaf blowing & vacuuming", "Bed & gutter clean-outs", "Haul-away in our dump trailer", "One-time or recurring fall visits"]),
      ("Snow Removal", "snow-removal", "snow-plow-truck-night.jpg", None,
       "Residential and commercial snow plowing, shoveling and ice melt with monitored storm response. Seasonal contracts and per-push pricing.",
       ["Driveways, walks & lots", "Ice melt application", "Storm monitoring & 24/7 dispatch", "Seasonal or per-push plans"]),
      ("Christmas Light Installation", "christmas-lights", None, "broll-christmas",
       "Professional holiday lighting on rooflines, trees, shrubs and walkways — installed, maintained all season and taken down in January.",
       ["Commercial-grade LED lights", "Roofline, trees & shrubs", "Mid-season service calls", "Takedown & storage"]),
    ],
  },
  {
    "slug": "property-services", "nav": "Property Services", "title": "Junk Removal & Handyman",
    "tagline": "The odd jobs and clean-outs that keep a property in shape.",
    "broll": "broll-property", "icon": "tools", "card_img": "dump-trailer-truck.jpg",
    "services": [
      ("Junk Removal", "junk-removal", None, "broll-junk",
       "Yard waste, brush piles, old furniture, appliances, construction debris and garage or shed clean-outs — loaded and hauled away.",
       ["Yard waste & brush piles", "Garage, shed & basement clean-outs", "Construction debris", "Recycle & donate when possible"]),
      ("Handyman Repairs", "handyman", None, "broll-handyman",
       "Handyman work inside and out: kitchen sink and faucet swaps, bathroom vanity installs, custom cabinets and built-ins, gutter and downspout fixes, gate adjustments, caulking, pressure washing and more.",
       ["Sink, faucet & vanity installs", "Cabinets, built-ins & carpentry", "Gutter, gate & door fixes", "Caulking & pressure washing"]),
    ],
  },
]

GALLERY = [
  ("lawn-stripes-back.jpg", "lawn", "Striped tall fescue, backyard"),
  ("lawn-stripes-front.jpg", "lawn", "Front-yard mowing & edging"),
  ("rock-bed-side.jpg", "landscape", "River-rock side bed with perennials"),
  ("mulch-bed-roses.jpg", "landscape", "Mulch bed with roses & dianthus"),
  ("front-entry-rock-bed.jpg", "landscape", "Front entry rock bed & stone wall"),
  ("stepping-stone-utility.jpg", "landscape", "Flagstone access paths at utilities"),
  ("rock-bed-fence-1.jpg", "construction", "Privacy screen, rock beds & edging"),
  ("rock-bed-fence-2.jpg", "construction", "Privacy fence & river-rock install"),
  ("rock-bed-patio.jpg", "construction", "Patio border & curved edging"),
  ("birch-trim-front.jpg", "trees", "River birch crown thinning"),
  ("birch-trim-street.jpg", "trees", "Clearance pruning over the street"),
  ("weeping-tree-trim.jpg", "trees", "Weeping tree shaping"),
  ("redbud-trim-back.jpg", "trees", "Ornamental tree pruning"),
  ("crabapple-prune.jpg", "trees", "Commercial crabapple pruning"),
  ("commercial-tree-prune.jpg", "trees", "Commercial lot tree work"),
  ("parking-lot-tree.jpg", "trees", "Parking-lot tree structural pruning"),
  ("street-tree-prune.jpg", "trees", "Street tree clearance"),
  ("backyard-trees.jpg", "trees", "Backyard tree & bed clean-up"),
  ("front-entry-river-rock.jpg", "landscape", "Front entry river rock & black slate design"),
  ("tree-ring-stone-border.jpg", "landscape", "Tree ring with natural stone border"),
  ("side-yard-river-rock.jpg", "landscape", "Side-yard river rock with steel edging"),
  ("mailbox-bed-stone-edge.jpg", "landscape", "Curbside bed with stone edging & grasses"),
  ("iris-boxwood-bed-2.jpg", "landscape", "Boxwood & iris bed with stone border"),
  ("iris-boxwood-bed.jpg", "landscape", "Boxwood, iris & accent boulder bed"),
  ("porch-rock-bed-tree.jpg", "landscape", "Porch rock bed with block edging"),
  ("fence-line-rock-bed.jpg", "landscape", "Fence-line rock bed with paver edging"),
  ("mailbox-white-rock.jpg", "landscape", "White rock mailbox bed"),
  ("flagstone-path-gravel.jpg", "construction", "Flagstone path with brick edging"),
  ("walkway-paver-rock-beds.jpg", "construction", "Walkway rock beds with paver borders"),
  ("gazebo-gravel-pad.jpg", "construction", "Gravel pad for backyard gazebo"),
  ("retaining-wall-rock-bed.jpg", "construction", "Block retaining wall & rock bed"),
  ("lakeside-lawn-fence.jpg", "lawn", "Lakeside lawn & ornamental fence"),
  ("lawn-curved-stripes.jpg", "lawn", "Curved mowing stripes"),
  ("lawn-diamond-stripes.jpg", "lawn", "Diamond-pattern mowing"),
  ("lawn-shade-stripes.jpg", "lawn", "Shaded backyard mowing"),
  ("lawn-stripes-brick-front.jpg", "lawn", "Front-yard striping & curb edging"),
  ("lawn-stripes-hillside.jpg", "lawn", "Hillside commercial striping"),
  ("lawn-stripes-patio-sunburst.jpg", "lawn", "Sunburst stripe pattern"),
  ("lawn-stripes-street.jpg", "lawn", "Spring striping along the street"),
  ("lawn-stripes-backyard-court.jpg", "lawn", "Large backyard mowing"),
  ("ztr-mower-backyard.jpg", "lawn", "Zero-turn on a weekly route"),
  ("topsoil-seed-path.jpg", "lawn", "Topsoil & seed repair"),
  ("topsoil-seed-porch.jpg", "lawn", "Bare-path renovation with fresh seed"),
  ("before-weedy-patio-edge.jpg", "landscape", "Before: weedy patio edge"),
  ("before-fabric-bricks.jpg", "landscape", "Before: fabric & bricks along the porch"),
  ("patio-river-rock-steel-edge.jpg", "landscape", "After: river rock & steel edging around the patio"),
  ("patio-river-rock-porch.jpg", "landscape", "After: screened-porch river rock border"),
  ("xeriscape-boulder-bed.jpg", "landscape", "Xeriscape bed with boulders, junipers & lighting"),
  ("mulch-bed-arborvitae.jpg", "landscape", "Fresh mulch with evergreen row"),
  ("boxwood-globes-trimmed.jpg", "landscape", "Boxwood globe shaping"),
  ("boxwood-pair-fence.jpg", "landscape", "Boxwood shaping along the fence"),
  ("mini-loader-grapple-dig.jpg", "construction", "Mini track loader dig-out & demo"),
  ("mini-loader-grading-yard.jpg", "construction", "Backyard grading & clearing"),
  ("snow-plow-truck-night.jpg", "snow", "Overnight plowing in downtown Wichita"),
  ("snow-commercial-lot.jpg", "snow", "Commercial lot snow clearing"),
  ("dump-trailer-truck.jpg", "property", "Our truck and dump trailer, ready to haul"),
  ("dump-trailer-jobsite.jpg", "property", "Dump trailer on site during a yard job"),
  ("leaf-removal-trailer.jpg", "lawn", "Fall cleanup — a full trailer of leaves"),
  ("kitchen-sink-faucet-install.jpg", "property", "Kitchen sink & pull-down faucet install"),
  ("bathroom-vanity-install.jpg", "property", "Bathroom vanity & faucet install"),
  ("basement-bar-cabinet-build.jpg", "property", "Custom basement bar cabinet build"),
  ("commercial-lawn-striping.jpg", "lawn", "Commercial property striping"),
  ("bagger-mowing-gazebo.jpg", "lawn", "Fall mowing with leaf bagger"),
  ("fall-lawn-stripes.jpg", "lawn", "Fall stripes & leaf cleanup"),
  ("backyard-mowing-pov.jpg", "lawn", "From the mower seat"),
  ("xeriscape-juniper-dry-creek.jpg", "landscape", "Dry creek bed with junipers & sandstone border"),
  ("ac-rock-bed-paver-edge.jpg", "landscape", "AC-side rock bed with paver edging"),
  ("new-deck-railing.jpg", "construction", "New treated deck with railing"),
  ("deck-lights-night.jpg", "construction", "Deck & fence post lighting at night"),
  ("deck-post-lights-night.jpg", "construction", "Lit deck railing at dusk"),
  ("gravel-driveway-track-loader.jpg", "construction", "New gravel driveway"),
  ("gravel-driveway-install.jpg", "construction", "Gravel driveway spread & graded"),
  ("gravel-pad-spread.jpg", "construction", "Gravel parking pad extension"),
  ("rv-gravel-pad.jpg", "construction", "RV gravel pad"),
  ("stump-grinding-track-loader.jpg", "trees", "Stump grinding & lawn repair"),
  ("stump-ground-yard.jpg", "trees", "Stump ground below grade"),
  ("shrub-removal-track-loader.jpg", "trees", "Overgrown shrub removal"),
  ("brush-cutter-track-loader.jpg", "trees", "Brush cutter for land clearing"),
]

# ---------------------------------------------------------------------------
# Icons (inline SVG)
# ---------------------------------------------------------------------------
ICONS = {
  "lawn": '<svg viewBox="0 0 24 24"><path d="M3 20h18M5 20c0-4 1-7 2-9M9 20c0-5 1-9 3-12M14 20c0-4 1-8 3-10M19 20c0-3-.5-5-1.5-7"/></svg>',
  "leaf": '<svg viewBox="0 0 24 24"><path d="M5 19c8 0 14-6 14-14-8 0-14 6-14 14zM5 19l7-7"/></svg>',
  "tree": '<svg viewBox="0 0 24 24"><path d="M12 22v-7M12 15l-3-3M12 13l3-3"/><path d="M12 2a6 6 0 0 0-5.6 8.2A4.5 4.5 0 0 0 8 19h8a4.5 4.5 0 0 0 1.6-8.8A6 6 0 0 0 12 2z"/></svg>',
  "build": '<svg viewBox="0 0 24 24"><path d="M3 21h18M5 21V10l7-5 7 5v11M9 21v-6h6v6"/></svg>',
  "snow": '<svg viewBox="0 0 24 24"><path d="M12 2v20M4.9 6.5l14.2 11M19.1 6.5L4.9 17.5M9 4l3 2 3-2M9 20l3-2 3 2"/></svg>',
  "tools": '<svg viewBox="0 0 24 24"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/></svg>',
  "spark": '<svg viewBox="0 0 24 24"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/></svg>',
}
FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.3v7A10 10 0 0 0 22 12z"/></svg>'
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM21.9 7.9c-.1-1.6-.4-3-1.6-4.2S17.7 2.2 16.1 2.1C14.5 2 9.5 2 7.9 2.1 6.3 2.2 4.9 2.5 3.7 3.7S2.2 6.3 2.1 7.9C2 9.5 2 14.5 2.1 16.1c.1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.6.1 8.2 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.6 0-8.2zM19.8 18a3.3 3.3 0 0 1-1.9 1.9c-1.3.5-4.4.4-5.9.4s-4.6.1-5.9-.4A3.3 3.3 0 0 1 4.2 18c-.5-1.3-.4-4.4-.4-5.9s-.1-4.6.4-5.9A3.3 3.3 0 0 1 6.1 4.3c1.3-.5 4.4-.4 5.9-.4s4.6-.1 5.9.4a3.3 3.3 0 0 1 1.9 1.9c.5 1.3.4 4.4.4 5.9s.1 4.6-.4 5.9z"/></svg>'
GOOGLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 12.2c0-.7-.1-1.4-.2-2H12v3.8h5.4a4.6 4.6 0 0 1-2 3v2.5h3.2c1.9-1.7 3-4.3 3-7.3z" fill="#4285F4"/><path d="M12 22c2.7 0 5-.9 6.6-2.4l-3.2-2.5c-.9.6-2 1-3.4 1-2.6 0-4.8-1.8-5.6-4.1H3.1v2.6A10 10 0 0 0 12 22z" fill="#34A853"/><path d="M6.4 14c-.2-.6-.3-1.3-.3-2s.1-1.4.3-2V7.4H3.1a10 10 0 0 0 0 9.2L6.4 14z" fill="#FBBC05"/><path d="M12 5.9c1.5 0 2.8.5 3.8 1.5l2.9-2.9A10 10 0 0 0 3.1 7.4L6.4 10C7.2 7.7 9.4 5.9 12 5.9z" fill="#EA4335"/></svg>'

e = html.escape
C = CONFIG
TEL = "tel:" + "".join(ch for ch in C["phone"] if ch.isdigit() or ch == "+")
SMS = "sms:" + TEL[4:]


def link_phone(text):
    """Turn the business phone number in already-escaped text into a tap-to-call link."""
    return text.replace(e(C["phone"]), f'<a class="tel" href="{TEL}">{e(C["phone"])}</a>')
# Email is optional: with none set, email links are left out and the quote form falls back to a text message.
EMAIL_LI = f'<li><a href="mailto:{e(C["email"])}">{e(C["email"])}</a></li>' if C["email"] else ""
EMAIL_BTN = f'<a class="btn btn-ghost" href="mailto:{e(C["email"])}">Email us</a>' if C["email"] else f'<a class="btn btn-ghost" href="{SMS}">Text us</a>'
EMAIL_P = f'✉️ <a href="mailto:{e(C["email"])}">{e(C["email"])}</a><br>' if C["email"] else f'💬 <a href="{SMS}">Text us</a><br>'

NAV = [("index.html", "Home")] + [(g["slug"] + ".html", g["nav"]) for g in GROUPS] + [("gallery.html", "Gallery")]


def social_links():
    return (f'<a href="{e(C["facebook_url"])}" target="_blank" rel="noopener" aria-label="Facebook">{FB}</a>'
            f'<a href="{e(C["instagram_url"])}" target="_blank" rel="noopener" aria-label="Instagram">{IG}</a>'
            f'<a href="{e(C["google_business_url"])}" target="_blank" rel="noopener" aria-label="Google Business Profile">{GOOGLE}</a>')


def json_ld():
    data = {
        "@context": "https://schema.org", "@type": "LandscapingBusiness",
        "name": C["legal_name"], "url": f"https://{C['domain']}/", "telephone": C["phone"], **({"email": C["email"]} if C["email"] else {}),
        "image": f"https://{C['domain']}/assets/img/lawn-stripes-back.jpg",
        "logo": f"https://{C['domain']}/assets/img/logo-stacked.png",
        "address": {"@type": "PostalAddress", "addressLocality": C["city"], "addressRegion": C["region"], "postalCode": C["postal_code"], "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": C["geo"][0], "longitude": C["geo"][1]},
        "areaServed": [{"@type": "GeoCircle", "geoMidpoint": {"@type": "GeoCoordinates", "latitude": C["geo"][0], "longitude": C["geo"][1]},
                        "geoRadius": round(C["radius_extended"] * 1609.34)}] + [{"@type": "City", "name": f"{x}, KS"} for x in C["towns_20"] + C["towns_45"]],
        "sameAs": [C["facebook_url"], C["instagram_url"], C["google_business_url"]],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Outdoor services", "itemListElement": [
            {"@type": "OfferCatalog", "name": g["title"], "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s[0]}} for s in g["services"]]}
            for g in GROUPS]},
    }
    return '<script type="application/ld+json">' + json.dumps(data) + "</script>"


def head(title, desc, page, image="assets/img/og-image.jpg", extra="", base=""):
    ga = ""
    if C["ga4_id"]:
        ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={C["ga4_id"]}"></script>'
              f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{C['ga4_id']}');</script>")
    url = f"https://{C['domain']}/{'' if page == 'index.html' else page}"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">{base}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(C['name'])}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://{C['domain']}/{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#222222">
<link rel="icon" href="assets/img/badge-32.png" sizes="32x32"><link rel="icon" href="assets/img/badge-192.png" sizes="192x192"><link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png"><link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Outfit:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
{json_ld()}
{ga}{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">
  <span>Based in {e(C['city'])}, {e(C['region'])} · Serving up to {C['radius_extended']} miles · {e(C['hours'])}</span>
  <span class="social"><a href="{TEL}">📞 {e(C['phone'])}</a>{social_links()}</span>
</div></div>
<header class="site"><div class="wrap">
  <a class="brand" href="index.html"><img src="assets/img/logo-horizontal.webp" width="900" height="216" alt="Sand Creek Outdoor Services"></a>
  <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
  <nav class="main" id="nav" aria-label="Main"><ul>
    {''.join(f'<li><a href="{h}"{" aria-current=page" if h == page else ""}>{t}</a></li>' for h, t in NAV)}
    <li><a class="ai" href="design-studio.html"{" aria-current=page" if page == "design-studio.html" else ""}>✨ AI Design Studio</a></li>
    <li><a class="cta" href="contact.html#quote">Free Quote</a></li>
  </ul></nav>
</div></header>
<main id="main">
'''


def footer():
    groups = "".join(f'<li><a href="{g["slug"]}.html">{e(g["title"])}</a></li>' for g in GROUPS)
    groups += f'<li><a href="{SNOW_PAGE}">Snow Removal in Newton</a></li>'
    return f'''</main>
<footer class="site"><div class="wrap">
  <div class="cols">
    <div>
      <a class="brand" href="index.html"><img src="assets/img/logo-white.webp" width="900" height="216" alt="Sand Creek Outdoor Services" loading="lazy"></a>
      <p style="margin-top:14px"><strong>{e(SLOGAN)}</strong></p>
      <p>Full-service lawn, landscape, tree, construction and seasonal services for homes and businesses across {e(C['service_area'])}.</p>
      <div class="social">{social_links()}</div>
    </div>
    <div><h4>Services</h4><ul>{groups}</ul></div>
    <div><h4>Explore</h4><ul>
      <li><a href="design-studio.html">AI Design Studio</a></li><li><a href="gallery.html">Project Gallery</a></li>
      <li><a href="contact.html#quote">Request a Quote</a></li><li><a href="{e(C['google_review_url'])}" target="_blank" rel="noopener">Leave a Google Review</a></li>
    </ul></div>
    <div><h4>Contact</h4><ul>
      <li><a href="{TEL}">{e(C['phone'])}</a></li>{EMAIL_LI}
      <li>{e(C['city'])}, {e(C['region'])}</li><li>{e(C['hours'])}</li>
    </ul></div>
  </div>
  <div class="legal"><span>© <span id="year">2026</span> {e(C['legal_name'].rstrip('.'))}. All rights reserved.</span><span><a href="privacy.html">Privacy</a> · Licensed &amp; insured · {e(C['domain'])}</span></div>
</div></footer>
<a class="fab" href="{TEL}">📞 Call now</a>
<script src="assets/js/main.js" defer></script>
</body></html>
'''


def broll_video(name, cls="", autoplay_now=True):
    src_attr = f'src="{VID}{name}.mp4"' if autoplay_now else f'data-src="{VID}{name}.mp4"'
    return (f'<video class="{cls}" data-broll muted loop playsinline preload="metadata" {src_attr} '
            f'poster="{IMG}posters/{name}.jpg" aria-hidden="true"></video>')


def hero(eyebrow, h1, lead, video, actions, short=False, chips=""):
    vid = broll_video(video) + '<button class="video-toggle" type="button">❚❚ Pause</button>' if video else \
        '<div class="poster seasonal-hero" style="background:radial-gradient(circle at 70% 10%,#4b86a3,#1c1c1b 70%)"></div>'
    return f'''<section class="hero{' short' if short else ''}">{vid}
  <div class="wrap"><span class="eyebrow">{eyebrow}</span><h1>{h1}</h1><p class="lead">{lead}</p>
  <div class="hero-actions">{actions}</div>{chips}</div></section>'''


def cta_band():
    return f'''<section><div class="wrap"><div class="cta-band reveal">
  <div><h2>Ready to love your yard again?</h2><p style="margin:.4em 0 0;color:var(--sand-200)">Free, no-pressure estimates. Most quotes within 24 hours.</p></div>
  <div class="hero-actions" style="margin:0"><a class="btn btn-primary" href="contact.html#quote">Get my free quote</a><a class="btn btn-ghost" href="{TEL}">Call {e(C['phone'])}</a></div>
</div></div></section>'''


def social_section():
    fb_src = ("https://www.facebook.com/plugins/page.php?href=" + urllib.parse.quote(C["facebook_url"], safe="")
              + "&tabs=timeline&width=500&height=520&small_header=true&adapt_container_width=true&hide_cover=false&show_facepile=true")
    if C["instagram_posts"]:
        ig_body = "".join(f'<blockquote class="instagram-media" data-instgrm-permalink="{e(u)}" data-instgrm-version="14" style="width:100%;margin:0 0 12px"></blockquote>' for u in C["instagram_posts"])
        ig_body += '<script async src="https://www.instagram.com/embed.js"></script>'
    elif C["behold_feed_id"]:
        ig_body = f'<script type="module" src="https://w.behold.so/widget.js"></script><behold-widget feed-id="{e(C["behold_feed_id"])}"></behold-widget>'
    else:
        tiles = ["front-entry-river-rock.jpg", "lawn-diamond-stripes.jpg", "tree-ring-stone-border.jpg", "iris-boxwood-bed-2.jpg", "birch-trim-front.jpg", "walkway-paver-rock-beds.jpg"]
        ig_body = '<div class="ig-grid">' + "".join(f'<a href="{e(C["instagram_url"])}" target="_blank" rel="noopener"><img loading="lazy" src="{IMG}{t}" alt="Sand Creek project on Instagram"></a>' for t in tiles) + "</div>"
    maps_q = C["google_maps_query"].replace(" ", "+")
    return f'''<section class="alt" id="social"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Follow along</span><h2>See our latest work</h2><p class="lead">Fresh before-and-afters every week on Facebook and Instagram — and real reviews from your neighbors on Google.</p></div></div>
  <div class="social-grid">
    <div class="embed-card reveal"><h3 style="color:#1877f2">{FB} Facebook</h3>
      <iframe title="Sand Creek Outdoor Services on Facebook" src="{fb_src}" height="520" loading="lazy" allow="encrypted-media"></iframe>
      <a class="btn btn-green" style="margin-top:12px" href="{e(C['facebook_url'])}" target="_blank" rel="noopener">Like our page</a></div>
    <div class="embed-card reveal"><h3 style="color:#c13584">{IG} Instagram</h3>{ig_body}
      <a class="btn btn-green" href="{e(C['instagram_url'])}" target="_blank" rel="noopener">Follow on Instagram</a></div>
    <div class="embed-card reveal"><h3>{GOOGLE} Google Reviews</h3>
      <p><span class="stars">★★★★★</span><br>Happy with your yard? A quick Google review helps local families find us.</p>
      <iframe title="Sand Creek Outdoor Services on Google Maps" src="https://www.google.com/maps?q={e(maps_q)}&output=embed" height="280" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
      <div class="hero-actions" style="margin-top:12px"><a class="btn btn-green" href="{e(C['google_review_url'])}" target="_blank" rel="noopener">Write a review</a>
      <a class="btn btn-ghost dark" href="{e(C['google_business_url'])}" target="_blank" rel="noopener">Google profile</a></div></div>
  </div></div></section>'''


def area_note(g):
    r = g.get("radius")
    if r == "radius_mowing":
        towns = C["towns_20"]
        txt = f"Serving within {C['radius_mowing']} miles of Newton"
    elif r == "radius_extended":
        towns = ["Newton", "Hesston", "Halstead", "Wichita", "McPherson", "Hutchinson", "El Dorado", "Hillsboro", "Andover"]
        txt = f"Serving within {C['radius_extended']} miles of Newton"
    else:
        return f'<div class="area-note"><div class="wrap">📍 Based in Newton, KS · serving Newton and surrounding towns. <a href="index.html#service-area">See our service area</a></div></div>'
    return (f'<div class="area-note"><div class="wrap">📍 <b>{txt}</b>, including {", ".join(towns[:9])} and more. '
            f'<a href="index.html#service-area">See full service area</a></div></div>')


def service_area_section():
    t20 = "".join(f"<li>{e(x)}</li>" for x in C["towns_20"])
    t45 = "".join(f"<li>{e(x)}</li>" for x in C["towns_45"])
    q = C["google_maps_query"].replace(" ", "+")
    return f'''<section id="service-area"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Service area</span><h2>Proudly based in Newton, Kansas</h2>
  <p class="lead">We serve Newton and the surrounding towns of Harvey County and south-central Kansas. Not sure if you're in range? <a href="{TEL}">Call</a> or <a href="{SMS}">text</a> <a class="tel" href="{TEL}">{e(C['phone'])}</a>.</p></div></div>
  <div class="area-grid">
    <div class="area-map reveal" aria-hidden="true"><svg viewBox="0 0 300 300">
      <circle cx="150" cy="150" r="140" fill="#f6efd9" stroke="#c4922f" stroke-width="2" stroke-dasharray="6 6"/>
      <circle cx="150" cy="150" r="62" fill="#ebd9a0" stroke="#222" stroke-width="2"/>
      <circle cx="150" cy="150" r="7" fill="#f2b824" stroke="#222" stroke-width="2"/>
      <text x="150" y="176" text-anchor="middle" font-weight="700" font-size="13">Newton</text>
      <text x="150" y="104" text-anchor="middle" font-size="11">{C['radius_mowing']} mi</text>
      <text x="150" y="28" text-anchor="middle" font-size="11">{C['radius_extended']} mi</text></svg></div>
    <div class="area-card reveal"><span class="ring r20"></span><h3>Within {C['radius_mowing']} miles</h3>
      <p><b>Mowing &amp; lawn care</b>, plus everything else we offer.</p><ul class="towns">{t20}</ul></div>
    <div class="area-card reveal"><span class="ring r45"></span><h3>Within {C['radius_extended']} miles</h3>
      <p><b>Tree work, land clearing &amp; landscaping.</b></p><ul class="towns">{t45}</ul>
      <p style="font-size:.85rem;color:var(--muted);margin-top:10px">Distances are approximate. Larger projects outside these areas are considered case by case.</p></div>
  </div></div></section>'''


def group_card(g):
    if g["card_img"]:
        media = f'<img loading="lazy" src="{IMG}{g["card_img"]}" alt="{e(g["title"])} by Sand Creek">'
    else:
        media = f'<div class="seasonal-art">{ICONS["snow"].replace("<svg", "<svg fill=none stroke=white stroke-width=1.5")}</div>'
    lis = "".join(f"<li>{e(s[0])}</li>" for s in g["services"])
    return f'''<article class="card reveal"><div class="media">{media}</div><div class="body">
  <div class="icon">{ICONS[g["icon"]]}</div><h3>{e(g["title"])}</h3><ul>{lis}</ul>
  <a class="more" href="{g["slug"]}.html">Explore {e(g["nav"].lower())}</a></div></article>'''


SLIDESHOWS = [
  ("Landscaping", "landscaping.html", ["xeriscape-boulder-bed.jpg", "xeriscape-juniper-dry-creek.jpg", "patio-river-rock-steel-edge.jpg",
      "front-entry-river-rock.jpg", "side-yard-river-rock.jpg", "tree-ring-stone-border.jpg", "iris-boxwood-bed-2.jpg",
      "walkway-paver-rock-beds.jpg", "mailbox-bed-stone-edge.jpg", "mulch-bed-arborvitae.jpg", "retaining-wall-rock-bed.jpg"]),
  ("Mowing", "lawn-care.html", ["lawn-stripes-brick-front.jpg", "lawn-stripes-hillside.jpg", "lawn-stripes-backyard-court.jpg",
      "commercial-lawn-striping.jpg", "lawn-stripes-patio-sunburst.jpg", "bagger-mowing-gazebo.jpg", "lawn-diamond-stripes.jpg",
      "lawn-stripes-street.jpg", "ztr-mower-backyard.jpg", "lawn-stripes-back.jpg", "fall-lawn-stripes.jpg"]),
]


def slideshow(title, link, files):
    caps = {f: t for f, _, t in GALLERY}
    slides = "".join(
        f'<figure class="slide{" on" if i == 0 else ""}" aria-hidden="{"false" if i == 0 else "true"}">'
        f'<img class="bg" src="{IMG}{f}" alt="" loading="lazy" aria-hidden="true">'
        f'<img class="fg" src="{IMG}{f}" alt="{e(caps.get(f, title))}" loading="lazy">'
        f'<figcaption>{e(caps.get(f, title))}</figcaption></figure>' for i, f in enumerate(files))
    dots = "".join(f'<button type="button" class="{"on" if i == 0 else ""}" aria-label="Show photo {i + 1} of {len(files)}"></button>' for i in range(len(files)))
    return f'''<div class="slideshow reveal" data-slideshow aria-roledescription="carousel" aria-label="{e(title)} photos">
  <div class="ss-head"><h3>{e(title)}</h3><a href="{link}">See {e(title.lower())} services</a></div>
  <div class="ss-stage">{slides}
    <button type="button" class="ss-prev" aria-label="Previous photo">‹</button><button type="button" class="ss-next" aria-label="Next photo">›</button>
    <button type="button" class="ss-pause" aria-label="Pause slideshow">❚❚</button></div>
  <div class="ss-dots">{dots}</div></div>'''


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
def page_index():
    reels = [("stripes-wide", "Commercial mowing & striping"), ("pergola-lawn", "Pergola & lawn install"),
             ("skid-steer-grading", "Grading & dirt work"), ("stripes-commercial", "Weekly maintenance routes")]
    reel_html = "".join(f'<figure>{broll_video(v, autoplay_now=False)}<figcaption>{e(c)}</figcaption></figure>' for v, c in reels)
    total = sum(len(g["services"]) for g in GROUPS)
    return head(f"{C['name']} | Lawn Care, Landscaping & Tree Service in Newton, KS",
                f"{C['name']} of Newton, KS: lawn mowing, fertilizing, landscaping, tree trimming, stump grinding, land clearing, fences, decks, drainage, snow removal and Christmas lights in Newton, Hesston, Halstead, Wichita, McPherson and surrounding towns.",
                "index.html") + hero(
        "Lawn · Landscape · Trees · Construction · Snow",
        SLOGAN,
        f"From weekly mowing to tree removal, decks, drainage and snow plowing — one local crew for every season in {e(C['service_area'])}.",
        "broll-hero",
        f'<a class="btn btn-primary" href="contact.html#quote">Get a free quote</a><a class="btn btn-ghost" href="design-studio.html">✨ Design my yard with AI</a>',
        chips='<div class="badges"><span>✔ Licensed &amp; insured</span><span>✔ Residential &amp; commercial</span><span>✔ Free estimates</span><span>✔ 24/7 emergency tree service</span><span>✔ ' + str(total) + '+ services</span></div>'
    ) + f'''
<section><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">What we do</span><h2>Every outdoor service, one trusted team</h2>
  <p class="lead">Pick a category to see everything we offer — or just call and tell us what you need.</p></div>
  <a class="btn btn-green" href="contact.html#quote">Request service</a></div>
  <div class="grid g3">{"".join(group_card(g) for g in GROUPS)}</div>
</div></section>

<section class="alt"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Recent work</span><h2>Beds that pop. Stripes that stop traffic.</h2>
  <p class="lead">A rotating look at landscaping installs and weekly mowing from across our service area.</p></div>
  <a class="btn btn-ghost dark" href="gallery.html">Full gallery</a></div>
  <div class="grid g2 slideshows">{"".join(slideshow(*s) for s in SLIDESHOWS)}</div>
</div></section>

<section class="dark"><div class="wrap grid g2" style="align-items:center">
  <div class="reveal"><span class="eyebrow">New · AI Design Studio</span><h2>See your new yard before we break ground</h2>
    <p>Snap a photo of your yard, describe your dream — rock beds, a fire-pit patio, fresh sod, a privacy fence — and our AI designer creates a photorealistic concept in seconds. Love it? Send it straight to us for a quote.</p>
    <a class="btn btn-primary" href="design-studio.html">Try the AI Design Studio</a></div>
  <div class="reveal" style="border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow)">
    <img loading="lazy" src="{IMG}tree-ring-stone-border.jpg" alt="Tree ring with natural stone border by Sand Creek" style="aspect-ratio:4/3;object-fit:cover;width:100%"></div>
</div></section>

<section><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">On the job</span><h2>Straight from the crew</h2><p class="lead">Real footage from real Sand Creek projects.</p></div>
  <a class="btn btn-ghost dark" href="gallery.html">Full gallery</a></div>
  <div class="reel">{reel_html}</div>
</div></section>

<section class="dark"><div class="wrap">
  <span class="eyebrow">Why Sand Creek</span><h2>Local, reliable, and easy to work with</h2>
  <div class="stats" style="margin-top:24px">
    <div class="stat reveal"><b>One call</b>Lawn, landscape, trees, construction and snow — no juggling five contractors.</div>
    <div class="stat reveal"><b>Show up</b>Consistent schedules and texts before we arrive.</div>
    <div class="stat reveal"><b>Clean up</b>Every job ends with a blow-off and haul-away.</div>
    <div class="stat reveal"><b>Stand behind it</b>If something isn't right, we come back and make it right.</div>
  </div></div></section>
{service_area_section()}
{social_section()}
{cta_band()}
''' + footer()


def page_group(g):
    tabs = "".join(f'<a href="{x["slug"]}.html"{" aria-current=page" if x is g else ""}>{e(x["nav"])}</a>' for x in GROUPS)
    chips = '<div class="chips">' + "".join(f'<a href="#{s[1]}">{e(s[0])}</a>' for s in g["services"]) + "</div>"
    blocks = []
    for name, anchor, img, vid, desc, bullets in g["services"]:
        if vid:
            media = broll_video(vid, autoplay_now=False)
        elif img:
            media = f'<img loading="lazy" src="{IMG}{img}" alt="{e(name)} — Sand Creek Outdoor Services">'
        else:
            icon = "snow" if "Snow" in name else "spark"
            media = f'<div class="seasonal-art" style="background:radial-gradient(circle at 30% 20%,{"#3b6a86,#14283a" if icon=="snow" else "#7a2b2b,#1c1c1b"})">{ICONS[icon].replace("<svg", "<svg fill=none stroke=white stroke-width=1.3")}</div>'
        q = html.escape(name, quote=True)
        more = f' <a class="btn btn-ghost dark" href="{SNOW_PAGE}">More on snow removal</a>' if anchor == "snow-removal" else ""
        blocks.append(f'''<article class="svc reveal" id="{anchor}"><div class="svc-media">{media}</div><div>
  <h2>{e(name)}</h2><p class="lead">{link_phone(e(desc))}</p>
  <ul class="checks">{"".join(f"<li>{e(b)}</li>" for b in bullets)}</ul>
  <a class="btn btn-green" href="contact.html?service={q}#quote">Quote {e(name.lower())}</a>{more}</div></article>''')
    actions = '<a class="btn btn-primary" href="contact.html#quote">Get a free quote</a>'
    if g["slug"] in ("landscaping", "construction", "lawn-care"):
        actions += '<a class="btn btn-ghost" href="design-studio.html">✨ Visualize it with AI</a>'
    return head(f"{g['title']} | {C['name']}", f"{g['tagline']} " + ", ".join(s[0] for s in g["services"]) + f" in Newton, KS and surrounding towns.",
                g["slug"] + ".html", image=IMG + (g["card_img"] or "lawn-stripes-back.jpg")) + \
        hero("Services", e(g["title"]), e(g["tagline"]), g["broll"], actions, short=True, chips=chips) + \
        f'<div class="svc-tabs"><div class="wrap" role="navigation" aria-label="Service categories">{tabs}</div></div>' + area_note(g) + \
        f'<section><div class="wrap">{"".join(blocks)}</div></section>' + cta_band() + footer()


SNOW_PAGE = "snow-removal-newton-ks.html"
SNOW_FAQ = [
    ("How much does snow removal cost?",
     "It depends on the size of the area and how much snow there is. You can pay per push or set up a seasonal contract. Estimates are free, with no pressure."),
    ("Can I set it up before it snows?",
     "Yes. Call or text now and we'll get your property details ahead of the next storm."),
    ("Do you work nights and weekends?",
     "Yes. We monitor storms, and our snow response is 24/7."),
    ("Do you treat ice?",
     "Yes. We can apply ice melt to driveways, walks and lots."),
]


def page_snow():
    """Search landing page for snow removal. Linked from the seasonal page and the footer, not the main menu."""
    quote = "contact.html?service=Snow Removal#quote"
    call = f'<a class="btn btn-ghost" href="{TEL}">Call {e(C["phone"])}</a>'

    def block(title, lead, bullets, img, alt):
        return f'''<article class="svc reveal"><div class="svc-media"><img loading="lazy" src="{IMG}{img}" alt="{e(alt)}"></div><div>
  <h2>{e(title)}</h2><p class="lead">{e(lead)}</p>
  <ul class="checks">{"".join(f"<li>{e(b)}</li>" for b in bullets)}</ul>
  <a class="btn btn-green" href="{quote}">Get a snow removal quote</a></div></article>'''

    blocks = block("Driveways and walks for homes", "Get out of the driveway without picking up a shovel.",
                   ["Driveway plowing", "Sidewalk & front walk shoveling", "Ice melt application", "Per-push or seasonal plans"],
                   "snow-plow-truck-night.jpg", "Sand Creek plow truck clearing snow at night") + \
        block("Lots and entrances for businesses", "Keep your parking lot and walkways clear for customers and staff.",
              ["Parking lot plowing", "Entrance & walkway shoveling", "Ice melt application", "Seasonal contracts available"],
              "snow-commercial-lot.jpg", "Commercial lot being cleared of snow by Sand Creek")
    faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in SNOW_FAQ)
    towns = "".join(f"<li>{e(x)}</li>" for x in C["towns_20"])
    return head(f"Snow Removal in Newton, KS | {C['name']}",
                f"Snow plowing, shoveling and ice melt for homes and businesses within {C['radius_mowing']} miles of Newton, KS. 24/7 snow response, free estimates. {C['phone']}.",
                SNOW_PAGE, image=IMG + "snow-plow-truck-night.jpg") + \
        hero("24/7 snow response", "Snow Removal in Newton, KS",
             "Snow doesn't wait for business hours, and neither do we. Plowing, shoveling and ice melt for homes and businesses in Newton and nearby towns.",
             "broll-snow", f'<a class="btn btn-primary" href="{quote}">Get a free quote</a>{call}', short=True) + \
        f'''<section><div class="wrap">{blocks}</div></section>
<section class="alt"><div class="wrap">
  <div class="section-head"><div><span class="eyebrow">Service area</span><h2>Where we clear snow</h2>
  <p class="lead">We're based in Newton and clear snow within about {C['radius_mowing']} miles. A little farther out? <a href="{TEL}">Call</a> or <a href="{SMS}">text</a> and ask.</p></div></div>
  <ul class="towns">{towns}</ul></div></section>
<section><div class="wrap" style="max-width:820px"><span class="eyebrow">Common questions</span><h2>Snow removal questions</h2>{faq}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="cta-band reveal">
  <div><h2>Get ahead of the next snow</h2><p style="margin:.4em 0 0;color:var(--sand-200)">Free, no-pressure estimates. Licensed and insured.</p></div>
  <div class="hero-actions" style="margin:0"><a class="btn btn-primary" href="{quote}">Get my free quote</a>{call}</div>
</div></div></section>''' + footer()


def page_gallery():
    cats = [("all", "All"), ("lawn", "Lawn"), ("landscape", "Landscaping"), ("trees", "Trees"), ("construction", "Construction"), ("snow", "Snow"), ("property", "Hauling & Handyman")]
    figs = "".join(f'<figure data-cat="{c}"><img loading="lazy" src="{IMG}{f}" alt="{e(t)}"><figcaption>{e(t)}</figcaption></figure>' for f, c, t in GALLERY)
    vids = [("broll-hero", "Season highlight reel"), ("broll-lawn", "Lawn care"), ("broll-landscape", "Landscaping"),
            ("broll-trees", "Tree services"), ("broll-build", "Construction & grading"), ("broll-snow", "Snow removal"), ("broll-property", "Property services")]
    vgrid = "".join(f'<div class="card reveal"><div class="media">{broll_video(v, autoplay_now=False)}</div><div class="body"><h3>{e(t)}</h3></div></div>' for v, t in vids)
    return head(f"Project Gallery | {C['name']}", "Photos and video of lawns, landscapes, tree work and construction projects by Sand Creek Outdoor Services.", "gallery.html") + \
        hero("Our work", "Project gallery", "Lawns, beds, trees and builds from across our service area.", "broll-hero",
             '<a class="btn btn-primary" href="contact.html#quote">Start your project</a>', short=True) + f'''
<section><div class="wrap">
  <div class="filters">{"".join(f'<button type="button" data-filter="{k}" class="{"on" if k=="all" else ""}">{v}</button>' for k, v in cats)}</div>
  <div class="masonry">{figs}</div></div></section>
<section class="alt"><div class="wrap"><span class="eyebrow">B-roll</span><h2>Project reels</h2><div class="grid g3" style="margin-top:24px">{vgrid}</div></div></section>
<div class="lightbox" role="dialog" aria-label="Photo viewer"><button aria-label="Close">×</button><img alt=""></div>
{social_section()}''' + footer()


def page_studio():
    styles = [("rock-beds", "🪨 River-rock beds"), ("xeriscape", "🌾 Low-water xeriscape"), ("cottage", "🌹 Cottage flowers & mulch"),
              ("modern", "◼ Modern clean lines"), ("patio", "🔥 Patio & fire pit"), ("lawn", "🌱 New sod / lawn"),
              ("privacy", "🪵 Privacy fence"), ("deck", "🛠 New deck"), ("trees", "🌳 Trees & tree rings"),
              ("lighting", "💡 Landscape lighting"), ("holiday", "🎄 Christmas lights")]
    turnstile_head = '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>' if C["turnstile_site_key"] else ""
    turnstile_widget = f'<div class="cf-turnstile field" data-sitekey="{e(C["turnstile_site_key"])}"></div>' if C["turnstile_site_key"] else ""
    return head(f"AI Landscape Design Studio | {C['name']}",
                "Upload a photo of your yard and describe your idea — our AI creates a photorealistic landscape concept you can send to Sand Creek for a quote.",
                "design-studio.html", image=IMG + "front-entry-rock-bed.jpg", extra=turnstile_head) + \
        hero("✨ AI Design Studio", "Bring your yard ideas to life", "Upload a photo, describe what you want, and see a photorealistic concept in seconds. Free to try — then send it to us for a quote.",
             "broll-landscape", '<a class="btn btn-primary" href="#studio">Start designing</a>', short=True) + f'''
<section id="studio"><div class="wrap studio">
  <div class="panel">
    <div class="mode-toggle" role="tablist"><button type="button" class="on" data-mode="photo">📷 Edit my yard photo</button><button type="button" data-mode="text">✍️ Describe only</button></div>
    <div id="photo-step" class="field"><label>1. Upload a photo of your yard</label>
      <div class="dropzone" id="dropzone" tabindex="0" role="button" aria-label="Upload yard photo"><b>Drop a photo here or tap to upload</b><br><small>Stand back far enough to show the whole area. JPG or PNG.</small></div>
      <input type="file" id="photo" accept="image/*" hidden></div>
    <div class="field"><label>2. Pick a style (optional)</label><div class="style-chips">
      {"".join(f'<button type="button" data-style="{k}" aria-pressed="false">{v}</button>' for k, v in styles)}</div></div>
    <div class="field"><label for="idea">3. Describe your idea</label>
      <textarea id="idea" rows="4" maxlength="800" placeholder="e.g. Replace the grass along the house with gray river rock, add three boxwoods and a red Japanese maple near the corner, and black steel edging."></textarea></div>
    {turnstile_widget}
    <button class="btn btn-green" id="generate" type="button" disabled style="width:100%;justify-content:center">✨ Generate my design</button>
    <p class="notice" style="margin-top:14px">Concepts are AI-generated for inspiration. Photos are used only to create your design and are not stored or shared.</p>
  </div>
  <div>
    <div class="canvas" id="canvas"><div class="placeholder"><div style="font-size:2.4rem">🏡</div><b>Your design appears here</b><p>Drag the slider to compare your yard before and after.</p></div></div>
    <p id="ai-note" style="color:var(--muted);font-size:.9rem;margin-top:10px"></p>
    <div id="result-actions" class="hero-actions" hidden>
      <button class="btn btn-primary" id="send-quote" type="button">Get a quote for this design</button>
      <button class="btn btn-ghost dark" id="download" type="button">Download image</button></div>
    <div class="history" id="history"></div>
  </div>
</div></section>
<section class="alt"><div class="wrap grid g3">
  <div class="reveal"><div class="icon">{ICONS["spark"]}</div><h3>1. Snap &amp; describe</h3><p>Take a photo from your driveway or patio and tell the AI what you're dreaming of.</p></div>
  <div class="reveal"><div class="icon">{ICONS["leaf"]}</div><h3>2. Refine</h3><p>Try different styles — rock vs. mulch, modern vs. cottage — and compare side by side.</p></div>
  <div class="reveal"><div class="icon">{ICONS["build"]}</div><h3>3. We build it</h3><p>Send your favorite concept to Sand Creek. We'll visit, fine-tune plants for your site, and give you a real quote.</p></div>
</div></section>
<script src="assets/js/visualizer.js" defer></script>
''' + footer()


def page_contact():
    all_services = [s[0] for g in GROUPS for s in g["services"]]
    # services sometimes referenced by short names from the studio
    checks = "".join(f'<label><input type="checkbox" name="services" value="{e(s)}"> {e(s)}</label>' for s in all_services)
    return head(f"Free Quote & Contact | {C['name']}", f"Request a free estimate from {C['name']}. Call {C['phone']} or send us your project details.", "contact.html") + \
        hero("Contact", "Get your free quote", "Tell us about your project — we usually reply within one business day.", "broll-lawn",
             f'<a class="btn btn-primary" href="{TEL}">Call {e(C["phone"])}</a>{EMAIL_BTN}', short=True) + f'''
<section id="quote"><div class="wrap grid g2" style="align-items:start">
  <form class="panel" id="quote-form" data-endpoint="{e(C['form_endpoint'])}" data-mailto="{e(C['email'])}" data-sms="{SMS}">
    <h2>Request service</h2>
    <div class="row"><div class="field"><label for="n">Name</label><input id="n" name="name" required autocomplete="name"></div>
      <div class="field"><label for="p">Phone</label><input id="p" name="phone" type="tel" required autocomplete="tel"></div></div>
    <div class="row"><div class="field"><label for="em">Email</label><input id="em" name="email" type="email" autocomplete="email"></div>
      <div class="field"><label for="a">Property address</label><input id="a" name="address" autocomplete="street-address"></div></div>
    <div class="field"><label>Services needed</label><div class="check-grid">{checks}</div></div>
    <div class="row"><div class="field"><label for="t">Property type</label><select id="t" name="property_type"><option>Residential</option><option>Commercial</option><option>HOA / Multi-family</option></select></div>
      <div class="field"><label for="w">Timeline</label><select id="w" name="timeline"><option>As soon as possible</option><option>Within a month</option><option>This season</option><option>Just planning</option></select></div></div>
    <div class="field"><label for="m">Project details</label><textarea id="m" name="message" rows="5"></textarea></div>
    <div id="design-preview" class="field"></div>
    <input type="hidden" name="design_thumb"><input class="hp" name="_gotcha" tabindex="-1" autocomplete="off">
    <button class="btn btn-green" type="submit">Send my request</button>
    <p class="form-status" role="status" style="margin-top:10px"></p>
  </form>
  <div>
    <div class="panel" style="margin-bottom:22px"><img src="assets/img/logo-with-phone.webp" width="900" height="339" alt="Sand Creek Outdoor Services — (316) 416-5496" style="width:100%;height:auto;max-width:360px;margin-bottom:14px" loading="lazy"><h3>Talk to us</h3>
      <p>📞 <a href="{TEL}">{e(C['phone'])}</a><br>{EMAIL_P}🕑 {e(C['hours'])}<br>📍 Serving {e(C['service_area'])}</p>
      <div class="social" style="color:var(--green-800)">{social_links()}</div></div>
    <div class="panel"><h3>Prefer to see ideas first?</h3><p>Use our AI Design Studio to visualize your project, then send the concept with your request.</p>
      <a class="btn btn-primary" href="design-studio.html">✨ Open AI Design Studio</a></div>
  </div>
</div></section>
{service_area_section()}
{social_section()}''' + footer()


def page_privacy():
    contact = f'call or text <a href="{TEL}">{e(C["phone"])}</a>' + (f' or email <a href="mailto:{e(C["email"])}">{e(C["email"])}</a>' if C["email"] else "")
    return head(f"Privacy Policy | {C['name']}", f"How {C['name']} handles the information you share through this website.", "privacy.html") + f'''
<section><div class="wrap prose" style="max-width:780px">
  <p class="eyebrow">Legal</p><h1>Privacy policy</h1>
  <p><em>Last updated December 2026</em></p>
  <p>{e(C['legal_name'])} ("we") runs {e(C['domain'])}. This page explains what information the site collects and how we use it.</p>
  <h2>Quote requests</h2>
  <p>When you send the quote form, we receive the details you enter (name, phone, email, address, services and project notes) so we can contact you about your project. We do not sell or share this information with anyone for marketing.</p>
  <h2>AI Design Studio</h2>
  <p>If you upload a photo of your yard, it is sent to an image-generation service (Google Gemini) to create your design concept, and the result is shown back to you. We don't keep your photo on our servers. If you choose to attach the concept to a quote request, a small copy is sent to us with your request.</p>
  <h2>Embedded content</h2>
  <p>Some pages show content from Facebook, Instagram and Google Maps. Those services may set their own cookies and collect usage data under their own privacy policies.</p>
  <h2>Analytics</h2>
  <p>We may use basic, privacy-respecting visitor statistics to understand which pages are useful. These do not identify you personally.</p>
  <h2>Your choices</h2>
  <p>To ask what information we hold about you, or to have it deleted, {contact}.</p>
</div></section>''' + footer()


def page_404():
    # Served by Cloudflare Pages for any missing URL, so links and assets must resolve from the site root.
    return head(f"Page not found | {C['name']}", "This page could not be found.", "404.html", extra='<meta name="robots" content="noindex">', base='<base href="/">') + f'''
<section style="padding:120px 0"><div class="wrap" style="text-align:center;max-width:640px">
  <p class="eyebrow">404</p><h1>We couldn't find that page</h1>
  <p>The link may be old or mistyped. Here are some good places to start:</p>
  <p style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:20px">
    <a class="btn btn-primary" href="index.html">Home</a><a class="btn btn-ghost-dark" href="gallery.html">Gallery</a>
    <a class="btn btn-ghost-dark" href="contact.html#quote">Free quote</a><a class="btn btn-ghost-dark" href="{TEL}">Call {e(C["phone"])}</a></p>
</div></section>''' + footer()


MANIFEST = {
    "name": C["name"], "short_name": "Sand Creek", "start_url": "/", "display": "standalone",
    "background_color": "#faf7f0", "theme_color": "#222222",
    "icons": [{"src": "assets/img/badge-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "assets/img/badge-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}],
}

# Cloudflare Pages response headers: security basics + caching (asset names aren't hashed, so cache 1 week, not forever).
HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: geolocation=(), microphone=(), camera=(self)
/assets/*
  Cache-Control: public, max-age=604800
/*.html
  Cache-Control: public, max-age=0, must-revalidate
"""


SM_DIR = ROOT / "assets/img/sm"   # 1200px copies of the 2400px photos, for phones and small cards


def add_srcset(html_text):
    import re
    def rep(m):
        f = m.group(2)
        if not (SM_DIR / f).exists():
            return m.group(0)
        return (f'{m.group(1)}src="{IMG}{f}" srcset="{IMG}sm/{f} 1200w, {IMG}{f} 2400w" '
                f'sizes="(max-width: 760px) 100vw, 50vw"')
    return re.sub(r'(<img\b[^>]*?)src="assets/img/([\w.-]+\.jpg)"', rep, html_text)


def write(name, content):
    if name.endswith(".html"):
        content = add_srcset(content)
    (ROOT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


if __name__ == "__main__":
    write("index.html", page_index())
    for g in GROUPS:
        write(g["slug"] + ".html", page_group(g))
    write(SNOW_PAGE, page_snow())
    write("gallery.html", page_gallery())
    write("design-studio.html", page_studio())
    write("contact.html", page_contact())
    write("privacy.html", page_privacy())
    write("404.html", page_404())
    write("site.webmanifest", json.dumps(MANIFEST, indent=2) + "\n")
    write("_headers", HEADERS)
    pages = ["", *[g["slug"] + ".html" for g in GROUPS], SNOW_PAGE, "gallery.html", "design-studio.html", "contact.html", "privacy.html"]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>https://{C['domain']}/{p}</loc></url>\n" for p in pages) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: https://{C['domain']}/sitemap.xml\n")
