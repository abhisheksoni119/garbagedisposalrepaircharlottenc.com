#!/usr/bin/env python3
"""Builds the garbagedisposalrepaircharlottenc site into ../dist/ (host from HOST-MAP)."""
import json, os, re, shutil, sys
from site_conf import *
from shell import (esc, attr, rel, page, crumbs, organization, breadcrumbs, faqpage,
                   call_btn, second_btn)
from services import SERVICES, BY_SLUG
import anchors as A
import content as C
from content import pick, SALT, mapcard, housing_para, why_lead, area_faqs, sources_block

OUT = os.environ.get("OUTDIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "dist")
AREAS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "areas.json")))

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

for a in AREAS:
    a["slug"] = slugify(a["name"])

# Charlotte itself is the home page, not an area page.
HOME_A = [a for a in AREAS if a["name"] == "Charlotte"][0]
AREA = sorted([a for a in AREAS if a["name"] != "Charlotte"], key=lambda x: x["dist"])
for i, a in enumerate(AREA):
    a["i"] = i

# Distance bands for navigation — above ~12 areas the nav must be banded.
def band_of(a):
    d = a["dist"]
    if d < 11: return "Inside the city, under 11 miles"
    if d < 15: return "First ring, 11 to 15 miles"
    if d < 20: return "Lake Norman and the east, 15 to 20 miles"
    return "Outer ring, 20 miles and beyond"
BAND_ORDER = ["Inside the city, under 11 miles", "First ring, 11 to 15 miles",
              "Lake Norman and the east, 15 to 20 miles", "Outer ring, 20 miles and beyond"]
BANDS = [(b, [a for a in AREA if band_of(a) == b]) for b in BAND_ORDER]
NEAREST = AREA[:12]
ALL_ZIPS = sorted({z for a in AREAS for z in a["zips"]})

def w(path, text):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)

def shell(depth, title, desc, canon, body, nodes, extra_head=""):
    return page(depth, title, desc, canon, body, nodes, SERVICES, BANDS, NEAREST, len(AREA), extra_head)

def faq_block(pairs, heading="Common questions"):
    items = "".join(
        '<details><summary>%s</summary><div class="ans"><p>%s</p></div></details>' % (esc(q), a)
        for q, a in pairs)
    return ('<section class="wrap narrow" id="faq"><h2>%s</h2><div class="faq">%s</div></section>'
            % (esc(heading), items))

def cta_block(r, i, heading, para):
    return ('<section class="wrap narrow"><div class="cta"><h2>%s</h2><p>%s</p>'
            '<p class="inline-links">%s</p><div class="acts">%s%s</div></div></section>'
            % (esc(heading), para, pick(A.CLOSING, i, SALT["closing"]), call_btn(), second_btn(r)))

# ===========================================================================
# HOME
# ===========================================================================
def build_home():
    r, i = "", 0
    a = HOME_A
    svc_cards = "".join(
      '<li class="card"><a class="cl" href="services/%s/"><div class="bd"><h3>%s</h3><p>%s</p></div></a></li>'
      % (s["slug"], esc(s["name"]), esc(s["lede"].split(". ")[0] + "."))
      for s in SERVICES)

    # one in-prose link to every service page, grouped into themed sentences
    mech = [s for s in SERVICES if s["slug"] in ("humming", "jammed")]
    water = [s for s in SERVICES if s["slug"] in ("leaking", "drain-clog", "smells-bad")]
    elec = [s for s in SERVICES if s["slug"] in ("wont-turn-on",)]
    end = [s for s in SERVICES if s["slug"] in ("replacement",)]
    def lk(s, k):
        return C.service_link("", s["slug"], pick(A.SVC_NAME[s["slug"]], k, SALT["home"]))
    prose_links = (
      "<p class=\"inline-links\">Two faults are mechanical and account for most calls: %s, where the motor "
      "is powered and the flywheel will not move, and %s, where something hard is wedged against the ring. "
      "Three involve water going where it should not: %s, %s, and %s. One is electrical — %s — and one is "
      "the end of the road, %s.</p>"
      % (lk(mech[0], 0), lk(mech[1], 1), lk(water[0], 2), lk(water[1], 3), lk(water[2], 4),
         lk(elec[0], 5), lk(end[0], 6)))

    band_html = ""
    for b, rows in BANDS:
        band_html += '<p class="band">%s</p><ul class="chips">%s</ul>' % (
            esc(b), "".join('<li><a href="service-areas/%s/">%s</a></li>' % (x["slug"], esc(x["name"]))
                            for x in rows))

    faqs = [
      ("Do you repair garbage disposals yourselves?",
       "No. This site is a referral service. The number on this page routes to an independent plumbing "
       "or appliance provider working in the Charlotte area. They carry out the work, set their own "
       "availability and quote their own pricing — confirm it on the call."),
      ("What does a garbage disposal repair cost in Charlotte?",
       "Pricing is each provider's own, so there is no figure this site can honestly give you. What "
       "decides it is the fault: a jam that clears with a wrench is a different job from a corroded shell "
       "that has to be swapped. Describe the symptom on the call and ask for a quote before any work starts."),
      ("Which Charlotte ZIP codes are covered?",
       "Twenty-four residential ZIP codes inside Charlotte, plus twenty surrounding towns across "
       "Mecklenburg, Union, Cabarrus, Gaston and Iredell counties — 45 ZIPs in all. The full list is on "
       "the service areas page."),
      ("My disposal hums but will not turn. What should I do first?",
       "Switch it off at the wall immediately. A humming unit is a stalled motor drawing locked-rotor "
       "current, and it will burn out in well under a minute. Then kill the breaker and work the hex "
       "wrench in the socket on the underside before anything else."),
      ("Is a leaking garbage disposal always a replacement?",
       "No — it depends entirely on where it leaks from. The sink flange, the dishwasher branch and the "
       "discharge joint are all repairs. A leak forming at the bottom seam of the body is the shell "
       "corroding through, and there is no seal at that point to renew."),
    ]

    body = (
     '<div class="hero"><div class="wrap narrow hero-in">'
     '<h1>Garbage Disposal Repair in Charlotte, NC</h1>'
     '<p class="lede">A disposal that hums, jams, leaks, blocks the sink, smells or will not start at all '
     '&mdash; six faults and one replacement, and most of them are diagnosed from the symptom before '
     'anyone opens the cabinet. Call to get a quote from a local technician.</p>'
     '<div class="acts">%(call)s<a class="btn btn-2" href="services/">See the seven faults</a></div>'
     '<ul class="facts">'
     '<li><b>45</b>covered ZIP codes across five counties</li>'
     '<li><b>8&ndash;15 yr</b>typical service life of a continuous-feed unit</li>'
     '<li><b>1978&ndash;2010</b>span of median build years across this service area</li>'
     '</ul></div></div>'

     '<section class="wrap narrow prose">'
     '<h2>Garbage disposal repair in Charlotte starts with the symptom</h2>'
     '<p>Almost every disposal fault announces itself clearly enough to be named before a tool comes out. '
     'A hum means the motor has power and the flywheel is held. Silence means it has no power at all. '
     'Water under the cabinet means a joint or a shell, and where it collects tells you which. A sink that '
     'will not drain while the unit runs normally is not a disposal fault at all.</p>'
     '%(links)s'
     '<p>That distinction matters more than it sounds. The single most expensive mistake with a disposal '
     'is leaving the switch on while it hums, because a stalled motor is drawing the highest current it '
     'will ever draw and the windings do not survive it. A ten-minute clearing job becomes a replacement.</p>'
     '</section>'

     '<section class="wrap"><h2>The seven faults, and what separates them</h2>'
     '<ul class="card-grid">%(cards)s</ul></section>'

     '<section class="wrap narrow prose">'
     '<h2>Garbage disposal service across the Charlotte area</h2>'
     '<p>%(housing)s</p>'
     '<p>Charlotte is not one housing market and the kitchens show it. Median build years across the '
     'twenty surrounding areas on this site run from 1978 in Gastonia to 2010 in Waxhaw and Midland, '
     'household sizes from 2.31 people in Belmont to 3.26 in Waxhaw, and detached-housing shares from '
     '40.2%% in Pineville to 98.0%% in Weddington. Those three numbers between them predict which fault '
     'turns up more than anything else does, which is why each area page leads with a different one.</p>'
     '%(bands)s'
     '</section>'

     '%(faq)s'
     '%(cta)s'
     '<section class="wrap narrow">%(src)s</section>'
    ) % {"call": call_btn(), "cards": svc_cards, "links": prose_links,
         "housing": housing_para(a, 0), "bands": band_html,
         "faq": faq_block(faqs),
         "cta": cta_block(r, 0, "Get a quote for your disposal",
            "Describe what the unit is doing &mdash; humming, silent, leaking, or draining slowly &mdash; "
            "and the provider can usually tell you on the call whether it is a clearing job, a joint, or "
            "a replacement."),
         "src": sources_block(a, 0,
            "Coverage is read from the Lead Smart bid-coverage tool at ZIP level and re-checked before "
            "any area is listed.")}

    nodes = [organization(),
             {"@type": "WebPage", "@id": BASE + "/#page", "url": BASE + "/",
              "name": "Garbage Disposal Repair in Charlotte, NC", "isPartOf": {"@id": BASE + "/#org"}},
             {"@type": "Service", "name": "Garbage disposal repair",
              "serviceType": "Garbage disposal repair and replacement",
              "provider": {"@id": BASE + "/#org"},
              "areaServed": [{"@type": "City", "name": "Charlotte, NC"}] +
                            [{"@type": "City", "name": x["name"] + ", NC"} for x in AREA]},
             faqpage(faqs),
             breadcrumbs([(BASE + "/", "Home")])]
    w("index.html", shell(0, "Garbage Disposal Repair in Charlotte, NC | Call for a Quote",
      "Humming, jammed, leaking, blocked, smelly or dead garbage disposal in Charlotte NC. Seven faults "
      "explained and a local technician a phone call away. 45 covered ZIP codes.",
      BASE + "/", body, nodes))

