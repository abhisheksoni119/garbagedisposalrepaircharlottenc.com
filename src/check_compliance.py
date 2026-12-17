#!/usr/bin/env python3
"""Compliance + structural sweep. Exit 1 on any failure."""
import os, re, sys, html, json, collections
from site_conf import BANNED, PHONE_DISPLAY, PHONE_IS_PLACEHOLDER, BASE

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist")
fails, warns = [], []

def pages():
    # Google's ownership file ends in .html but is NOT a content page: its
    # body is fixed by Google and must not be touched. Auditing it as a page
    # produces six guaranteed false failures (no h1/title/canonical/etc).
    from site_conf import GSC_HTML_FILE
    NOT_PAGES = {GSC_HTML_FILE}
    for d, _, fs in os.walk(ROOT):
        for f in sorted(fs):
            if f.endswith(".html") and f not in NOT_PAGES:
                p = os.path.join(d, f)
                yield os.path.relpath(p, ROOT), open(p, encoding="utf-8").read()

BLOCK = ("p","div","section","header","footer","nav","aside","main","li","ul","ol",
         "h1","h2","h3","h4","h5","h6","td","th","tr","table","details","summary","a","span")

def visible(h, sep=" "):
    """sep='\u00b6' marks block boundaries so cross-element adjacency is not read as prose."""
    s = re.sub(r"<script\b.*?</script>", " ", h, flags=re.S | re.I)
    s = re.sub(r"<style\b.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<svg\b.*?</svg>", " ", s, flags=re.S | re.I)
    if sep != " ":
        s = re.sub(r"</(?:%s)>" % "|".join(BLOCK), sep, s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"[ \t]+", " ", s)

ALL = list(pages())
print("pages: %d" % len(ALL))

# 1 — banned tokens in visible copy
for path, h in ALL:
    v = visible(h).lower()
    for b in BANNED:
        if b == "$":
            if re.search(r"\$\s*\d", v):
                fails.append("%s: dollar amount in copy" % path)
            continue
        if b in v:
            fails.append("%s: banned token %r" % (path, b))

# 2 — no forms, no inputs anywhere
for path, h in ALL:
    for pat, label in ((r"<form\b", "form"), (r"<input\b", "input"),
                       (r"<textarea\b", "textarea"), (r"<select\b", "select")):
        if re.search(pat, h, re.I):
            fails.append("%s: contains <%s>" % (path, label))

# 3 — placeholder phone must not ship
if PHONE_IS_PLACEHOLDER:
    warns.append("PHONE IS A PLACEHOLDER (%s) — explicitly fine for launch and Lead Smart review (playbook step 8)"
                 % PHONE_DISPLAY)
for path, h in ALL:
    for m in re.findall(r"tel:\+?[0-9]+", h):
        if m != "tel:" + "+17045550100" and not PHONE_IS_PLACEHOLDER:
            fails.append("%s: unexpected tel: %s" % (path, m))

# 4 — every internal href/src page-relative, never root-absolute
for path, h in ALL:
    for m in re.finditer(r'(?:href|src)="(/[^/][^"]*)"', h):
        fails.append("%s: root-absolute link %s" % (path, m.group(1)))

# 5 — dead internal links
have = {p.replace(os.sep, "/") for p, _ in ALL}
have |= {"sitemap.xml", "robots.txt", "llms.txt", "favicon.svg", "_headers"}
dead = 0
for path, h in ALL:
    base = os.path.dirname(path.replace(os.sep, "/"))
    for m in re.finditer(r'(?:href|src)="([^"#:]+)"', h):
        t = m.group(1)
        if t.startswith(("http", "mailto:", "tel:", "data:", "//")) or not t:
            continue
        tgt = os.path.normpath(os.path.join(base, t)).replace(os.sep, "/")
        if tgt.endswith("/"):
            tgt += "index.html"
        elif "." not in os.path.basename(tgt):
            tgt += "/index.html"
        if tgt not in have:
            fails.append("%s: dead link -> %s (%s)" % (path, t, tgt)); dead += 1
print("dead internal links: %d" % dead)

# 6 — one H1, heading order, no h4 in nav/footer
for path, h in ALL:
    n1 = len(re.findall(r"<h1\b", h))
    if n1 != 1:
        fails.append("%s: %d <h1>" % (path, n1))
    if re.search(r"<h4\b", h):
        fails.append("%s: contains <h4>" % path)
    order = [int(x) for x in re.findall(r"<h([1-6])\b", h)]
    for a, b in zip(order, order[1:]):
        if b > a + 1:
            fails.append("%s: heading jump h%d -> h%d" % (path, a, b))

