# Templates. Plain strings only — no f-strings here, because inline JS braces
# are read as format fields and kill the build (START-HERE, UI-STANDARDS §3).
# Interpolation happens with .format() at call sites, and every literal brace
# needed by CSS/JS lives in a constant that is never passed through .format().

from site_conf import PAL, FONT_DISPLAY, FONT_BODY

CSS = """
:root{
 --bg:%(bg)s; --surface:%(surface)s; --ink:%(ink)s; --muted:%(muted)s;
 --accent:%(accent)s; --on-accent:%(on_accent)s; --line:%(line)s; --deep:%(deep)s;
 --wrap:1120px; --t:.18s ease;
 --fd:'%(fd)s',Georgia,serif; --fb:'%(fb)s',system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%%}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--fb);
 font-size:17px;line-height:1.65;overflow-x:clip}
img,svg{max-width:100%%;height:auto}
h1,h2,h3{font-family:var(--fd);line-height:1.2;letter-spacing:-.01em;margin:0 0 .5em}
h1{font-size:clamp(1.65rem,4.6vw,2.6rem);font-weight:700}
h2{font-size:clamp(1.3rem,3.2vw,1.75rem);font-weight:650;margin-top:2.1em}
h3{font-size:1.07rem;font-weight:650;margin-top:1.6em}
p{margin:0 0 1.05em}
a{color:var(--accent)}
.prose a,p.inline-links a,.faq .ans a,.area-note a{text-decoration:underline;text-underline-offset:2px}
/* gutter is longhand so a later padding: shorthand cannot wipe it — UI-STANDARDS §1 */
.wrap{max-width:var(--wrap);margin:0 auto;padding-block:0;padding-inline:20px}
.narrow{max-width:760px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-9999px;top:0;background:var(--surface);color:var(--ink);padding:10px 16px;z-index:200}
.skip:focus{left:8px;top:8px}

/* ---------- header ---------- */
.hdr{position:sticky;top:0;z-index:60;background:var(--bg);border-bottom:1px solid var(--line)}
.hdr-in{display:flex;align-items:center;gap:14px;min-height:62px}
.brand{display:inline-flex;align-items:center;gap:9px;font-family:var(--fd);font-weight:700;
 font-size:1.02rem;color:var(--ink);text-decoration:none;flex:0 0 auto;line-height:1.15}
.brand svg{flex:0 0 auto}
.brand b{font-weight:700}
.brand i{font-style:normal;font-weight:500;color:var(--muted);display:block;font-size:.76rem;
 letter-spacing:.02em;font-family:var(--fb)}
.nav{margin-left:auto;display:none;gap:4px;align-items:center}
.nav a{color:var(--ink);text-decoration:none;padding:9px 11px;border-radius:7px;font-size:.93rem;font-weight:500}
.nav a:hover{background:var(--surface)}
.hdr .btn-call{display:none}
.burger{margin-left:auto;display:inline-flex;align-items:center;justify-content:center;
 width:44px;height:44px;border:1px solid var(--line);background:var(--surface);border-radius:9px;color:var(--ink)}
@media(min-width:960px){.nav{display:flex}.burger{display:none}.hdr .btn-call{display:inline-flex;margin-left:8px}}

/* ---------- drawer ---------- */
.drawer{position:fixed;inset:0 0 0 auto;width:min(86vw,360px);background:var(--surface);
 z-index:120;transform:translateX(100%%);visibility:hidden;transition:transform var(--t),visibility var(--t);
 overflow-y:auto;padding:16px 18px calc(28px + env(safe-area-inset-bottom));box-shadow:-10px 0 34px rgba(58,27,18,.16)}
.drawer[data-open="1"]{transform:none;visibility:visible}
.drawer-top{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}
.drawer p.gl{font-family:var(--fd);font-weight:650;font-size:.82rem;letter-spacing:.07em;
 text-transform:uppercase;color:var(--muted);margin:18px 0 6px}
.drawer a{display:block;padding:10px 8px;color:var(--ink);text-decoration:none;border-radius:7px;font-size:.95rem}
.drawer a:hover{background:var(--bg)}
.scrim{position:fixed;inset:0;background:rgba(58,27,18,.42);z-index:110;opacity:0;visibility:hidden;transition:var(--t)}
.scrim[data-open="1"]{opacity:1;visibility:visible}
.x{width:44px;height:44px;border:1px solid var(--line);background:var(--bg);border-radius:9px;color:var(--ink)}

/* ---------- buttons ---------- */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:9px;border-radius:10px;
 padding:14px 22px;font-weight:650;text-decoration:none;font-size:1rem;border:1px solid transparent;
 font-family:var(--fb);cursor:pointer;min-height:48px}
.btn-call{background:var(--accent);color:var(--on-accent)}
.btn-call:hover{background:var(--deep)}
.btn-2{background:var(--surface);color:var(--ink);border-color:var(--line)}
.btn-2:hover{border-color:var(--muted)}

/* ---------- hero ---------- */
.hero{background:linear-gradient(180deg,var(--surface),var(--bg))}
.hero-in{padding-block:46px 40px;padding-inline:20px}
.hero p.lede{font-size:1.12rem;color:var(--ink);max-width:62ch;margin-bottom:1.3em}
.hero .acts{display:flex;flex-wrap:wrap;gap:11px;margin-bottom:22px}
.facts{display:grid;gap:10px;grid-template-columns:1fr;margin:0;padding:0;list-style:none}
.facts li{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px;
 font-size:.92rem;color:var(--ink)}
.facts b{display:block;font-family:var(--fd);font-size:1.22rem;line-height:1.15}
@media(min-width:620px){.facts{grid-template-columns:repeat(3,1fr)}}

/* ---------- sections ---------- */
main{display:block}
section{padding-block:34px}
.prose{padding-block:30px 8px;padding-inline:20px}
.prose ul,.prose ol{margin:0 0 1.15em;padding-left:1.25em}
.prose li{margin-bottom:.45em}
.card-grid{display:grid;gap:14px;grid-template-columns:1fr;margin:0;padding:0;list-style:none}
@media(min-width:640px){.card-grid{grid-template-columns:repeat(2,1fr)}}
@media(min-width:980px){.card-grid{grid-template-columns:repeat(3,1fr)}}
.card{background:var(--surface);border:1px solid var(--line);border-radius:12px;overflow:hidden;
 display:flex;flex-direction:column}
.card .bd{padding:15px 16px 17px}
.card h3{margin:0 0 .4em;font-size:1.04rem}
.card p{margin:0;font-size:.93rem;color:var(--muted)}
.card a.cl{color:var(--ink);text-decoration:none}
.card a.cl:hover h3{text-decoration:underline}
.card img,.card svg.mapcard{display:block;width:100%%;height:auto;background:var(--bg);border-bottom:1px solid var(--line)}
.chips{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.chips a{display:inline-block;background:var(--surface);border:1px solid var(--line);border-radius:999px;
 padding:7px 13px;font-size:.88rem;color:var(--ink);text-decoration:none}
.chips a:hover{border-color:var(--muted)}
.band{font-family:var(--fd);font-weight:650;font-size:.8rem;letter-spacing:.07em;text-transform:uppercase;
 color:var(--muted);margin:26px 0 10px}
.cols{display:grid;gap:22px;grid-template-columns:1fr}
@media(min-width:900px){.cols{grid-template-columns:repeat(4,1fr)}}

/* ---------- tables ---------- */
.tw{overflow-x:auto;margin:0 0 1.2em;border:1px solid var(--line);border-radius:10px;background:var(--surface)}
table{border-collapse:collapse;width:100%%;font-size:.92rem;min-width:420px}
th,td{text-align:left;padding:10px 13px;border-bottom:1px solid var(--line)}
th{font-family:var(--fd);font-weight:650;white-space:nowrap}
tbody tr:last-child td{border-bottom:0}

/* ---------- faq ---------- */
.faq{border-top:1px solid var(--line)}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;padding:15px 34px 15px 0;font-family:var(--fd);font-weight:650;
 font-size:1rem;position:relative;list-style:none}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:6px;top:13px;font-size:1.4rem;color:var(--muted);font-weight:400}
.faq details[open] summary::after{content:"\\2212"}
.faq .ans{padding:0 0 15px;color:var(--ink)}
.faq .ans p:last-child{margin-bottom:0}

/* ---------- cta / sources ---------- */
.cta{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:24px 22px;margin:30px 0}
.cta h2{margin-top:0}
.cta .acts{display:flex;flex-wrap:wrap;gap:11px}
.src{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:17px 19px;
 font-size:.88rem;color:var(--muted);margin:28px 0 0}
.src p{margin:0 0 .6em}
.src p:last-child{margin:0}
.src a{color:var(--accent)}

/* ---------- crumbs ---------- */
.crumb{list-style:none;display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:14px 0 0;font-size:.85rem;color:var(--muted)}
.crumb a{color:var(--muted)}
.crumb li+li::before{content:"/";margin-right:6px;color:var(--line)}

/* ---------- footer ---------- */
footer{background:var(--deep);color:#f0e4d8;margin-top:44px;padding-block:34px 26px}
footer a{color:#f0e4d8;text-decoration:none}
footer a:hover{text-decoration:underline}
footer .gl{font-family:var(--fd);font-weight:650;font-size:.8rem;letter-spacing:.07em;
 text-transform:uppercase;color:#c9ab97;margin:0 0 9px}
footer ul{list-style:none;margin:0;padding:0}
footer li{margin-bottom:7px;font-size:.92rem}
.foot-note{border-top:1px solid rgba(240,228,216,.18);margin-top:26px;padding-top:18px;
 font-size:.85rem;color:#c9ab97}
.foot-note p{margin:0 0 .5em}

/* ---------- sticky call bar — UI-STANDARDS §2 ---------- */
.sticky{position:fixed;left:0;right:0;bottom:0;z-index:80;display:flex;gap:8px;
 background:var(--surface);border-top:1px solid var(--line);
 padding:9px 12px calc(9px + env(safe-area-inset-bottom))}
.sticky .btn{flex:1 1 0;min-width:0;white-space:nowrap;padding:13px 8px;font-size:.9rem;gap:6px;min-height:46px}
.sticky .btn-call{flex:1.2 1 0}
@media(max-width:380px){
 .sticky{gap:6px;padding:8px 8px calc(8px + env(safe-area-inset-bottom))}
 .sticky .btn{font-size:.84rem;padding:13px 6px;gap:5px}
 .sticky .btn svg{width:16px;height:16px}
}
@media(min-width:860px){.sticky{display:none}}
body{padding-bottom:0}
@media(max-width:859px){body{padding-bottom:74px}}

/* ---------- back to top — UI-STANDARDS §3 ---------- */
.totop{position:fixed;right:18px;bottom:24px;z-index:70;width:46px;height:46px;border-radius:50%%;
 display:inline-flex;align-items:center;justify-content:center;background:var(--deep);color:#fff;
 border:1px solid rgba(255,255,255,.18);box-shadow:0 6px 18px rgba(58,27,18,.28);
 opacity:0;visibility:hidden;transform:translateY(8px);transition:var(--t)}
html.scrolled .totop{opacity:1;visibility:visible;transform:none}
@media(max-width:859px){.totop{bottom:calc(84px + env(safe-area-inset-bottom));right:14px;width:44px;height:44px}}
""" % {"bg":PAL["bg"],"surface":PAL["surface"],"ink":PAL["ink"],"muted":PAL["muted"],
       "accent":PAL["accent"],"on_accent":PAL["on_accent"],"line":PAL["line"],"deep":PAL["deep"],
       "fd":FONT_DISPLAY,"fb":FONT_BODY}