# ===========================================================================
# SERVICE PAGES
# ===========================================================================
def build_services():
    r = "../../"
    for i, s in enumerate(SERVICES):
        others = [x for x in SERVICES if x["slug"] != s["slug"]]
        sib = [others[(i + 1) % len(others)], others[(i + 3) % len(others)]]
        areas_for = [a for a in AREA if a["lead"] == s["slug"]] or AREA[:2]
        a1, a2 = areas_for[0], (areas_for[1] if len(areas_for) > 1 else AREA[0])

        why = "".join("<li><strong>%s.</strong> %s</li>" % (esc(t), esc(b)) for t, b in s["why"])
        signs = "".join("<li>%s</li>" % esc(x) for x in s["signs"])
        work = "".join("<li>%s</li>" % esc(x) for x in s["work"])
        dec = "".join("<li><strong>%s.</strong> %s</li>" % (esc(t), esc(b)) for t, b in s["decides"])
        nums = "".join("<li>%s</li>" % esc(x) for x in s["numbers"])
        vars_h2 = "<h3>%s</h3><p>%s</p>" % (esc(s["vh3"]), esc(s["vbody"]))

        sibs = pick(A.SVC_SIBLING, i, SALT["sibling"]).format(
            n1=C.service_link(r, sib[0]["slug"], pick(A.SVC_NAME[sib[0]["slug"]], i, SALT["sibling"])),
            n2=C.service_link(r, sib[1]["slug"], pick(A.SVC_NAME[sib[1]["slug"]], i + 2, SALT["sibling"])))
        to_areas = pick(A.SVC_TO_AREAS, i, SALT["svcarea"]).format(
            a1=C.area_link(r, a1["slug"], a1["name"]), a2=C.area_link(r, a2["slug"], a2["name"]),
            city='<a href="%sindex.html">Charlotte</a>' % r)

        variants_para = ""
        if len(s["variants"]) > 1:
            variants_para = ("<p>The same fault is searched for as %s. They are one problem, and this "
                             "page covers all of them.</p>"
                             % esc(", ".join(v.lower() for v in s["variants"])))

        body = (
         '<div class="wrap narrow">%(crumbs)s</div>'
         '<div class="hero"><div class="wrap narrow hero-in">'
         '<h1>%(h1)s</h1><p class="lede">%(lede)s</p>'
         '<div class="acts">%(call)s<a class="btn btn-2" href="%(r)sservice-areas/">Where we cover</a></div>'
         '<ul class="facts">%(nums)s</ul></div></div>'

         '<section class="wrap narrow prose">'
         '<h2>%(name)s &mdash; why it happens</h2>'
         '<ul>%(why)s</ul>%(variants)s'
         '<h2>%(name)s &mdash; the signs</h2><ul>%(signs)s</ul>'
         '<h2>%(name)s &mdash; what the work involves</h2><ol>%(work)s</ol>'
         '<p class="inline-links">%(sibs)s</p>'
         '%(vars_h2)s'
         '<h2>%(name)s &mdash; what decides the job</h2><ul>%(dec)s</ul>'
         '<h2>%(name)s &mdash; what happens if you leave it</h2><p>%(ignore)s</p>'
         '<p class="inline-links">%(to_areas)s %(home)s</p>'
         '</section>'
         '%(faq)s%(cta)s'
        ) % {"crumbs": crumbs(r, [("index.html", "Home"), ("services/", "Faults &amp; services"),
                                  (None, s["short"].title())]),
             "h1": esc(s["title"]), "lede": esc(s["lede"]), "call": call_btn(), "r": r,
             "nums": nums, "name": esc(s["name"]), "why": why, "signs": signs, "work": work,
             "dec": dec, "ignore": esc(s["ignore"]), "sibs": sibs, "to_areas": to_areas,
             "variants": variants_para, "vars_h2": vars_h2,
             "home": pick(A.HOME_SENT, i, SALT["home"]).format(
                 city='<a href="%sindex.html">Charlotte</a>' % r),
             "faq": faq_block(s["faq"]),
             "cta": cta_block(r, i, "Talk it through before anything comes apart",
               "Describe the symptom and a local technician can usually place the fault on the call.")}

        url = BASE + "/services/" + s["slug"] + "/"
        nodes = [organization(),
                 {"@type": "WebPage", "@id": url + "#page", "url": url, "name": s["title"],
                  "isPartOf": {"@id": BASE + "/#org"}},
                 {"@type": "Service", "name": s["name"], "serviceType": s["name"],
                  "provider": {"@id": BASE + "/#org"},
                  "areaServed": {"@type": "City", "name": "Charlotte, NC"}},
                 faqpage(s["faq"]),
                 breadcrumbs([(BASE + "/", "Home"), (BASE + "/services/", "Faults & services"),
                              (url, s["name"])])]
        w("services/%s/index.html" % s["slug"],
          shell(2, s["title"][:60] if len(s["title"]) > 60 else s["title"], s["meta"], url, body, nodes))

