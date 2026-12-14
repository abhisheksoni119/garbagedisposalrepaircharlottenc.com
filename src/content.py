import math
from site_conf import *
from shell import esc, attr
import anchors as A
from services import BY_SLUG

CLT = (35.2271, -80.8431)

# Different salt per block so the pools do not move in lockstep (START-HERE).
SALT = {"lead": 3, "second": 5, "home": 7, "closing": 11, "sources": 13, "scope": 17,
        "areaarea": 19, "svcarea": 23, "sibling": 29, "guide": 31, "faq": 37,
        "lede": 41, "rank": 43, "value": 47, "zips": 53, "house": 59,
        "life": 61, "runner": 67, "pract": 71, "load": 73}

def pick(pool, i, salt):
    return pool[(i + salt) % len(pool)]

# ---------------------------------------------------------------------------
# Per-area SVG map card. Drawn from the area's real lat/lng, so every card is
# different by construction. No faces, no brand marks, zero image credits.
# HTML entities do not render inside <text> — literal characters only.
# ---------------------------------------------------------------------------
def mapcard(a, idx):
    W, H = 400, 190
    dlat = a["lat"] - CLT[0]
    dlng = (a["lng"] - CLT[1]) * math.cos(math.radians(CLT[0]))
    scale = 150.0 / max(0.30, max(abs(dlat), abs(dlng)) * 1.9)
    cx, cy = W * 0.30, H * 0.56
    px = cx + dlng * scale
    py = cy - dlat * scale
    px = max(58, min(W - 58, px)); py = max(34, min(H - 30, py))
    rings = "".join(
        '<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="1" opacity="%.2f"/>'
        % (cx, cy, rr, PAL["line"], op) for rr, op in ((34, .9), (62, .65), (90, .45), (118, .3)))
    # a few deterministic street-ish strokes seeded from the coordinates
    seed = int(abs(a["lat"] * 1000) + abs(a["lng"] * 1000)) + idx
    lines = ""
    for k in range(5):
        t = (seed + k * 37) % 97 / 97.0
        y = 18 + t * (H - 40)
        x0 = 8 + ((seed + k * 53) % 40)
        x1 = W - 8 - ((seed + k * 29) % 46)
        lines += ('<path d="M%.0f %.0f L%.0f %.0f" stroke="%s" stroke-width="1" opacity=".5"/>'
                  % (x0, y, x1, y - 6 + (k % 3) * 6, PAL["line"]))
    zips = " ".join(a["zips"][:4])
    return (
     '<svg class="mapcard" viewBox="0 0 %(w)d %(h)d" role="img" '
     'aria-label="Sketch map showing %(nm)s about %(d).0f miles from uptown Charlotte">'
     '<rect width="%(w)d" height="%(h)d" fill="%(bg)s"/>%(lines)s%(rings)s'
     '<circle cx="%(cx).1f" cy="%(cy).1f" r="4.5" fill="%(muted)s"/>'
     '<text x="%(cx).1f" y="%(cyl).1f" font-family="%(fb)s" font-size="11" fill="%(muted)s" '
     'text-anchor="middle">Charlotte</text>'
     '<path d="M%(cx).1f %(cy).1f L%(px).1f %(py).1f" stroke="%(accent)s" stroke-width="1.6" '
     'stroke-dasharray="4 3" opacity=".8"/>'
     '<circle cx="%(px).1f" cy="%(py).1f" r="7" fill="%(accent)s"/>'
     '<text x="%(px).1f" y="%(pyl).1f" font-family="%(fd)s" font-size="14" font-weight="650" '
     'fill="%(ink)s" text-anchor="middle">%(nm)s</text>'
     '<text x="12" y="%(zy)d" font-family="%(fb)s" font-size="11" fill="%(muted)s">%(zips)s</text>'
     '<text x="%(w2)d" y="%(zy)d" font-family="%(fb)s" font-size="11" fill="%(muted)s" '
     'text-anchor="end">%(d).1f mi from uptown</text>'
     '</svg>'
    ) % {"w": W, "h": H, "w2": W - 12, "bg": PAL["bg"], "line": PAL["line"], "lines": lines,
         "rings": rings, "cx": cx, "cy": cy, "cyl": cy + 18, "px": px, "py": py,
         "pyl": py - 13, "accent": PAL["accent"], "muted": PAL["muted"], "ink": PAL["ink"],
         "fd": FONT_DISPLAY, "fb": FONT_BODY, "nm": esc(a["name"]), "d": a["dist"],
         "zips": esc(zips), "zy": H - 12}

