#!/usr/bin/env python3
"""Content-quality and interlinking checks. Exit 1 on failure."""
import os, re, sys, html, itertools, collections

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist")
fails = []

def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()

def pages(pref):
    out = []
    for d, _, fs in os.walk(os.path.join(ROOT, pref)):
        for f in fs:
            if f == "index.html":
                p = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/")
                if p.count("/") == 2:
                    out.append(p)
    return sorted(out)

def strip_chrome(h):
    """Main content only: no nav, header, footer, crumbs, cards, chips, CTA, sources."""
    m = re.search(r"<main[^>]*>(.*)</main>", h, re.S)
    s = m.group(1) if m else h
    for pat in (r"<nav\b.*?</nav>", r"<aside\b.*?</aside>", r'<ol class="crumb".*?</ol>',
                r'<ul class="card-grid".*?</ul>', r'<ul class="chips">.*?</ul>',
                r'<section class="cta\b.*?</section>', r'<div class="cta".*?</div>\s*</section>',
                r'<div class="src".*?</div>', r'<ul class="facts">.*?</ul>',
                r"<svg\b.*?</svg>", r"<script\b.*?</script>", r"<style\b.*?</style>"):
        s = re.sub(pat, " ", s, flags=re.S | re.I)
    return s

def region(h, which):
    s = strip_chrome(h)
    faq = re.search(r'<div class="faq">(.*?)</div>\s*</section>', s, re.S)
    faqtxt = faq.group(1) if faq else ""
    if which == "faq":
        s = faqtxt
    else:
        s = s.replace(faqtxt, " ")
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).lower()
    s = re.sub(r"[^a-z0-9%$.,\s-]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def shingles(t, n=8):
    w = t.split()
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}

def jaccard(a, b):
    if not a or not b: return 0.0
    return len(a & b) / len(a | b)

def band(texts, thresh_frac):
    """share of each page's 8-gram shingles that appear on >= thresh_frac of pages"""
    sh = [shingles(t) for t in texts]
    cnt = collections.Counter()
    for s in sh: cnt.update(s)
    lim = max(2, int(len(texts) * thresh_frac))
    hot = {k for k, v in cnt.items() if v >= lim}
    return [100.0 * len(s & hot) / max(1, len(s)) for s in sh]