def build_services_hub():
    r = "../"
    cards = "".join(
      '<li class="card"><a class="cl" href="%s/"><div class="bd"><h3>%s</h3><p>%s</p></div></a></li>'
      % (s["slug"], esc(s["name"]), esc(s["lede"].split(". ")[0] + "."))
      for s in SERVICES)
    rows = "".join(
      "<tr><td><a href=\"%s/\">%s</a></td><td>%s</td><td>%s</td></tr>"
      % (s["slug"], esc(s["name"]), esc(s["signs"][0]),
         esc("repair" if s["slug"] != "replacement" else "replace"))
      for s in SERVICES)
    body = (
     '<div class="wrap narrow">%(cr)s</div>'
     '<div class="hero"><div class="wrap narrow hero-in">'
     '<h1>Garbage Disposal Faults and Services in Charlotte</h1>'
     '<p class="lede">Seven pages, one per fault. Each starts from what the unit is actually doing, '
     'because the symptom narrows it faster than anything else.</p>'
     '<div class="acts">%(call)s</div></div></div>'
     '<section class="wrap"><h2>Every fault on its own page</h2>'
     '<ul class="card-grid">%(cards)s</ul></section>'
     '<section class="wrap narrow prose">'
     '<h2>Garbage disposal symptoms at a glance</h2>'
     '<div class="tw"><table><thead><tr><th>Fault</th><th>First sign</th><th>Usual outcome</th></tr></thead>'
     '<tbody>%(rows)s</tbody></table></div>'
     '<p class="inline-links">If none of them quite matches, the %(home)s page works through the set in '
     'order and explains what separates them.</p></section>%(cta)s'
    ) % {"cr": crumbs(r, [("index.html", "Home"), (None, "Faults & services")]),
         "call": call_btn(), "cards": cards, "rows": rows,
         "home": '<a href="%sindex.html">Charlotte overview</a>' % r,
         "cta": cta_block(r, 3, "Not sure which one it is?",
                "Describe the sound, the water and whether anything moves, and it narrows quickly.")}
    url = BASE + "/services/"
    nodes = [organization(),
             {"@type": "CollectionPage", "@id": url + "#page", "url": url,
              "name": "Garbage disposal faults and services in Charlotte"},
             breadcrumbs([(BASE + "/", "Home"), (url, "Faults & services")])]
    w("services/index.html", shell(1, "Garbage Disposal Faults & Services | Charlotte NC",
      "Seven garbage disposal faults explained for Charlotte NC households: humming, jammed, leaking, "
      "blocked drain, odour, dead unit and replacement.", url, body, nodes))

# ===========================================================================
# AREA PAGES
# ===========================================================================
def build_areas():
    r = "../../"
    for i, a in enumerate(AREA):
        lead = BY_SLUG[a["lead"]]
        o = C.svc_order(a)
        s2, s3 = BY_SLUG[o[1]], BY_SLUG[o[2]]
        nb = [x for x in AREA if x is not a]
        nb.sort(key=lambda x: abs(x["dist"] - a["dist"]))
        n1, n2 = nb[0], nb[1]

        zl = a["zips"]
        zips_txt = zl[0] if len(zl) == 1 else (", ".join(zl[:-1]) + " and " + zl[-1])
        alt = [x for x in a["acceptable"] if x.lower() != a["name"].lower()][:4]
        scope = ""
        if alt:
            scope = ("<p>Serving %s and the %s names that share its ZIP codes &mdash; %s.</p>"
                     % (esc(a["name"]), esc(a["county"]) + " County",
                        esc(", ".join(x.title() for x in alt))))
        else:
            scope = "<p>Serving %s and the rest of %s County.</p>" % (esc(a["name"]), esc(a["county"]))

        lead_sent = pick(A.LEAD_DESC, i, SALT["lead"]).format(
            d=C.service_link(r, lead["slug"], pick(A.SVC_DESC[lead["slug"]], i, SALT["lead"])))
        second_sent = pick(A.SECOND_NAME, i, SALT["second"]).format(
            n1=C.service_link(r, s2["slug"], pick(A.SVC_NAME[s2["slug"]], i, SALT["second"])),
            n2=C.service_link(r, s3["slug"], pick(A.SVC_NAME[s3["slug"]], i + 1, SALT["second"])),
            t=esc(a["name"]))
        home_sent = pick(A.HOME_SENT, i, SALT["home"]).format(
            city='<a href="%sindex.html">Charlotte</a>' % r)
        near_sent = pick(A.AREA_TO_AREA, i, SALT["areaarea"]).format(
            a1=C.area_link(r, n1["slug"], n1["name"]), a2=C.area_link(r, n2["slug"], n2["name"]))

        svc_chips = "".join('<li><a href="%sservices/%s/">%s</a></li>' % (r, s["slug"], esc(s["name"]))
                            for s in SERVICES)
        faqs = area_faqs(a, i)

        body = (
         '<div class="wrap narrow">%(cr)s</div>'
         '<div class="hero"><div class="wrap narrow hero-in">'
         '<h1>Garbage Disposal Repair in %(nm)s, NC</h1>'
         '%(scope)s'
         '<p class="lede">%(lede)s</p>'
         '<div class="acts">%(call)s<a class="btn btn-2" href="%(r)sservices/">All seven faults</a></div>'
         '<ul class="facts">'
         '<li><b>%(med)d</b>median year built</li>'
         '<li><b>%(hh).2f</b>people per household</li>'
         '<li><b>%(dist).1f mi</b>from uptown Charlotte</li>'
         '</ul></div></div>'

         '<section class="wrap narrow prose">'
         '<h2>Garbage disposal repair in %(nm)s</h2>'
         '<p>%(housing)s</p>'
         '<p>%(extra)s</p>'
         '<p>%(depth1)s</p>'
         '<h2>%(leadname)s in %(nm)s</h2>'
         '<p>%(whylead)s</p>'
         '<p class="inline-links">%(lead_sent)s %(second_sent)s</p>'
         '<p class="inline-links">%(runner)s</p>'
         '<p>%(depth2)s</p>'
         '<p class="inline-links">%(home_sent)s %(near_sent)s</p>'
         '<h2>ZIP codes covered in %(nm)s</h2>'
         '<p>%(zips)s</p>'
         '<ul class="chips">%(chips)s</ul>'
         '</section>'

         '<section class="wrap"><ul class="card-grid"><li class="card">%(map)s'
         '<div class="bd"><h3>%(nm)s at a glance</h3><p class="area-note">%(detline)s</p></div></li>'
         '<li class="card"><div class="bd"><h3>Housing age</h3><p>%(eraline)s</p></div></li>'
         '<li class="card"><div class="bd"><h3>Who authorises the repair</h3><p>%(ownline)s</p></div></li>'
         '</ul></section>'

         '%(faq)s%(cta)s'
         '<section class="wrap narrow">%(src)s</section>'
        ) % {"cr": crumbs(r, [("index.html", "Home"), ("service-areas/", "Service areas"),
                              (None, a["name"])]),
             "nm": esc(a["name"]), "scope": scope, "call": call_btn(), "r": r,
             "lede": pick(A.AREA_LEDE, i, SALT["lede"]).format(t=esc(a["name"])),
             "med": a["medyear"], "hh": a["avghh"], "dist": a["dist"],
             "housing": housing_para(a, i), "extra": C.area_extra(a, i, AREA),
             "depth1": C.area_depth(a, i, AREA)[0], "depth2": C.area_depth(a, i, AREA)[1],
             "runner": C.runner_up(a, i, r, SERVICES), "leadname": esc(lead["name"]),
             "whylead": why_lead(a), "lead_sent": lead_sent, "second_sent": second_sent,
             "home_sent": home_sent, "near_sent": near_sent,
             "zips": pick(A.AREA_ZIPS, i, SALT["zips"]).format(z=esc(zips_txt)), "chips": svc_chips, "map": mapcard(a, i),
             "detline": esc("%.1f%% of the housing here is detached; %s County."
                            % (a["detpct"], a["county"])),
             "eraline": esc("Median build year %d. %.0f%% of homes predate 1980 and %.0f%% date from "
                            "2010 or later." % (a["medyear"], a["pre80"], a["new2010"])),
             "ownline": esc("%.2f people per household against a %.2f to %.2f range across this "
                            "service area." % (a["avghh"], 2.31, 3.26)),
             "faq": faq_block(faqs, "Questions about %s" % a["name"]),
             "cta": cta_block(r, i, "Get a quote in %s" % a["name"],
                "Say which ZIP you are in and what the unit is doing, and the provider can place the "
                "fault before anyone opens the cabinet."),
             "src": sources_block(a, i)}

        url = BASE + "/service-areas/" + a["slug"] + "/"
        nodes = [organization(),
                 {"@type": "WebPage", "@id": url + "#page", "url": url,
                  "name": "Garbage Disposal Repair in %s, NC" % a["name"]},
                 {"@type": "Service", "name": "Garbage disposal repair in %s, NC" % a["name"],
                  "serviceType": "Garbage disposal repair",
                  "provider": {"@id": BASE + "/#org"},
                  "areaServed": {"@type": "City", "name": "%s, NC" % a["name"]}},
                 faqpage(faqs),
                 breadcrumbs([(BASE + "/", "Home"), (BASE + "/service-areas/", "Service areas"),
                              (url, a["name"])])]
        title = "Garbage Disposal Repair in %s, NC" % a["name"]
        w("service-areas/%s/index.html" % a["slug"], shell(2, title,
          ("Garbage disposal repair in %s, NC. Median build year %d, %.2f people per household, "
           "%.1f miles from uptown Charlotte. Call for a quote."
           % (a["name"], a["medyear"], a["avghh"], a["dist"])), url, body, nodes))

