#!/usr/bin/env python3
"""UI-STANDARDS.md checklist, headless, at 320/360/390/768/1280."""
import sys
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8777"
PAGES = [("/", "home"), ("/services/humming/", "service"),
         ("/service-areas/mint-hill/", "area"),
         ("/guides/townhome-drain-runs/", "guide"), ("/about/", "prose")]
WIDTHS = [320, 360, 390, 768, 1280]
fails, notes = [], []

JS_CHECKS = """
() => {
  const out = {};
  const de = document.documentElement;
  out.scrollWidth = de.scrollWidth;
  out.innerWidth = window.innerWidth;
  const h1 = document.querySelector('.hero h1') || document.querySelector('h1');
  out.h1left = h1 ? Math.round(h1.getBoundingClientRect().left) : null;
  const p = document.querySelector('.prose p');
  out.proseleft = p ? Math.round(p.getBoundingClientRect().left) : null;
  out.btns = [...document.querySelectorAll('.sticky .btn')].map(b => {
    const r = b.getBoundingClientRect();
    return {w: Math.round(r.width), h: Math.round(r.height),
            sw: b.scrollWidth, text: b.innerText.trim().slice(0,22)};
  });
  out.stickyVisible = getComputedStyle(document.querySelector('.sticky')).display !== 'none';
  out.imgsBroken = [...document.images].filter(i => i.naturalWidth === 0).length;
  out.svgCount = document.querySelectorAll('svg').length;
  return out;
}
"""

JS_SCROLLED = """
() => {
  const out = {};
  const hdr = document.querySelector('.hdr');
  out.hdrTop = Math.round(hdr.getBoundingClientRect().top);
  const t = document.querySelector('.totop');
  const cs = getComputedStyle(t);
  out.totopVisible = cs.visibility !== 'hidden' && parseFloat(cs.opacity) > 0.5;
  const tr = t.getBoundingClientRect();
  const s = document.querySelector('.sticky');
  const sr = s.getBoundingClientRect();
  const sVis = getComputedStyle(s).display !== 'none';
  out.intersects = sVis && !(tr.bottom <= sr.top || tr.top >= sr.bottom ||
                             tr.right <= sr.left || tr.left >= sr.right);
  return out;
}
"""

with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
    for width in WIDTHS:
        ctx = br.new_context(viewport={"width": width, "height": 780},
                             device_scale_factor=1, is_mobile=width < 768)
        pg = ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for path, label in PAGES:
            pg.goto(BASE + path, wait_until="networkidle")
            r = pg.evaluate(JS_CHECKS)
            tag = "%d %s" % (width, label)
            if r["scrollWidth"] > r["innerWidth"]:
                fails.append("%s: horizontal overflow %d > %d" % (tag, r["scrollWidth"], r["innerWidth"]))
            if r["h1left"] is not None and r["h1left"] < 18:
                fails.append("%s: h1 left edge %dpx (gutter gone)" % (tag, r["h1left"]))
            if r["proseleft"] is not None and r["proseleft"] < 18:
                fails.append("%s: .prose p left edge %dpx" % (tag, r["proseleft"]))
            if r["imgsBroken"]:
                fails.append("%s: %d broken images" % (tag, r["imgsBroken"]))
            if r["stickyVisible"]:
                for b in r["btns"]:
                    if b["sw"] > b["w"] + 1:
                        fails.append("%s: sticky btn %r scrollWidth %d > width %d"
                                     % (tag, b["text"], b["sw"], b["w"]))
                    if b["h"] > 56:
                        fails.append("%s: sticky btn %r height %d (wrapped)" % (tag, b["text"], b["h"]))
                    if b["h"] < 44:
                        fails.append("%s: sticky btn %r height %d (<44 tap target)" % (tag, b["text"], b["h"]))
            pg.evaluate("() => window.scrollTo(0, 900)")
            pg.wait_for_timeout(350)
            s = pg.evaluate(JS_SCROLLED)
            if s["hdrTop"] != 0:
                fails.append("%s: header not sticky after scroll (top=%d)" % (tag, s["hdrTop"]))
            if not s["totopVisible"]:
                fails.append("%s: back-to-top not visible after 900px" % tag)
            if s["intersects"]:
                fails.append("%s: back-to-top overlaps sticky call bar" % tag)
            pg.evaluate("() => window.scrollTo(0,0)")
            pg.wait_for_timeout(120)
        # drawer behaviour, mobile only
        if width < 960:
            pg.goto(BASE + "/", wait_until="networkidle")
            pg.click(".burger")
            pg.wait_for_timeout(260)
            if pg.evaluate("() => document.getElementById('drawer').getAttribute('data-open')") != "1":
                fails.append("%d: drawer did not open" % width)
            pg.click(".x")
            pg.wait_for_timeout(260)
            if pg.evaluate("() => document.getElementById('drawer').getAttribute('data-open')") != "0":
                fails.append("%d: drawer did not close" % width)
        # back-to-top actually returns to the top
        pg.goto(BASE + "/service-areas/mint-hill/", wait_until="networkidle")
        pg.evaluate("() => window.scrollTo(0, 1600)")
        pg.wait_for_timeout(200)
        pg.click(".totop")
        pg.wait_for_timeout(700)
        if pg.evaluate("() => Math.round(window.scrollY)") > 2:
            fails.append("%d: back-to-top click did not return scrollY to 0" % width)
        real = [e for e in errs if "favicon" not in e.lower()]
        if real:
            fails.append("%d: console errors %s" % (width, real[:2]))
        print("checked %dpx" % width)
        ctx.close()
    br.close()

print()
if fails:
    for f in fails: print("FAIL  " + f)
    print("\n%d failures" % len(fails)); sys.exit(1)
print("UI checklist: all widths pass")