# ---------------------------------------------------------------------------
# Housing paragraph — four independent real attributes, so no two areas match.
# ---------------------------------------------------------------------------
def era_phrase(a):
    if a["pre80"] >= 38:
        return ("%.0f%% of its homes went up before 1980, the oldest stock on this site after Gastonia"
                % a["pre80"]) if a["name"] != "Gastonia" else \
               ("%.0f%% of its homes went up before 1980, the oldest housing stock anywhere on this site"
                % a["pre80"])
    if a["pre80"] >= 27:
        return "%.0f%% of its homes predate 1980" % a["pre80"]
    if a["new2010"] >= 35:
        return "%.0f%% of its homes have gone up since 2010" % a["new2010"]
    if a["pre80"] <= 9:
        return "under one home in ten predates 1980" % ()
    return "%.0f%% of its homes predate 1980 and %.0f%% date from 2010 or later" % (a["pre80"], a["new2010"])

def housing_para(a, i):
    return pick(A.AREA_HOUSING, i, SALT["house"]).format(
        t=esc(a["name"]), yr=a["medyear"], era=era_phrase(a), hh="%.2f" % a["avghh"],
        det="%.1f%%" % a["detpct"], th=f"{a['hh']:,}", oo=f"{a['owner']:,}",
        op="%.1f%%" % a["ownpct"])

ORD = {1:"first",2:"second",3:"third",4:"fourth",5:"fifth",6:"sixth",7:"seventh",8:"eighth",
       9:"ninth",10:"tenth",11:"eleventh",12:"twelfth",13:"thirteenth",14:"fourteenth",
       15:"fifteenth",16:"sixteenth",17:"seventeenth",18:"eighteenth",19:"nineteenth",20:"twentieth"}

def area_extra(a, i, all_areas):
    """Three data-derived sentences that cannot be shared between areas."""
    by_age = sorted(all_areas, key=lambda x: x["medyear"])
    by_hh  = sorted(all_areas, key=lambda x: -x["avghh"])
    r1 = ORD[by_age.index(a) + 1]
    r2 = ORD[by_hh.index(a) + 1]
    rank = pick(A.AREA_RANK, i, SALT["rank"]).format(t=esc(a["name"]), r1=r1, r2=r2)
    tot = sum(x["owner"] for x in all_areas)
    by_own = sorted(all_areas, key=lambda x: -x["owner"])
    val = pick(A.AREA_SHARE, i, SALT["value"]).format(
        rk=ORD[by_own.index(a) + 1], sh="%.1f%%" % (100.0 * a["owner"] / tot))
    return rank + " " + val

NTH = {1:"first",2:"second",3:"third",4:"fourth",5:"fifth",6:"sixth"}

def area_depth(a, i, all_areas):
    """Two further data-derived paragraphs. Every number is this area's own."""
    age = 2026 - a["medyear"]
    n = max(1, round(age / 11.5))
    life = pick(A.AREA_LIFETIME, i, SALT["life"]).format(
        t=esc(a["name"]), age=age, n=n, nth=NTH.get(n + 1, "next"))
    load = pick(A.AREA_LOAD, i, SALT["load"]).format(t=esc(a["name"]), hh="%.2f" % a["avghh"])
    pract = pick(A.AREA_PRACTICAL, i, SALT["pract"]).format(
        t=esc(a["name"]), det="%.1f%%" % a["detpct"])
    return life + " " + load, pract

def svc_order(a):
    """Services ranked by this area's own z-scores, lead first. No ties, no overlap."""
    sc = sorted(a["scores"].items(), key=lambda kv: -kv[1])
    return [a["lead"]] + [k for k, _ in sc if k != a["lead"]]

def runner_up(a, i, r, order):
    """4th and 5th by z-score — the slices above are already taken."""
    o = svc_order(a)
    s2, s3 = BY_SLUG[o[3]], BY_SLUG[o[4]]
    return pick(A.AREA_RUNNERUP, i, SALT["runner"]).format(
        t=esc(a["name"]),
        s2=service_link(r, s2["slug"], pick(A.SVC_NAME[s2["slug"]], i + 1, SALT["runner"])),
        s3=service_link(r, s3["slug"], pick(A.SVC_NAME[s3["slug"]], i + 4, SALT["runner"])))