def build_areas_hub():
    r = "../"
    sec = ""
    for b, rows in BANDS:
        cards = "".join(
          '<li class="card"><a class="cl" href="%s/">%s<div class="bd"><h3>%s</h3>'
          '<p>Median build year %d &middot; %.2f people per household &middot; %.1f mi</p>'
          '</div></a></li>' % (x["slug"], mapcard(x, x["i"]), esc(x["name"]), x["medyear"],
                               x["avghh"], x["dist"])
          for x in rows[:6])
        rest = rows[6:]
        chips = ('<ul class="chips">%s</ul>' %
                 "".join('<li><a href="%s/">%s</a></li>' % (x["slug"], esc(x["name"])) for x in rest)
                 ) if rest else ""
        sec += '<section class="wrap"><h2>%s</h2><ul class="card-grid">%s</ul>%s</section>' % (
               esc(b), cards, chips)
    rows_tbl = "".join(
      "<tr><td><a href=\"%s/\">%s</a></td><td>%s</td><td>%d</td><td>%.2f</td><td>%.1f%%</td><td>%.1f</td></tr>"
      % (x["slug"], esc(x["name"]), esc(x["county"]), x["medyear"], x["avghh"], x["detpct"], x["dist"])
      for x in AREA)
    body = (
     '<div class="wrap narrow">%(cr)s</div>'
     '<div class="hero"><div class="wrap narrow hero-in">'
     '<h1>Garbage Disposal Service Areas Around Charlotte</h1>'
     '<p class="lede">Twenty areas across five counties, plus Charlotte itself &mdash; 45 ZIP codes in all. '
     'Each page leads with the fault that area\'s own housing data points at.</p>'
     '<div class="acts">%(call)s</div></div></div>'
     '%(sec)s'
     '<section class="wrap narrow prose"><h2>Service areas compared</h2>'
     '<p>The three columns that move most between these areas are build year, household size and the '
     'detached-housing share. Between them they explain why the commonest fault is not the same in '
     'Gastonia as it is in Waxhaw.</p>'
     '<div class="tw"><table><thead><tr><th>Area</th><th>County</th><th>Median built</th>'
     '<th>People/home</th><th>Detached</th><th>Miles</th></tr></thead><tbody>%(rows)s</tbody></table></div>'
     '<p class="inline-links">Charlotte itself is covered on the %(home)s page.</p></section>%(cta)s'
    ) % {"cr": crumbs(r, [("index.html", "Home"), (None, "Service areas")]),
         "call": call_btn(), "sec": sec, "rows": rows_tbl,
         "home": '<a href="%sindex.html">main Charlotte</a>' % r,
         "cta": cta_block(r, 5, "Covered where you are?",
                "Give the ZIP on the call and the provider will confirm it straight away.")}
    url = BASE + "/service-areas/"
    nodes = [organization(),
             {"@type": "CollectionPage", "@id": url + "#page", "url": url,
              "name": "Garbage disposal service areas around Charlotte, NC"},
             breadcrumbs([(BASE + "/", "Home"), (url, "Service areas")])]
    w("service-areas/index.html", shell(1, "Service Areas | Garbage Disposal Repair Charlotte NC",
      "Twenty areas across Mecklenburg, Union, Cabarrus, Gaston and Iredell counties, 45 covered ZIP "
      "codes, each with its own housing data.", url, body, nodes))