# Kept in a module constant so its braces never meet .format() — UI-STANDARDS §3.
JS = """(function(){
var d=document.documentElement;
var f=function(){d.classList.toggle("scrolled",(window.scrollY||d.scrollTop)>500)};
addEventListener("scroll",f,{passive:true});f();
var b=document.querySelector(".burger"),dr=document.getElementById("drawer"),
sc=document.getElementById("scrim"),x=document.querySelector(".x");
function set(v){if(!dr)return;dr.setAttribute("data-open",v);sc.setAttribute("data-open",v);
dr.setAttribute("aria-hidden",v==="1"?"false":"true");if(b)b.setAttribute("aria-expanded",v==="1"?"true":"false");}
if(b)b.addEventListener("click",function(){set(dr.getAttribute("data-open")==="1"?"0":"1")});
if(x)x.addEventListener("click",function(){set("0")});
if(sc)sc.addEventListener("click",function(){set("0")});
addEventListener("keydown",function(e){if(e.key==="Escape")set("0")});
})();"""

ICON_PHONE = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
  'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
  '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2'
  ' 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.2'
  'a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>')

ICON_TOP = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
  'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
  '<path d="M12 19V5"/><path d="M5 12l7-7 7 7"/></svg>')

ICON_BURGER = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
  'stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false">'
  '<path d="M3 6h18M3 12h18M3 18h18"/></svg>')

ICON_X = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
  'stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false">'
  '<path d="M18 6 6 18M6 6l12 12"/></svg>')

# Wordmark: a sink cross-section with a disposal body under it. No face, no brand mark.
LOGO = ('<svg width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true" focusable="false">'
 '<rect x="2" y="6" width="28" height="5" rx="2.5" fill="%(accent)s"/>'
 '<path d="M11 11h10l-1.4 4.2H12.4z" fill="%(deep)s"/>'
 '<rect x="11.6" y="15.2" width="8.8" height="9.4" rx="2.4" fill="%(deep)s"/>'
 '<path d="M14 18.4h6M14 21h6" stroke="%(bgc)s" stroke-width="1.5" stroke-linecap="round"/>'
 '<path d="M16 24.6v3.1" stroke="%(deep)s" stroke-width="2" stroke-linecap="round"/>'
 '</svg>') % {"accent":PAL["accent"],"deep":PAL["deep"],"bgc":PAL["bg"]}