def why_lead(a):
    """Honest, data-derived reason this area's lead fault leads. One sentence."""
    L = a["lead"]
    n = esc(a["name"])
    if L == "replacement":
        return ("With %.0f%% of %s homes built before 1980, a large share of the disposals here are "
                "original to a kitchen that has been remodelled around them, or are already on their "
                "second unit." % (a["pre80"], n))
    if L == "humming":
        return ("A median build year of %d puts most %s kitchens in the band where a disposal has run "
                "long enough for the bearings to bind but not long enough for the shell to go."
                % (a["medyear"], n))
    if L == "jammed":
        return ("At %.2f people per household, %s runs one of the heaviest food loads in this service "
                "area through a sink of ordinary size." % (a["avghh"], n))
    if L == "drain-clog":
        return ("Only %.1f%% of %s housing is detached — the lowest share on this site bar none is "
                "Pineville's 40.2%% — and attached homes tend to run a longer, flatter branch to the "
                "stack." % (a["detpct"], n))
    if L == "leaking":
        return ("A median build year of %d makes %s one of the two oldest areas here, and a shell that "
                "has held standing water for that long is where bottom leaks come from."
                % (a["medyear"], n))
    if L == "wont-turn-on":
        return ("With %.0f%% of homes built since 2010, %s kitchens are new enough that a silent unit "
                "is far more often a tripped GFCI than a worn-out motor." % (a["new2010"], n))
    if L == "smells-bad":
        return ("Households average %.2f people in %s, among the smallest here — and a disposal that "
                "runs a few times a week never flushes itself clean." % (a["avghh"], n))
    return ""

# ---------------------------------------------------------------------------
# Area FAQs — six shapes, three per page, answers generated from that area's
# own numbers so they are unique by construction rather than drawn from a bank.
# (Santa Barbara / tow-truck lesson: a shared question bank cannot be fixed by
# adding variants.)
# ---------------------------------------------------------------------------
def area_faqs(a, i):
    nm = a["name"]
    zl = a["zips"]
    zips_txt = zl[0] if len(zl) == 1 else (", ".join(zl[:-1]) + " and " + zl[-1])
    lead = BY_SLUG[a["lead"]]
    pool = [
      ("How old are most kitchens in %s?" % nm,
       "The median home in %s was built in %d. %.0f%% of the stock predates 1980 and %.0f%% dates from "
       "2010 or later. That matters because a continuous-feed disposal runs roughly 8 to 15 years, so a "
       "kitchen that has not been touched since it was built is usually on its second or third unit by now."
       % (nm, a["medyear"], a["pre80"], a["new2010"])),
      ("Does household size change how often a disposal fails in %s?" % nm,
       "It changes how hard the unit works. %s households average %.2f people against a range of 2.31 to "
       "3.26 across this service area. More people means more food volume through the same size of grinding "
       "chamber, which shows up as jams and drain blockages rather than as motor failure."
       % (nm, a["avghh"])),
      ("Which garbage disposal fault is most common in %s?" % nm,
       "%s On that reading, %s is the fault worth checking first here."
       % (why_lead(a), lead["name"].lower())),
      ("Which ZIP codes in %s do you cover?" % nm,
       "%s. %s sits about %.1f miles from uptown Charlotte in %s County, and every ZIP listed on this "
       "site is one a local provider is paid to take calls from."
       % (zips_txt, nm, a["dist"], a["county"])),
      ("Are %s homes mostly houses or townhomes?" % nm,
       "%.1f%% of the housing in %s is detached. The rest is attached or multi-unit, and that part tends "
       "to run a longer horizontal branch line to reach a shared stack — which is why drain blockages "
       "recur more often in attached housing than in detached."
       % (a["detpct"], nm)),
      ("How far is %s from Charlotte?" % nm,
       "About %.1f miles from uptown, in %s County. %s of the %s occupied homes here are owner-occupied, "
       "which is %.1f%% — the figure that matters for a kitchen repair, because a tenant calls a landlord "
       "and an owner calls a plumber."
       % (a["dist"], a["county"], f"{a['owner']:,}", f"{a['hh']:,}", a["ownpct"])),
    ]
    start = (i + SALT["faq"]) % len(pool)
    return [pool[(start + k) % len(pool)] for k in range(3)]

def service_link(r, slug, text):
    return '<a href="%sservices/%s/">%s</a>' % (r, slug, esc(text))

def area_link(r, slug, text):
    return '<a href="%sservice-areas/%s/">%s</a>' % (r, slug, esc(text))

def sources_block(a, i, extra=""):
    s1 = pick(A.SOURCES_NOTE, i, SALT["sources"]).format(acs=ACS_RELEASE, date=CHECKED_DATE)
    s2 = pick(A.SCOPE_NOTE, i, SALT["scope"])
    return ('<div class="src"><p><strong>Sources and scope.</strong> %s %s</p>'
            '<p>Housing and household figures: '
            '<a href="https://censusreporter.org/" rel="nofollow noopener">Census Reporter</a>, '
            'drawn from the American Community Survey. %s</p></div>' % (s1, s2, extra))
