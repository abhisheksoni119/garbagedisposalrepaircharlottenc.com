import json, html
from site_conf import *
from tpl import CSS, JS, ICON_PHONE, ICON_TOP, ICON_BURGER, ICON_X, LOGO

def esc(s): return html.escape(str(s), quote=False)
def attr(s): return html.escape(str(s), quote=True)

def rel(depth): return "../" * depth if depth else ""

def call_btn(cls="btn btn-call", label=None):
    lab = label or PHONE_DISPLAY
    return ('<a class="%s" href="tel:%s">%s<span>%s</span></a>'
            % (cls, PHONE_HREF, ICON_PHONE, esc(lab)))

def second_btn(r, cls="btn btn-2"):
    return '<a class="%s" href="%sservices/">Talk to a local technician</a>' % (cls, r)

NAV = [("services/", "Faults &amp; services"), ("service-areas/", "Service areas"),
       ("guides/", "Guides"), ("about/", "About")]

def header(r):
    nav = "".join('<a href="%s%s">%s</a>' % (r, h, t) for h, t in NAV)
    return (
     '<header class="hdr"><div class="wrap hdr-in">'
     '<a class="brand" href="%(r)sindex.html">%(logo)s<span><b>Garbage Disposal Repair</b>'
     '<i>Charlotte, North Carolina</i></span></a>'
     '<nav class="nav" aria-label="Main">%(nav)s</nav>'
     '%(call)s'
     '<button class="burger" type="button" aria-expanded="false" aria-controls="drawer" '
     'aria-label="Open menu">%(burger)s</button>'
     '</div></header>' % {"r": r, "logo": LOGO, "nav": nav, "burger": ICON_BURGER,
                          "call": call_btn()})

def drawer(r, services, area_bands):
    s = "".join('<a href="%sservices/%s/">%s</a>' % (r, x["slug"], esc(x["name"])) for x in services)
    a = ""
    for band, rows in area_bands:
        a += '<p class="gl">%s</p>' % esc(band)
        a += "".join('<a href="%sservice-areas/%s/">%s</a>' % (r, x["slug"], esc(x["name"])) for x in rows)
    return (
     '<div class="scrim" id="scrim"></div>'
     '<aside class="drawer" id="drawer" data-open="0" aria-hidden="true" aria-label="Menu">'
     '<div class="drawer-top"><span class="gl" style="margin:0">Menu</span>'
     '<button class="x" type="button" aria-label="Close menu">%(x)s</button></div>'
     '<a href="%(r)sindex.html">Garbage disposal repair in Charlotte</a>'
     '<p class="gl">Faults &amp; services</p>%(s)s'
     '<a href="%(r)sservices/">All seven faults</a>'
     '%(a)s'
     '<a href="%(r)sservice-areas/">All 20 service areas</a>'
     '<p class="gl">More</p>'
     '<a href="%(r)sguides/">Guides</a><a href="%(r)sabout/">About</a>'
     '</aside>' % {"r": r, "x": ICON_X, "s": s, "a": a})