def report(label, paths, thresh_frac, jac_limit, band_limit):
    body = [region(read(p), "body") for p in paths]
    faqt = [region(read(p), "faq") for p in paths]
    words = [len(t.split()) for t in body]
    sh = [shingles(t) for t in body]
    worst, wp = 0, ("", "")
    for (i, a), (j, b) in itertools.combinations(list(enumerate(sh)), 2):
        v = jaccard(a, b)
        if v > worst: worst, wp = v, (paths[i], paths[j])
    bb = band(body, thresh_frac)
    fb = band(faqt, thresh_frac) if any(faqt) else [0]
    print("\n%s  (n=%d)" % (label, len(paths)))
    print("  core words/page        %d median, %d min" % (sorted(words)[len(words)//2], min(words)))
    print("  worst Jaccard pair     %.3f   (%s vs %s)" % (worst, wp[0].split('/')[-2], wp[1].split('/')[-2]))
    print("  BODY top-band repeat   %.1f%% mean, %.1f%% max" % (sum(bb)/len(bb), max(bb)))
    print("  FAQ  top-band repeat   %.1f%% mean, %.1f%% max" % (sum(fb)/len(fb), max(fb)))
    if worst > jac_limit: fails.append("%s: Jaccard %.3f > %.2f" % (label, worst, jac_limit))
    if max(bb) > band_limit: fails.append("%s: body band %.1f%% > %d%%" % (label, max(bb), band_limit))
    if max(fb) > 25: fails.append("%s: FAQ band %.1f%% > 25%%" % (label, max(fb)))

AREAS = pages("service-areas")
SVCS = pages("services")
report("AREA pages", AREAS, 0.60, 0.60, 10)
report("SERVICE pages", SVCS, 0.60, 0.60, 10)

# ---------------------------------------------------------------------------
# INTERLINKING — count links inside <p> only, per claude/INTERLINKING.md
# ---------------------------------------------------------------------------
def prose_links(h):
    s = strip_chrome(h)
    out = []
    for p in re.findall(r"<p[^>]*>.*?</p>", s, re.S):
        for m in re.finditer(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', p, re.S):
            out.append((m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()))
    return out

svc_slugs = [p.split("/")[1] for p in SVCS]
home_links = prose_links(read("index.html"))
hit = {s for href, _ in home_links for s in svc_slugs if re.search(r"(^|/)services/%s/$" % s, href)}
missing = set(svc_slugs) - hit
if missing: fails.append("home does not link these services in prose: %s" % sorted(missing))
print("\nINTERLINKING")
print("  home -> service pages in prose      %d / %d" % (len(hit), len(svc_slugs)))

n_svc_home = sum(1 for p in SVCS if any(l[0].endswith("index.html") for l in prose_links(read(p))))
print("  service -> home in prose            %d / %d" % (n_svc_home, len(SVCS)))
if n_svc_home < len(SVCS): fails.append("service pages missing prose link home")

ok_home = ok_two = 0
for p in AREAS:
    ls = prose_links(read(p))
    if any(l[0].endswith("index.html") for l in ls): ok_home += 1
    if len({s for href, _ in ls for s in svc_slugs if re.search(r"(^|/)services/%s/$" % s, href)}) >= 2: ok_two += 1
print("  area -> home in prose               %d / %d" % (ok_home, len(AREAS)))
print("  area -> >=2 services in prose       %d / %d" % (ok_two, len(AREAS)))
if ok_home < len(AREAS): fails.append("area pages missing prose link home")
if ok_two < len(AREAS): fails.append("area pages missing 2 prose service links")

GUIDES = pages("guides")
g_ok = sum(1 for p in GUIDES if any("/services/" in l[0] for l in prose_links(read(p))))
print("  guide -> service page in prose      %d / %d" % (g_ok, len(GUIDES)))
if g_ok < len(GUIDES): fails.append("guides missing prose service link")

all_links = []
for p in AREAS + SVCS + GUIDES + ["index.html"]:
    all_links += [l for l in prose_links(read(p)) if re.search(r"(^|/)services/[a-z-]+/$", l[0])]
anchors = collections.Counter(a.lower() for _, a in all_links)
print("  in-prose links into services        %d, %d distinct anchors"
      % (len(all_links), len(anchors)))
print("  most-used anchor                    %r x%d" % anchors.most_common(1)[0])
if len(anchors) < len(all_links) / 3:
    fails.append("anchor diversity too low: %d distinct of %d" % (len(anchors), len(all_links)))
if anchors.most_common(1)[0][1] > 8:
    fails.append("anchor %r used %d times (>8)" % anchors.most_common(1)[0])

# INTERLINKING: "Do not link the same keyword twice on one page."
dupe_pages = []
for p in AREAS + SVCS + GUIDES + ["index.html"]:
    tgts = [h for h, _ in prose_links(read(p)) if re.search(r"(^|/)services/[a-z-]+/$", h)]
    norm = [re.search(r"services/([a-z-]+)/$", t).group(1) for t in tgts]
    d = [k for k, v in collections.Counter(norm).items() if v > 1]
    if d: dupe_pages.append("%s -> %s" % (p, d))
print("  pages linking one service twice      %d" % len(dupe_pages))
if dupe_pages:
    fails.append("same service linked twice in prose: %s" % dupe_pages[:4])

stubs = sum(1 for _, a in all_links if re.fullmatch(r"(more on .*|read more|learn more|.*→)", a.lower()))
print("  navigation-stub anchors             %d" % stubs)
if stubs: fails.append("%d navigation-stub anchors" % stubs)

# lead-service spread
leads = collections.Counter()
for p in AREAS:
    h = read(p)
    ms = re.findall(r"<h2>([^<]+) in [^<]+</h2>", h)
    if len(ms) > 1: leads[ms[1]] += 1
print("  lead-service spread across areas    %s" % dict(leads))
if len(leads) < 5: fails.append("lead service spread too narrow: %s" % dict(leads))

print()
if fails:
    for f in fails: print("FAIL  " + f)
    sys.exit(1)
print("content quality: all checks passed")