# ===========================================================================
# GUIDES — each on a real public dataset that varies by location (Phase 2)
# ===========================================================================
def guide_table(cols, rows):
    th = "".join("<th>%s</th>" % esc(c) for c in cols)
    tr = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)
    return ('<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (th, tr))

GUIDES = [
 {"slug": "disposal-service-life-charlotte",
  "title": "Garbage Disposal Service Life and Housing Age Across the Charlotte Area",
  "tt": "Disposal Service Life and Housing Age | Charlotte NC",
  "meta": "A continuous-feed disposal lasts 8 to 15 years. Median build years across 20 Charlotte-area "
          "communities run from 1978 to 2010 — here is what that implies and what it does not.",
  "link": ["replacement", "leaking"]},
 {"slug": "household-size-and-disposal-load",
  "title": "Household Size and Disposal Load Across the Charlotte Area",
  "tt": "Household Size and Disposal Load | Charlotte NC",
  "meta": "Average household size across Charlotte-area communities runs from 2.31 to 3.26 people. "
          "What that changes about jams, clogs and odour — and what it does not.",
  "link": ["jammed", "smells-bad"]},
 {"slug": "townhome-drain-runs",
  "title": "Townhomes, Condos and Why Kitchen Drains Block More Often",
  "tt": "Townhomes, Condos and Kitchen Drain Blockages | Charlotte",
  "meta": "Detached-housing share across Charlotte-area communities runs from 40.2% to 98.0%. Attached "
          "homes run longer, flatter branch lines, and that changes how often a kitchen drain blocks.",
  "link": ["drain-clog", "leaking"]},
]

def build_guides():
    r = "../../"
    by_age = sorted(AREA, key=lambda x: x["medyear"])
    by_hh = sorted(AREA, key=lambda x: -x["avghh"])
    by_det = sorted(AREA, key=lambda x: x["detpct"])

    bodies = {}

    # --- Guide 1: service life vs housing age ---
    rows = [[ '<a href="%sservice-areas/%s/">%s</a>' % (r, x["slug"], esc(x["name"])),
              str(x["medyear"]), "%.0f%%" % x["pre80"], "%.0f%%" % x["new2010"],
              str(2026 - x["medyear"]) ] for x in by_age]
    bodies["disposal-service-life-charlotte"] = (
     '<h2>Garbage disposal service life in plain terms</h2>'
     '<p>A continuous-feed sink disposal runs roughly 8 to 15 years. The failure is rarely dramatic: '
     'bearings dry and the motor begins to bind under load, the grinding ring wears smooth so food no '
     'longer clears cleanly, and the shell thins from the inside because water sits in the chamber '
     'between uses. Those three happen on roughly the same clock, which is why a unit that starts '
     'jamming often starts leaking within a year or two.</p>'
     '<h2>Housing age across the Charlotte area</h2>'
     '<p>Median build year is the closest public proxy for original-fit kitchen equipment that exists. '
     'It is not the age of the disposal — people replace them, remodel kitchens, and buy houses that '
     'have already been through both. What it does tell you is how many times a kitchen has plausibly '
     'turned over since it was built.</p>'
     + guide_table(["Area", "Median built", "Pre-1980", "2010 or later", "Stock age (yr)"], rows) +
     '<p>The spread is the point. Gastonia at 1978 and Waxhaw at 2010 are 32 years apart, which is two '
     'to four disposal lifetimes. A 1978 kitchen that has never been remodelled is on its third or '
     'fourth unit; a 2010 kitchen may still be on its first.</p>'
     '<p class="inline-links">That is the practical background to {L0}, and it is why {L1} clusters in '
     'the older half of this table rather than spreading evenly across it.</p>'
     '<h2>What actually wears out, in order</h2>'
     '<p>Three components age on different clocks, and knowing which one has gone decides whether the '
     'unit is worth keeping.</p>'
     '<ul>'
     '<li><strong>The splash guard</strong> goes first, usually around year five. The rubber hardens, '
     'the flaps stop sealing, and food starts escaping upward during a run. It is a part, not a unit, '
     'and replacing it costs almost nothing.</li>'
     '<li><strong>The grinding ring and impellers</strong> go next, somewhere between years eight and '
     'twelve depending on load. Worn impellers no longer swing cleanly and the ring loses its edge, so '
     'food that used to clear now catches. This is the stage where a unit starts jamming repeatedly, '
     'and it is the stage at which repair stops paying.</li>'
     '<li><strong>The shell</strong> goes last. Water standing in the chamber between uses corrodes the '
     'body from the inside, and when it perforates there is nothing to seal. A bottom leak is almost '
     'always the end.</li>'
     '</ul>'
     '<p>They are not independent. A worn ring means food sits in the chamber longer, which keeps the '
     'shell wet, which brings the corrosion forward. That is why units tend to fail in a cluster of '
     'symptoms within a year or two rather than one clean break.</p>'
     '<h2>Why remodelling muddies the picture</h2>'
     '<p>Median build year is a proxy and it has a known weakness: kitchens get redone. In the older '
     'areas on this list that cuts both ways. A Gastonia house from the 1960s may have had three '
     'kitchens since, each with a new disposal, which makes its effective unit age far younger than the '
     'building suggests. Equally, a 1998 Concord house on its original kitchen has a unit that has '
     'outlived its service life twice over.</p>'
     '<p>The honest reading is that build year sets the <em>range</em> of plausible unit ages, not the '
     'age itself. In the oldest areas the range is wide and the average unit is probably mid-life. In '
     'the newest, the range is narrow and most units really are original.</p>'
     '<h2>What to ask when someone says replace it</h2>'
     '<p>Replacement is the right call often enough that it is worth knowing which answers support it '
     'and which do not. Four questions separate the two.</p>'
     '<ul>'
     '<li><strong>Where is the water coming from?</strong> If the answer is the bottom seam of the body, '
     'replacement is correct and there is nothing to discuss. If it is the sink flange or either side '
     'connection, ask why those cannot be re-made first.</li>'
     '<li><strong>Does the flywheel turn with the wrench?</strong> A plate that frees means the motor is '
     'alive. That does not rule out replacement on a worn ring, but it does rule out the simplest '
     'argument for it.</li>'
     '<li><strong>How many times has this happened?</strong> A first jam is an object. A third in a year '
     'is a worn grinding ring, and clearing it again buys weeks rather than years.</li>'
     '<li><strong>What size is going back in?</strong> If the old unit was undersized for the household, '
     'replacing like for like repeats the mistake at the same labour cost.</li>'
     '</ul>'
     '<p>None of those is a challenge to the technician. They are the questions that let the two of you '
     'arrive at the same answer, and a provider who can answer them quickly is usually one who has '
     'already looked.</p>'
     '<h2>What this does not show</h2>'
     '<p>It does not show when any individual disposal was fitted, whether a kitchen has been remodelled, '
     'or how hard a particular household runs its unit. A 1985 house with a 2022 kitchen has a new '
     'disposal, and the table cannot see that. Treat it as a pattern across thousands of homes, not as '
     'a prediction about one. ACS figures are five-year estimates and carry margins of error that widen '
     'on the smaller places in the table, Midland and Weddington in particular.</p>')

    # --- Guide 2: household size ---
    rows = [[ '<a href="%sservice-areas/%s/">%s</a>' % (r, x["slug"], esc(x["name"])),
              "%.2f" % x["avghh"], esc(x["county"]), "%.0f%%" % x["detpct"] ] for x in by_hh]
    bodies["household-size-and-disposal-load"] = (
     '<h2>Household size is the load figure</h2>'
     '<p>Disposals are not sized by house. They are sized by how much food goes through them, and the '
     'best public proxy for that is average household size. A 1/3 horsepower builder unit that copes '
     'easily with two people is the same unit under a sink feeding five.</p>'
     '<h2>Average household size across the Charlotte area</h2>'
     + guide_table(["Area", "People per household", "County", "Detached"], rows) +
     '<p>The range runs from 2.31 in Belmont to 3.26 in Waxhaw &mdash; a difference of about 41%. That '
     'is not a marginal variation in load; it is roughly half as much food again through the same '
     'grinding chamber, every day, for years.</p>'
     '<p class="inline-links">Which is why {L0} turns up disproportionately at the top of this table. '
     'At the other end the problem inverts: a unit that runs twice a week never flushes itself, and {L1} '
     'is the result.</p>'
     '<h2>Horsepower, and why the builder\'s choice is usually wrong</h2>'
     '<p>Disposals come in four common sizes, and the gap between them is larger than the numbers '
     'suggest.</p>'
     '<ul>'
     '<li><strong>1/3 hp</strong> is the builder fit-out. It is adequate for one or two people who are '
     'careful about what goes in, and it is the unit most commonly found in a new-build kitchen because '
     'it is the cheapest that can be fitted.</li>'
     '<li><strong>1/2 hp</strong> suits two to four people. It is the point at which fibrous waste stops '
     'being a reliable jam.</li>'
     '<li><strong>3/4 hp</strong> suits four or more, grinds finer, and clears the drain line better '
     'because the slurry it produces is less likely to settle.</li>'
     '<li><strong>1 hp</strong> is rarely necessary in a domestic kitchen and is mostly bought for '
     'quietness rather than capacity, since the better insulation tends to come with the larger units.</li>'
     '</ul>'
     '<p>Set that against the table. Seven of the twenty areas here average over 2.7 people per '
     'household, and at the top end Waxhaw and Weddington are above three. A 1/3 hp unit in those '
     'kitchens is undersized from the day it is fitted, and it will show as jams within two or three '
     'years rather than as a motor failure at ten.</p>'
     '<h2>Finer grind, fewer blockages</h2>'
     '<p>There is a second-order effect worth naming. A more powerful unit does not just jam less — it '
     'produces smaller particles, and smaller particles stay in suspension further down the line. An '
     'undersized unit in a large household therefore causes drain problems as well as its own, because '
     'it hands coarse slurry to a pipe that then has to carry it.</p>'
     '<p>That is why household size appears on every area page on this site rather than only here. It '
     'predicts two different faults at once.</p>'
     '<h2>What a large household can change without buying anything</h2>'
     '<p>Capacity is only half of it. The other half is habit, and in the heaviest-loaded areas on this '
     'table the habits matter more than they would in a two-person kitchen.</p>'
     '<ul>'
     '<li><strong>Cold water, always, and keep it running.</strong> Cold keeps fat solid so it leaves as '
     'particles rather than as a liquid that sets further down the line. Hot water does the opposite, '
     'and the difference shows up in the branch rather than in the unit.</li>'
     '<li><strong>Let it run on after the food is gone.</strong> Twenty or thirty seconds of water with '
     'an empty chamber is what carries the slurry clear of the trap arm. Switching off the moment the '
     'noise changes leaves it sitting there.</li>'
     '<li><strong>Feed it in stages.</strong> A full chamber loaded at once is the classic way to jam a '
     'unit that would have coped with the same volume over a minute.</li>'
     '<li><strong>Keep the four worst inputs out.</strong> Grease, fibrous vegetable waste, rice and '
     'pasta, and coffee grounds. Between them they account for most of what a plumber pulls out of a '
     'kitchen line, and none of them is improved by a bigger motor.</li>'
     '</ul>'
     '<p>In a household of three or more that is a meaningful amount of load removed without replacing '
     'anything, and it is the cheapest intervention available.</p>'
     '<h2>What this does not show</h2>'
     '<p>Household size says nothing about what a household actually puts down the sink. A five-person '
     'house that composts and a two-person house that does not may load a disposal identically. The '
     'figure is a population average and it does not describe any individual kitchen. Nor does it say '
     'anything about what size unit is currently fitted, which no public dataset records.</p>')

    # --- Guide 3: drain runs ---
    rows = [[ '<a href="%sservice-areas/%s/">%s</a>' % (r, x["slug"], esc(x["name"])),
              "%.1f%%" % x["detpct"], "%.1f%%" % (100 - x["detpct"]), str(x["medyear"]) ] for x in by_det]
    bodies["townhome-drain-runs"] = (
     '<h2>Why the drain run matters more than the disposal</h2>'
     '<p>A disposal grinds food into slurry and hands it to the drain. Everything after that is the '
     'pipe\'s problem. In a detached house the kitchen branch usually drops quickly into a stack a short '
     'distance away. In a townhome or a stacked condo the same branch often runs flat for several metres '
     'to reach a shared stack, and a flat run loses velocity.</p>'
     '<p>Slow water drops its solids. Grease that would have been carried away in a fast vertical drop '
     'settles on a cold horizontal wall instead, and everything that follows sticks to it. That is the '
     'mechanism behind most recurring kitchen blockages, and it is structural rather than behavioural.</p>'
     '<h2>Detached-housing share across the Charlotte area</h2>'
     + guide_table(["Area", "Detached", "Attached or multi-unit", "Median built"], rows) +
     '<p>Pineville at 40.2% detached and Weddington at 98.0% are close to opposite ends of what this '
     'metro contains. The same unit, the same household and the same habits will produce different '
     'blockage rates between them.</p>'
     '<p class="inline-links">That is the background to {L0}, and it is also why {L1} is worth checking '
     'early in attached housing &mdash; standing water in a slow branch keeps the chamber wet between '
     'uses.</p>'
     '<h2>The quarter-inch rule</h2>'
     '<p>Residential drain lines are normally laid at a quarter of an inch of fall per foot of run. That '
     'is not arbitrary: too little and the water does not move, too much and the water outruns the '
     'solids and leaves them behind. Both failures look identical from the sink.</p>'
     '<p>A short branch in a detached house forgives a lot of error because the run is over in a few '
     'feet. A ten or fifteen foot horizontal run to a shared stack does not — a sixteenth of an inch of '
     'settlement per foot across that distance is the difference between a line that clears itself and '
     'one that silts up over a year or two.</p>'
     '<h2>Why it shows up as a recurring problem</h2>'
     '<p>This is the part that frustrates people. A long flat branch that has been cleared will block '
     'again, because clearing removes the blockage and not the geometry that caused it. The pattern to '
     'watch for is a blockage that returns on a roughly predictable cycle — six months, then four, then '
     'three — which says the line is narrowing faster each time as the residue left behind gives the '
     'next lot something to grip.</p>'
     '<p>Where that is happening, the useful conversation is not about the disposal at all. It is about '
     'whether the branch can be re-laid, and about what goes down the sink in the meantime, because '
     'grease is the one input that turns a marginal run into a blocked one.</p>'
     '<h2>Telling a branch problem from a trap problem</h2>'
     '<p>Both present as a sink that will not drain, and the difference decides whether this is a '
     'twenty-minute job or a cable job. Three tests separate them, and all three can be done before '
     'anyone is called.</p>'
     '<ul>'
     '<li><strong>Does the other bowl gurgle?</strong> Air being pulled through the second bowl while '
     'the first drains means the restriction is past the point where the two join, which puts it in the '
     'branch rather than in either trap.</li>'
     '<li><strong>Does the dishwasher back up into the sink?</strong> A dishwasher pump will push water '
     'past a partly blocked trap. If it is backing up, the restriction is downstream of where the '
     'dishwasher hose joins, which again means the branch.</li>'
     '<li><strong>How fast does it clear once it starts?</strong> A trap blockage tends to be binary — '
     'nothing, then everything, once it shifts. A silted branch drains slowly and steadily, and it does '
     'the same thing the next day.</li>'
     '</ul>'
     '<p>Two of the three pointing at the branch is worth saying on the call, because it changes what '
     'the provider brings with them.</p>'
     '<h2>What this does not show</h2>'
     '<p>The census counts the structure, not the plumbing inside it. Plenty of townhomes have short, '
     'well-fallen branches and plenty of detached houses have long ones, particularly where a kitchen '
     'has been moved during a remodel. This explains a tendency across an area, not a given address. '
     'Nor does the detached share distinguish a two-storey townhome from a stacked condo, which have '
     'quite different drainage arrangements.</p>')

    for gi, g in enumerate(GUIDES):
        s0, s1 = BY_SLUG[g["link"][0]], BY_SLUG[g["link"][1]]
        txt = bodies[g["slug"]].format(
            L0=C.service_link(r, s0["slug"], pick(A.SVC_DESC[s0["slug"]], gi, SALT["guide"])),
            L1=C.service_link(r, s1["slug"], pick(A.SVC_NAME[s1["slug"]], gi + 2, SALT["guide"])))
        body = (
         '<div class="wrap narrow">%(cr)s</div>'
         '<div class="hero"><div class="wrap narrow hero-in"><h1>%(t)s</h1>'
         '<p class="lede">%(m)s</p><div class="acts">%(call)s</div></div></div>'
         '<section class="wrap narrow prose">%(txt)s'
         '<p class="inline-links">%(home)s</p></section>'
         '%(cta)s<section class="wrap narrow">%(src)s</section>'
        ) % {"cr": crumbs(r, [("index.html", "Home"), ("guides/", "Guides"), (None, g["title"][:28] + "…")]),
             "t": esc(g["title"]), "m": esc(g["meta"]), "call": call_btn(), "txt": txt,
             "home": pick(A.HOME_SENT, gi, SALT["home"]).format(
                        city='<a href="%sindex.html">Charlotte</a>' % r),
             "cta": cta_block(r, gi + 1, "Working out whether yours is worth repairing?",
                "Describe the symptom on the call and a local technician can usually tell you."),
             "src": sources_block(AREA[gi], gi,
                "The table above is built from the same release for every area, so the columns are "
                "comparable with each other.")}
        url = BASE + "/guides/" + g["slug"] + "/"
        nodes = [organization(),
                 {"@type": "Article", "headline": g["title"], "url": url,
                  "publisher": {"@id": BASE + "/#org"}, "dateModified": "2026-12-14",
                  "isAccessibleForFree": True},
                 breadcrumbs([(BASE + "/", "Home"), (BASE + "/guides/", "Guides"), (url, g["title"])])]
        w("guides/%s/index.html" % g["slug"], shell(2, g.get("tt", g["title"]), g["meta"], url, body, nodes))

def build_guides_hub():
    r = "../"
    cards = "".join(
      '<li class="card"><a class="cl" href="%s/"><div class="bd"><h3>%s</h3><p>%s</p></div></a></li>'
      % (g["slug"], esc(g["title"]), esc(g["meta"])) for g in GUIDES)
    body = (
     '<div class="wrap narrow">%(cr)s</div>'
     '<div class="hero"><div class="wrap narrow hero-in"><h1>Guides to the local housing data</h1>'
     '<p class="lede">Three pieces built on public housing data for the Charlotte area, each with its '
     'sources and its limits stated.</p><div class="acts">%(call)s</div></div></div>'
     '<section class="wrap"><h2>Three guides on local housing data</h2>'
     '<ul class="card-grid">%(c)s</ul></section>'
    ) % {"cr": crumbs(r, [("index.html", "Home"), (None, "Guides")]), "call": call_btn(), "c": cards}
    url = BASE + "/guides/"
    nodes = [organization(), {"@type": "CollectionPage", "url": url, "name": "Guides"},
             breadcrumbs([(BASE + "/", "Home"), (url, "Guides")])]
    w("guides/index.html", shell(1, "Guides | Garbage Disposal Repair Charlotte NC",
      "Housing age, household size and drain runs across the Charlotte area, and what each one changes "
      "about garbage disposals.", url, body, nodes))

# ===========================================================================
# LEGAL / ABOUT / 404
# ===========================================================================
def build_static():
    r = "../"
    about = (
     '<div class="wrap narrow">%(cr)s</div>'
     '<div class="hero"><div class="wrap narrow hero-in"><h1>About this site</h1>'
     '<p class="lede">What this site is, what it is not, and how the call works.</p></div></div>'
     '<section class="wrap narrow prose">'
     '<h2>This is a referral service</h2>'
     '<p><strong>%(pub)s is a referral service, not a repair company.</strong> We do not carry out '
     'plumbing or appliance work, we employ no technicians, and we hold no licence to do the work '
     'ourselves. When you call the number on this site you are connected to an independent provider '
     'operating in the Charlotte area. They do the work, they set their own availability, and the '
     'pricing is theirs &mdash; confirm it with them on the call.</p>'
     '<h2>Why there are no prices on this site</h2>'
     '<p>Because we would be making them up. We do not set, control or see what any provider charges, '
     'so any figure here would be a guess dressed as information. What this site does instead is explain '
     'what decides the job &mdash; the fault, the mount type, the age of the unit, where a leak forms '
     '&mdash; so that the conversation you have about price is an informed one.</p>'
     '<h2>Why there are no reviews, photos of staff, or years in business</h2>'
     '<p>Same reason. There is no crew to photograph and no history to cite, so inventing either would '
     'be dishonest. Every number on this site is a public figure with its source named, and every page '
     'that uses housing data says where it came from and what it does not prove.</p>'
     '<h2>Check the provider yourself</h2>'
     '<p>This is worth doing whoever you call, and it costs nothing:</p>'
     '<ul>'
     '<li>Ask for the licence number and check it against the '
     '<a href="https://www.nclicensing.org/" rel="nofollow noopener">North Carolina State Board of '
     'Examiners of Plumbing, Heating and Fire Sprinkler Contractors</a>.</li>'
     '<li>Ask for a certificate of insurance, not a verbal assurance.</li>'
     '<li>Get the quote in writing before work starts, including what happens if the fault turns out to '
     'be something else once the cabinet is open.</li>'
     '<li>Ask whether the quoted figure covers the unit, the labour, or both.</li>'
     '</ul>'
     '<h2>Contact</h2>'
     '<p>Call %(ph)s. %(em)s</p>'
     '</section>'
    ) % {"cr": crumbs(r, [("index.html", "Home"), (None, "About")]), "pub": esc(PUBLISHER),
         "ph": esc(PHONE_DISPLAY),
         "em": ('Email <a href="mailto:%s">%s</a>.' % (EMAIL, EMAIL)) if EMAIL_LIVE
               else "Email is not monitored; the phone is the way to reach a provider."}
    url = BASE + "/about/"
    w("about/index.html", shell(1, "About | Garbage Disposal Repair Charlotte NC",
      "This site is a referral service for garbage disposal work in the Charlotte NC area. What that "
      "means, why there are no prices, and how to check a provider.", url, about,
      [organization(), {"@type": "AboutPage", "url": url, "name": "About"},
       breadcrumbs([(BASE + "/", "Home"), (url, "About")])]))

    priv = (
     '<div class="wrap narrow">%(cr)s</div>'
     '<div class="hero"><div class="wrap narrow hero-in"><h1>Privacy notice</h1>'
     '<p class="lede">What this site collects, which is very little.</p></div></div>'
     '<section class="wrap narrow prose">'
     '<h2>There are no forms on this site</h2>'
     '<p>This site contains no contact form, no newsletter signup and no account system. We do not ask '
     'for your name, address or email, and there is nowhere on the site to give them to us.</p>'
     '<h2>Calls</h2>'
     '<p>The telephone number on this site is a tracking number. When you call it, the connection is '
     'routed to an independent provider and the call may be recorded or logged by the routing service '
     'for quality and billing purposes. That is standard for routed business lines. The provider you '
     'speak to will take whatever details they need to attend, and from that point their own privacy '
     'practices apply, not ours.</p>'
     '<h2>Analytics</h2>'
     '<p>Standard web analytics may record which pages are viewed, roughly where in the world the visit '
     'came from, and which site referred you. This is aggregate traffic measurement. It is not used to '
     'identify individual visitors and it is not sold.</p>'
     '<h2>Cookies</h2>'
     '<p>This site sets no advertising or tracking cookies of its own.</p>'
     '<h2>Third parties</h2>'
     '<p>Web fonts are loaded from Google Fonts, which means your browser makes a request to Google\'s '
     'servers when a page loads. Links to outside sites, such as Census Reporter or the state licensing '
     'board, are marked and take you off this site.</p>'
     '<h2>Contact</h2><p>Call %(ph)s.</p></section>'
    ) % {"cr": crumbs(r, [("index.html", "Home"), (None, "Privacy")]), "ph": esc(PHONE_DISPLAY)}
    url = BASE + "/privacy/"
    w("privacy/index.html", shell(1, "Privacy | Garbage Disposal Repair Charlotte NC",
      "What this site collects: no forms, no advertising cookies, standard aggregate analytics, and a "
      "routed telephone line.", url, priv,
      [organization(), {"@type": "WebPage", "url": url, "name": "Privacy"},
       breadcrumbs([(BASE + "/", "Home"), (url, "Privacy")])]))

    terms = (
     '<div class="wrap narrow">%(cr)s</div>'
     '<div class="hero"><div class="wrap narrow hero-in"><h1>Terms of use</h1>'
     '<p class="lede">The terms on which this site is published.</p></div></div>'
     '<section class="wrap narrow prose">'
     '<h2>What this site is</h2>'
     '<p>%(pub)s publishes information about garbage disposal faults and connects callers with '
     'independent providers in the Charlotte, North Carolina area. We are not a party to any agreement '
     'you reach with a provider, we do not supervise their work, and we do not warrant it.</p>'
     '<h2>No professional advice</h2>'
     '<p>The pages on this site are general information about how domestic waste disposers fail. They '
     'are not an instruction manual for your unit and they are not a substitute for the manufacturer\'s '
     'documentation or a licensed professional\'s judgement. Where a page describes a step you might '
     'take yourself, it assumes the power is isolated at the breaker first.</p>'
     '<h2>Housing data</h2>'
     '<p>Figures describing housing age, household size, tenure and structure type are drawn from the '
     'American Community Survey by way of Census Reporter and are estimates with margins of error. They '
     'describe areas, not addresses, and nothing on this site should be read as a statement about any '
     'particular property.</p>'
     '<h2>Pricing</h2>'
     '<p>This site quotes no prices because it sets none. Any figure you are given comes from the '
     'provider you speak to and is a matter between you and them.</p>'
     '<h2>Links</h2>'
     '<p>Outbound links are provided for reference. We do not control those sites and are not '
     'responsible for their content.</p>'
     '<h2>Changes</h2>'
     '<p>These terms and the content of this site may change without notice. Figures carry the date '
     'they were checked.</p></section>'
    ) % {"cr": crumbs(r, [("index.html", "Home"), (None, "Terms")]), "pub": esc(PUBLISHER)}
    url = BASE + "/terms/"
    w("terms/index.html", shell(1, "Terms | Garbage Disposal Repair Charlotte NC",
      "The terms on which this site is published: a referral service, general information only, no "
      "pricing set here.", url, terms,
      [organization(), {"@type": "WebPage", "url": url, "name": "Terms"},
       breadcrumbs([(BASE + "/", "Home"), (url, "Terms")])]))

    nf = (
     '<div class="hero"><div class="wrap narrow hero-in"><h1>Page not found</h1>'
     '<p class="lede">That page does not exist. The seven faults and the twenty service areas are both '
     'one click away.</p>'
     '<div class="acts"><a class="btn btn-call" href="index.html">Back to the Charlotte page</a>'
     '<a class="btn btn-2" href="services/">All seven faults</a></div></div></div>'
     '<section class="wrap narrow prose"><h2>Looking for a particular fault?</h2>'
     '<ul class="chips">%s</ul></section>'
     % "".join('<li><a href="services/%s/">%s</a></li>' % (s["slug"], esc(s["name"])) for s in SERVICES))
    w("404.html", shell(0, "Page not found | Garbage Disposal Repair Charlotte NC",
      "That page does not exist on this site.", BASE + "/404.html", nf,
      [organization(), {"@type": "WebPage", "url": BASE + "/404.html", "name": "Page not found"}]))

# ===========================================================================
# NON-HTML
# ===========================================================================
def build_assets():
    from tpl import LOGO
    w("favicon.svg",
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
      '<rect width="32" height="32" rx="7" fill="%s"/>'
      '<rect x="5" y="8" width="22" height="4" rx="2" fill="%s"/>'
      '<path d="M12 12h8l-1.1 3.4h-5.8z" fill="%s"/>'
      '<rect x="12.4" y="15.4" width="7.2" height="8" rx="2" fill="%s"/>'
      '<path d="M14.3 18h3.4M14.3 20.4h3.4" stroke="%s" stroke-width="1.4" stroke-linecap="round"/>'
      '</svg>' % (PAL["deep"], PAL["bg"], PAL["bg"], PAL["accent"], PAL["bg"]))

    urls = [("/", "1.0", "weekly"), ("/services/", "0.9", "monthly"),
            ("/service-areas/", "0.9", "monthly"), ("/guides/", "0.6", "monthly"),
            ("/about/", "0.4", "yearly"), ("/privacy/", "0.2", "yearly"), ("/terms/", "0.2", "yearly")]
    urls += [("/services/%s/" % s["slug"], "0.8", "monthly") for s in SERVICES]
    urls += [("/service-areas/%s/" % a["slug"], "0.7", "monthly") for a in AREA]
    urls += [("/guides/%s/" % g["slug"], "0.6", "monthly") for g in GUIDES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, p, f in urls:
        sm.append("<url><loc>%s%s</loc><lastmod>2026-12-14</lastmod>"
                  "<changefreq>%s</changefreq><priority>%s</priority></url>" % (BASE, u, f, p))
    sm.append("</urlset>")
    w("sitemap.xml", "\n".join(sm))

    if NOINDEX:
        w("robots.txt", "# Staging build — not for indexing.\nUser-agent: *\nDisallow: /\n")
    else:
        w("robots.txt",
      "# Search and AI answer engines are welcome. We want the citations.\n"
      "User-agent: *\nAllow: /\n\n"
      "User-agent: Googlebot\nAllow: /\n\n"
      "User-agent: Bingbot\nAllow: /\n\n"
      "User-agent: Applebot\nAllow: /\n\n"
      "User-agent: OAI-SearchBot\nAllow: /\n\n"
      "User-agent: ChatGPT-User\nAllow: /\n\n"
      "User-agent: PerplexityBot\nAllow: /\n\n"
      "User-agent: Perplexity-User\nAllow: /\n\n"
      "User-agent: Claude-User\nAllow: /\n\n"
      "User-agent: Claude-SearchBot\nAllow: /\n\n"
      "User-agent: Google-Extended\nDisallow: /\n\n"
      "Sitemap: %s/sitemap.xml\n" % BASE)

    lines = ["# %s" % PUBLISHER, "",
     "> Referral service connecting households in the Charlotte, North Carolina area with independent",
     "> local providers for garbage disposal repair and replacement. We are not a repair company and we",
     "> carry out no work ourselves. No prices are published here because we set none.", "",
     "## What this site covers", "",
     "Seven garbage disposal faults, each on its own page, plus 20 surrounding service areas and",
     "Charlotte itself. 45 covered ZIP codes across Mecklenburg, Union, Cabarrus, Gaston and Iredell",
     "counties.", "",
     "## Faults", ""]
    for s in SERVICES:
        lines.append("- [%s](%s/services/%s/): %s" % (s["name"], BASE, s["slug"], s["lede"].split(". ")[0] + "."))
    lines += ["", "## Service areas", ""]
    for a in AREA:
        lines.append("- [%s](%s/service-areas/%s/): %s County, %.1f mi from uptown Charlotte, "
                     "median build year %d, %.2f people per household."
                     % (a["name"], BASE, a["slug"], a["county"], a["dist"], a["medyear"], a["avghh"]))
    lines += ["", "## Guides", ""]
    for g in GUIDES:
        lines.append("- [%s](%s/guides/%s/): %s" % (g["title"], BASE, g["slug"], g["meta"]))
    lines += ["", "## Data", "",
      "Housing age, household size, tenure and structure figures are %s via Census Reporter," % ACS_RELEASE,
      "checked %s. They describe areas, not individual addresses." % CHECKED_DATE, "",
      "## Site", "",
      "- [About](%s/about/)" % BASE, "- [Privacy](%s/privacy/)" % BASE, "- [Terms](%s/terms/)" % BASE, ""]
    w("llms.txt", "\n".join(lines))

    w("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
                  "  X-Frame-Options: SAMEORIGIN\n")

    # --- Search engine ownership files -----------------------------------
    # Written here, beside robots.txt and llms.txt, so no rebuild can drop
    # them. Removing either one un-verifies the property.
    if not NOINDEX:
        w(GSC_HTML_FILE, "google-site-verification: " + GSC_HTML_FILE)
        w("BingSiteAuth.xml",
          '<?xml version="1.0"?>\n<users>\n  <user>%s</user>\n</users>' % BING_TOKEN)

# --- build-time assertions on the frame pools themselves (INTERLINKING.md) ---
# A placeholder may open a sentence only if its value is always capitalised.
CAPS   = {"t", "a1", "a2", "nm", "city"}            # place names
NUMERIC= {"age", "yr", "n", "hh", "z", "sh", "det", "oo", "th", "op"}
LOWER  = {"era", "r1", "r2", "nth", "d", "n1", "n2", "s2", "s3", "v", "inc"}

def assert_frames():
    import anchors as _A
    bad = []
    for nm in dir(_A):
        v = getattr(_A, nm)
        if not (isinstance(v, list) and v and isinstance(v[0], str) and "{" in "".join(v)):
            continue
        for f in v:
            for m in re.finditer(r"(?:^|[.!?]\s+)\{([a-z0-9_]+)\}", f):
                k = m.group(1)
                if k in CAPS:
                    continue
                why = "lowercase value" if k in LOWER else (
                      "sentence opens with a numeral" if k in NUMERIC else "unclassified placeholder")
                bad.append("%s: {%s} opens a sentence (%s) -> %r" % (nm, k, why, f[:66]))
    if bad:
        for b in bad: print("FRAME FAIL  " + b)
        raise SystemExit(1)
    print("frame assertions: %d pools clean" % sum(
        1 for nm in dir(_A) if isinstance(getattr(_A, nm), list)))

def main():
    assert_frames()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)
    build_home(); build_services(); build_services_hub()
    build_areas(); build_areas_hub()
    build_guides(); build_guides_hub()
    build_static(); build_assets()
    n = sum(1 for _, _, fs in os.walk(OUT) for f in fs if f.endswith(".html"))
    print("built %d HTML pages into %s" % (n, os.path.abspath(OUT)))
    print("TARGET=%s  BASE=%s  NOINDEX=%s" % (TARGET, BASE, NOINDEX))
    if PHONE_IS_PLACEHOLDER:
        print("NOTE: phone is the placeholder %s — fine for launch and Lead Smart review;\n      swap in build/site_conf.py and rebuild when the number is allocated." % PHONE_DISPLAY)

if __name__ == "__main__":
    main()