def footer(r, services, nearest, n_areas):
    s = "".join('<li><a href="%sservices/%s/">%s</a></li>' % (r, x["slug"], esc(x["name"])) for x in services)
    a = "".join('<li><a href="%sservice-areas/%s/">%s</a></li>' % (r, x["slug"], esc(x["name"])) for x in nearest)
    email_line = ('<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)) if EMAIL_LIVE else "Contact us by phone."
    return (
     '<footer><div class="wrap">'
     '<div class="cols">'
     '<div><p class="gl">Faults &amp; services</p><ul>%(s)s</ul></div>'
     '<div><p class="gl">Nearest areas</p><ul>%(a)s'
     '<li><a href="%(r)sservice-areas/">All %(n)d areas</a></li></ul></div>'
     '<div><p class="gl">Guides</p><ul>'
     '<li><a href="%(r)sguides/disposal-service-life-charlotte/">Service life and housing age</a></li>'
     '<li><a href="%(r)sguides/household-size-and-disposal-load/">Household size and disposal load</a></li>'
     '<li><a href="%(r)sguides/townhome-drain-runs/">Townhomes and drain runs</a></li></ul></div>'
     '<div><p class="gl">Site</p><ul>'
     '<li><a href="%(r)sabout/">About</a></li>'
     '<li><a href="%(r)sprivacy/">Privacy</a></li>'
     '<li><a href="%(r)sterms/">Terms</a></li>'
     '<li><a href="%(r)sllms.txt">llms.txt</a></li></ul></div>'
     '</div>'
     '<div class="foot-note">'
     '<p><strong>%(pub)s</strong> is a referral service. We are not a plumbing or repair company, '
     'we do not carry out the work, and we employ no technicians. Calls are routed to independent '
     'local providers, each of whom sets their own terms, availability and pricing.</p>'
     '<p>Call %(ph)s. %(em)s</p>'
     '<p>&copy; 2026 %(pub)s. All figures on this site are %(acs)s estimates, checked %(dt)s.</p>'
     '</div></div></footer>'
     % {"s": s, "a": a, "r": r, "n": n_areas, "pub": esc(PUBLISHER),
        "ph": esc(PHONE_DISPLAY), "em": email_line, "acs": ACS_RELEASE, "dt": CHECKED_DATE})

def sticky():
    return ('<div class="sticky">%s<a class="btn btn-2" href="#faq">Common questions</a></div>'
            % call_btn())

def totop():
    return '<a class="totop" href="#top" aria-label="Back to top">%s</a>' % ICON_TOP

def crumbs(r, trail):
    """trail: list of (href_or_None, label); last has href None."""
    out = []
    for href, label in trail:
        if href is None:
            out.append("<li>%s</li>" % esc(label))
        else:
            out.append('<li><a href="%s%s">%s</a></li>' % (r, href, esc(label)))
    return '<ol class="crumb">%s</ol>' % "".join(out)

def ld(obj):
    return ('<script type="application/ld+json">%s<' + '/script>') % json.dumps(obj, separators=(",", ":"))

def organization():
    return {"@type": "Organization", "@id": BASE + "/#org", "name": PUBLISHER, "url": BASE + "/",
            "telephone": PHONE_DISPLAY, "areaServed": {"@type": "AdministrativeArea",
            "name": "Charlotte metropolitan area, North Carolina"},
            "description": ("Referral service connecting households in the Charlotte, NC area with "
                            "independent local providers for garbage disposal repair and replacement.")}

def breadcrumbs(trail_abs):
    return {"@type": "BreadcrumbList", "itemListElement":
            [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
             for i, (u, n) in enumerate(trail_abs)]}

def faqpage(pairs):
    return {"@type": "FAQPage", "mainEntity":
            [{"@type": "Question", "name": q,
              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}

def page(depth, title, desc, canon, body, schema_nodes, services, area_bands, nearest, n_areas,
         extra_head=""):
    r = rel(depth)
    graph = {"@context": "https://schema.org", "@graph": schema_nodes}
    robots = ("noindex,nofollow" if NOINDEX
              else "index,follow,max-snippet:-1,max-image-preview:large")
    # Search-console ownership. Omitted from staging builds, which are not
    # the verified host and must not claim to be.
    verify = "" if NOINDEX else (
        '<meta name="google-site-verification" content="%s">'
        '<meta name="msvalidate.01" content="%s">' % (attr(GSC_META), attr(BING_TOKEN)))
    return (
     '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
     '<meta name="viewport" content="width=device-width,initial-scale=1">'
     '<title>%(title)s</title>'
     '<meta name="description" content="%(desc)s">'
     '<link rel="canonical" href="%(canon)s">'
     '<meta property="og:title" content="%(title)s"><meta property="og:description" content="%(desc)s">'
     '<meta property="og:type" content="website"><meta property="og:url" content="%(canon)s">'
     '<meta name="robots" content="%(robots)s">%(verify)s'
     '<link rel="icon" href="%(r)sfavicon.svg" type="image/svg+xml">'
     '<link rel="preconnect" href="https://fonts.googleapis.com">'
     '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
     '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;650;700'
     '&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;display=swap">'
     '<style>%(css)s</style>%(extra)s%(ldj)s</head><body>'
     '<a class="skip" href="#main">Skip to content</a>'
     '%(hdr)s%(drw)s<main id="main">%(body)s</main>%(ftr)s%(stk)s%(top)s'
     '<script>%(js)s<' + '/script></body></html>'
    ) % {"title": attr(title), "desc": attr(desc), "canon": attr(canon), "r": r, "robots": robots,
        "verify": verify,
         "css": CSS, "extra": extra_head, "ldj": ld(graph),
         "hdr": header(r), "drw": drawer(r, services, area_bands),
         "body": body, "ftr": footer(r, services, nearest, n_areas),
         "stk": sticky(), "top": totop(), "js": JS}