# 6b — orphan headings: a heading with no text before the next heading
for path, h in ALL:
    m = re.search(r"<main[^>]*>(.*)</main>", h, re.S)
    body = m.group(1) if m else h
    # a heading with nothing but markup before the next heading of ANY level,
    # excluding card grids and chip lists, which legitimately follow a band heading
    stripped = re.sub(r'<ul class="(?:card-grid|chips|facts)">.*?</ul>', "<!--cards-->", body, flags=re.S)
    stripped = re.sub(r"<svg\b.*?</svg>", " ", stripped, flags=re.S)
    for m in re.finditer(r"<h([2-6])\b[^>]*>(.*?)</h\1>(.*?)(?=<h[2-6]\b|</main>)", stripped, re.S):
        gap = re.sub(r"<[^>]+>", " ", m.group(3))
        if "<!--cards-->" in m.group(3):
            continue
        if len(html.unescape(gap).split()) < 4:
            fails.append("%s: orphan heading %r" % (path, re.sub(r"<[^>]+>", "", m.group(2))[:48]))

# 7 — titles / descriptions / canonicals unique and present
titles, descs = collections.Counter(), collections.Counter()
for path, h in ALL:
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', h, re.S)
    c = re.search(r'<link rel="canonical" href="(.*?)"', h)
    if not t: fails.append("%s: no <title>" % path)
    if not d: fails.append("%s: no meta description" % path)
    if not c: fails.append("%s: no canonical" % path)
    if t:
        titles[t.group(1)] += 1
        if len(html.unescape(t.group(1))) > 62:
            warns.append("%s: title %d chars" % (path, len(html.unescape(t.group(1)))))
    if d: descs[d.group(1)] += 1
for k, v in titles.items():
    if v > 1: fails.append("duplicate title x%d: %s" % (v, k[:70]))
for k, v in descs.items():
    if v > 1: fails.append("duplicate description x%d: %s" % (v, k[:70]))

# 8 — template leaks and prose defects
for path, h in ALL:
    v = visible(h, "\u00b6")
    for pat, label in ((r"\{[a-z_0-9]+\}", "unrendered {placeholder}"),
                       (r">None<|=\s*None\b|:\s*None\b", "None leak"), (r"\bundefined\b", "undefined"),
                       (r"\bnan\b", "nan"), (r"%\(", "unrendered %("),
                       (r"\b([A-Za-z]{3,}) \1\b", "repeated word")):
        m = re.search(pat, v)
        if m:
            fails.append("%s: %s -> %r" % (path, label, v[max(0,m.start()-45):m.start()+45]))
    # lowercase sentence starts
    for m in re.finditer(r"(?:^|[.!?]\s+)([a-z][a-z]{2,})", v.replace("\u00b6", "\n")):
        frag = v[max(0, m.start()-50):m.start()+50]
        if "e.g" in frag or "i.e" in frag or "mi from" in frag:
            continue
        fails.append("%s: lowercase sentence start -> %r" % (path, frag))
        break

# 9 — schema sanity
for path, h in ALL:
    for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            j = json.loads(blob)
        except Exception as e:
            fails.append("%s: bad JSON-LD (%s)" % (path, e)); continue
        s = json.dumps(j)
        for bad in ("AggregateRating", "Review", "LocalBusiness", "priceRange", "offers"):
            if bad in s:
                fails.append("%s: schema contains %s" % (path, bad))

# 10 — images carry dimensions or are inline SVG; alt text present and unique
alts = collections.Counter()
for path, h in ALL:
    for m in re.finditer(r"<img\b[^>]*>", h):
        tag = m.group(0)
        if 'alt="' not in tag: fails.append("%s: <img> without alt" % path)
        if "width=" not in tag or "height=" not in tag:
            fails.append("%s: <img> without width/height" % path)
    for m in re.finditer(r'<svg[^>]*aria-label="([^"]+)"', h):
        alts[m.group(1)] += 1
bad_alt = [k for k, v in alts.items() if v > 2]
if bad_alt:
    fails.append("map-card aria-label used more than twice: %s" % bad_alt[:3])
print("distinct map-card labels: %d" % len(alts))

# 11 — referral disclosure present on every page
for path, h in ALL:
    if "referral service" not in visible(h).lower():
        fails.append("%s: no referral disclosure" % path)

# 12 — CSS gutter rule survived
css = [h for p, h in ALL if p == "index.html"][0]
if "padding-inline:20px" not in css:
    fails.append("CSS: .wrap gutter is not longhand padding-inline")
if re.search(r"html\{[^}]*overflow-x:\s*clip", css):
    fails.append("CSS: overflow-x:clip on html (breaks sticky header)")
if "white-space:nowrap" not in css:
    fails.append("CSS: sticky button nowrap missing")

print()
for w in warns: print("WARN  " + w)
print()
if fails:
    for f in fails[:60]: print("FAIL  " + f)
    print("\n%d failures" % len(fails)); sys.exit(1)
print("compliance: all checks passed")
