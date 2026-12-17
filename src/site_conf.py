# Single source of truth for anything that changes between builds.
# START-HERE: "Change the generator, never only the built output."

import os

DOMAIN      = "garbagedisposalrepaircharlottenc.com"
SITE_NAME   = "Garbage Disposal Repair Charlotte NC"

# ---------------------------------------------------------------------------
# Build target — claude/HOST-MAP.md. TARGET=free is the default and it is
# INDEXABLE. No domain is bought; the site lives on the free subdomain.
#   free     canonical on the free host, indexable, full crawler allowlist
#   staging  canonical on the free host, noindex + robots Disallow: /
#   prod     canonical on DOMAIN, indexable          (only if one is ever bought)
# Nothing else in this build may contain a hostname.
# ---------------------------------------------------------------------------
TARGET    = os.environ.get("TARGET", "free")
FREE_HOST = os.environ.get("FREE_HOST", "garbagedisposalrepaircharlottenc.pages.dev")
if   TARGET == "prod":    BASE, NOINDEX = "https://%s" % DOMAIN,    False
elif TARGET == "staging": BASE, NOINDEX = "https://%s" % FREE_HOST, True
else:                     BASE, NOINDEX = "https://%s" % FREE_HOST, False

CITY        = "Charlotte"
STATE       = "NC"
STATE_FULL  = "North Carolina"
COUNTY      = "Mecklenburg County"

# ---------------------------------------------------------------------------
# THE PHONE NUMBER IS A PLACEHOLDER AND THE SITE MUST NOT GO LIVE WITH IT.
# Lead Smart allocates the tracking number only after Site Check + domain
# submission (DEPLOY-PLAYBOOK step 8), so the build cannot know it yet.
# 555-01xx is the reserved fictional range: it can never connect, which is
# deliberate — a number that looks real but is not would be the "fake contact
# detail" the hard rules forbid.
# Per DEPLOY-PLAYBOOK step 8 a placeholder is EXPLICITLY FINE during Lead Smart
# review, so this does not block going live. Swap both lines and rebuild when the
# number is allocated (3-day clock starts at allocation).
# ---------------------------------------------------------------------------
PHONE_DISPLAY = "(704) 555-0100"
PHONE_HREF    = "+17045550100"
PHONE_IS_PLACEHOLDER = True

# Publisher details used in Organization schema and on /about.
# Organization, never LocalBusiness — no address, no crew, no premises.
PUBLISHER   = "Garbage Disposal Repair Charlotte NC"
EMAIL       = "hello@garbagedisposalrepaircharlottenc.com"   # Cloudflare Email Routing — see DEPLOY-PLAYBOOK
EMAIL_LIVE  = False   # flip when routing is configured; a bouncing address is a fake detail

CHECKED_DATE = "14 December 2026"
ACS_RELEASE  = "ACS 2024 5-year"

# Palette: tracker Design tab, p-plumb "Cream & Oxblood".
# --muted was shipped as #8a6a57, which is 4.39:1 on this background and FAILS
# WCAG AA for body text. Replaced with #73604f (5.35:1 on bg, 5.97:1 on white).
PAL = {
    "bg":        "#f7f2e7",
    "surface":   "#ffffff",
    "ink":       "#4a2318",
    "muted":     "#73604f",
    "accent":    "#7a2d19",
    "on_accent": "#fff7ef",
    "line":      "#e3d8c6",
    "deep":      "#3a1b12",
}
FONT_DISPLAY = "Archivo"
FONT_BODY    = "IBM Plex Sans"

# --- Search engine verification -----------------------------------------
# Tied to the URL-prefix properties on the free host, both under
# forcanvause3@gmail.com. A Domain property / DNS TXT is impossible here:
# the site lives on *.pages.dev and we do not control that zone.
# "To stay verified, don't remove these, even after verification succeeds."
GSC_HTML_FILE = "google1790a9333fe7494b.html"   # Google HTML-file method
GSC_META      = "dFH09zY_1uBRWm5LO3k7bfArYKGzgP2rCw9kTDDFkrY"   # Google HTML-tag method
BING_TOKEN    = "C84AEE117E3E357E4A6C62687073FA65"   # Bing XML file + msvalidate.01

# Compliance: anything here appearing in built output fails the build.
BANNED = [
    "24/7", "24-7", "24 hour", "24-hour", "around the clock",
    "same day", "same-day",
    "free quote", "free estimate", "free inspection", "free consultation",
    "discount", "special offer", "senior pricing", "coupon",
    "$", "starting at", "per hour", "flat rate", "price list", "pricing page",
    "licensed and insured", "years of experience", "our technicians", "our team",
    "our fleet", "family owned", "family-owned", "satisfaction guaranteed",
    "5-star", "five star", "testimonial", "review from",
]
# Tokens allowed despite looking like the above (checked individually).
BANNED_EXEMPT = ["hours", "hourly"]
