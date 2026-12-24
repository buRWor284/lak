#!/usr/bin/env python3
"""Builds the SEO Across Industries section of lubnaalikhan.com.

Run from the repo root:  python3 scripts/build_seo_industries.py

Reads   scripts/seo-industries.json            (industries, topics, status)
        scripts/sai-content/<industry>/<slug>.html  (article bodies, published topics only)
Writes  seo-across-industries/index.html        (landing page)
        seo-across-industries/<industry>/index.html (one page per industry)
        seo-across-industries/<industry>/<slug>.html (one page per published topic)

An industry page stays noindex until at least one of its topics is published,
so Google never sees an empty collection. Prints the URLs that belong in
sitemap.xml and llms.txt.
"""
import html
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update_nav import apply as apply_nav  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.lubnaalikhan.com"
BASE = "/seo-across-industries"
OUT = os.path.join(ROOT, "seo-across-industries")
CONTENT = os.path.join(ROOT, "scripts", "sai-content")

SECTION = {
    "title": "SEO Across Industries",
    "hero": "One discipline. Different business models. Different search strategies.",
    "subtitle": "Understanding how search strategy adapts to different business models, markets and industries.",
    "intro": [
        "SEO is not applied identically across every business.",
        "A financial technology company, an online marketplace, a hospital and a SaaS platform operate under different business models, serve different audiences and face different search visibility challenges.",
        "This collection examines how SEO principles translate into practical industry-specific strategies.",
    ],
}

STATUS_LABEL = {"coming-soon": "Coming soon", "in-progress": "In progress", "published": "Read"}


def e(s):
    return html.escape(s, quote=True)


def slugify(title):
    s = title.lower().replace("e-e-a-t", "eeat").replace("&", "and")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def topic_slug(t):
    return t.get("slug") or slugify(t["title"])


def nice_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def words(text):
    return len(re.sub(r"<[^>]+>", " ", text).split())


def check_dashes(text, where):
    if "\u2013" in text or "\u2014" in text:
        sys.exit("Stopped: an en or em dash is in " + where + ". The site uses none.")


# ---------------------------------------------------------------- shared parts
CSS = """
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}
:root{--bg:#F8F6F3;--surface:#FFFFFF;--heading:#4A5F7A;--heading-dark:#3d5068;--body:#3F4A57;--secondary:#505A66;--quote:#66788A;--border:#D5D2CE;--accent-box:#DDD0CB;--font-heading:'Cormorant Garamond',Georgia,serif;--font-body:'Raleway',sans-serif;--max:1240px;--gutter:clamp(1.5rem,5vw,4rem);}
html{scroll-behavior:smooth;}
body{background:var(--bg);color:var(--body);font-family:var(--font-body);font-size:16px;line-height:1.75;-webkit-font-smoothing:antialiased;min-height:100vh;display:flex;flex-direction:column;}
a{color:var(--heading);}
.container{max-width:var(--max);margin:0 auto;padding:0 var(--gutter);}
nav.site{border-bottom:1px solid var(--border);padding:1.25rem 0;position:sticky;top:0;background:var(--bg);z-index:100;}
nav.site .inner{max-width:var(--max);margin:0 auto;padding:0 var(--gutter);display:flex;justify-content:space-between;align-items:center;}
.nav-logo{font-family:var(--font-heading);font-size:1.2rem;font-weight:500;color:var(--heading);text-decoration:none;letter-spacing:0.02em;}
.nav-links{display:flex;gap:2rem;list-style:none;}
.nav-links a{font-family:var(--font-body);font-size:0.78rem;font-weight:500;letter-spacing:0.1em;text-transform:uppercase;color:var(--secondary);text-decoration:none;transition:color 0.2s;}
.nav-links a:hover,.nav-links a[aria-current="page"]{color:var(--heading);}
.nav-toggle{display:none;background:none;border:none;cursor:pointer;width:44px;height:44px;margin-right:-10px;flex-direction:column;align-items:center;justify-content:center;gap:5px;}
.nav-toggle-line{display:block;width:22px;height:1.5px;background:var(--heading);transition:transform 0.22s ease,opacity 0.22s ease;}
nav.site.nav-open .nav-toggle-line:nth-child(1){transform:translateY(6.5px) rotate(45deg);}
nav.site.nav-open .nav-toggle-line:nth-child(2){opacity:0;}
nav.site.nav-open .nav-toggle-line:nth-child(3){transform:translateY(-6.5px) rotate(-45deg);}
main{flex:1 0 auto;width:100%;}
footer{padding:2.5rem 0;border-top:1px solid var(--border);margin-top:auto;}
.footer-inner{max-width:var(--max);margin:0 auto;padding:0 var(--gutter);display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;}
.footer-copy{font-size:0.8rem;color:var(--quote);}
.footer-links{display:flex;flex-wrap:wrap;gap:1.5rem;}
.footer-links a{font-size:0.78rem;letter-spacing:0.06em;color:var(--secondary);text-decoration:none;transition:color 0.2s;}
.footer-links a:hover{color:var(--heading);}
@media (max-width:720px){
.nav-toggle{display:flex;}
.nav-links{display:none;position:absolute;top:100%;left:0;right:0;background:var(--bg);border-bottom:1px solid var(--border);flex-direction:column;padding:0.25rem var(--gutter) 1rem;gap:0;z-index:99;}
.nav-links.open{display:flex;}
.nav-links li{border-bottom:1px solid var(--border);}
.nav-links li:last-child{border-bottom:none;}
.nav-links a{display:block;padding:0.9rem 0;}
}
.nav-dd{position:relative;}
.nav-dd-toggle{font-family:var(--font-body);font-size:0.78rem;font-weight:500;letter-spacing:0.1em;text-transform:uppercase;color:var(--secondary);background:none;border:none;cursor:pointer;padding:0;display:inline-flex;align-items:center;gap:0.35rem;transition:color 0.2s;line-height:inherit;}
.nav-dd-toggle:hover,.nav-dd:hover .nav-dd-toggle,.nav-dd-toggle.nav-dd-active{color:var(--heading);}
.nav-dd-caret{font-size:0.7em;transition:transform 0.2s;}
.nav-dd:hover .nav-dd-caret,.nav-dd-toggle[aria-expanded="true"] .nav-dd-caret{transform:rotate(180deg);}
.nav-dd-menu{list-style:none;position:absolute;top:100%;left:0;min-width:190px;background:var(--surface);border:1px solid var(--border);border-radius:8px;box-shadow:0 14px 34px rgba(74,95,122,0.14);padding:0.35rem 0;margin:0.65rem 0 0;opacity:0;visibility:hidden;transform:translateY(6px);transition:opacity 0.18s ease,transform 0.18s ease,visibility 0.18s;z-index:200;}
.nav-dd:hover .nav-dd-menu,.nav-dd:focus-within .nav-dd-menu,.nav-dd-menu.open{opacity:1;visibility:visible;transform:translateY(0);}
.nav-dd-menu li{border:none;margin:0;}
.nav-dd-menu a{display:block;padding:0.6rem 1.2rem;font-family:var(--font-body);font-size:0.75rem;font-weight:500;letter-spacing:0.08em;text-transform:uppercase;color:var(--secondary);white-space:nowrap;transition:color 0.15s,background 0.15s;}
.nav-dd-menu a:hover{color:var(--heading);background:var(--bg);}
@media (max-width:720px){
.nav-dd{width:100%;}
.nav-dd-toggle{width:100%;justify-content:space-between;padding:0.9rem 0;font-size:0.8rem;}
.nav-dd-menu{position:static;display:none;opacity:1;visibility:visible;transform:none;box-shadow:none;border:none;border-radius:0;margin:0;padding:0 0 0.5rem 0;min-width:0;background:none;}
.nav-dd-menu.open{display:block;}
.nav-dd-menu a{padding:0.7rem 0 0.7rem 1rem;opacity:0.9;}
}

/* SEO Across Industries: thin borders, square corners, no shadows */
.crumbs{font-size:0.72rem;letter-spacing:0.08em;text-transform:uppercase;color:var(--quote);padding-top:clamp(2rem,5vw,3rem);}
.crumbs ol{list-style:none;display:flex;flex-wrap:wrap;gap:0.4rem;}
.crumbs li+li::before{content:"/";margin-right:0.4rem;color:var(--border);}
.crumbs a{color:var(--quote);text-decoration:none;}
.crumbs a:hover{color:var(--heading);}
.sai-hero{padding:clamp(1.8rem,5vw,3.2rem) 0 clamp(2rem,5vw,3rem);border-bottom:1px solid var(--border);display:grid;grid-template-columns:minmax(0,1fr);gap:1.4rem;}
.eyebrow{font-size:0.72rem;font-weight:600;letter-spacing:0.18em;text-transform:uppercase;color:var(--quote);}
h1{font-family:var(--font-heading);font-size:clamp(2.6rem,7vw,4.6rem);font-weight:300;color:var(--heading);line-height:1.04;max-width:16ch;}
.sai-hero .lede{font-family:var(--font-heading);font-style:italic;font-size:clamp(1.35rem,2.6vw,1.75rem);color:var(--heading);line-height:1.35;max-width:36ch;}
.sai-hero .sub{font-size:1.02rem;color:var(--secondary);max-width:60ch;}
.sai-intro{display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);gap:clamp(1.5rem,5vw,4rem);padding:clamp(2.2rem,5vw,3.5rem) 0;border-bottom:1px solid var(--border);}
.sai-intro .label{font-size:0.7rem;font-weight:600;letter-spacing:0.16em;text-transform:uppercase;color:var(--quote);padding-top:0.4rem;}
.sai-intro p{font-size:1.08rem;color:var(--body);max-width:62ch;margin-bottom:1rem;}
.sai-intro div p:first-child{font-family:var(--font-heading);font-size:clamp(1.5rem,3vw,2rem);color:var(--heading);line-height:1.25;}
h2.sec{font-family:var(--font-heading);font-weight:400;font-size:clamp(1.8rem,4vw,2.5rem);color:var(--heading);line-height:1.1;}
.sec-head{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;flex-wrap:wrap;padding:clamp(2.2rem,5vw,3.2rem) 0 1.4rem;}
.sec-head .note{font-size:0.8rem;color:var(--quote);}
.ind-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));border-top:1px solid var(--border);border-left:1px solid var(--border);margin-bottom:clamp(3rem,7vw,5rem);}
.ind-card{display:flex;flex-direction:column;gap:0.8rem;padding:clamp(1.5rem,3.5vw,2.4rem);border-right:1px solid var(--border);border-bottom:1px solid var(--border);text-decoration:none;color:inherit;background:var(--bg);transition:background 0.2s;position:relative;min-height:260px;}
.ind-card:hover{background:var(--surface);}
.ind-card .num{font-family:var(--font-heading);font-size:3.4rem;font-weight:300;line-height:1;color:var(--accent-box);transition:color 0.2s;}
.ind-card:hover .num{color:var(--heading);}
.ind-card h3{font-family:var(--font-heading);font-weight:400;font-size:clamp(1.6rem,3vw,2.05rem);color:var(--heading);line-height:1.1;}
.ind-card .covers .lbl{font-size:0.66rem;font-weight:600;letter-spacing:0.14em;text-transform:uppercase;color:var(--quote);margin-right:0.3rem;}
.ind-card .covers{font-size:0.92rem;color:var(--secondary);max-width:48ch;}
.ind-card .meta{margin-top:auto;display:flex;justify-content:space-between;align-items:center;gap:1rem;padding-top:0.8rem;border-top:1px solid var(--border);font-size:0.7rem;font-weight:600;letter-spacing:0.12em;text-transform:uppercase;color:var(--quote);}
.ind-card .go{color:var(--heading);}
.chip{display:inline-block;font-size:0.64rem;font-weight:600;letter-spacing:0.14em;text-transform:uppercase;padding:0.28rem 0.6rem;border:1px solid var(--border);color:var(--quote);background:var(--bg);white-space:nowrap;}
.chip.published{border-color:var(--heading);color:var(--heading);}
.chip.in-progress{background:var(--accent-box);border-color:var(--accent-box);color:var(--body);}
.status-note{border:1px solid var(--border);border-left:3px solid var(--accent-box);background:var(--surface);padding:1.1rem 1.4rem;font-size:0.95rem;color:var(--secondary);max-width:720px;margin-top:0.4rem;}
.topics{list-style:none;border-top:1px solid var(--border);counter-reset:t;max-width:900px;}
.topics li{border-bottom:1px solid var(--border);}
.topics .row{display:grid;grid-template-columns:3.2rem minmax(0,1fr) auto;align-items:center;gap:1rem;padding:1.15rem 0;text-decoration:none;color:inherit;}
.topics .row .n{font-family:var(--font-heading);font-size:1.6rem;font-weight:300;color:var(--accent-box);}
.topics .row .t{font-family:var(--font-heading);font-size:clamp(1.25rem,2.4vw,1.5rem);color:var(--heading);line-height:1.2;}
.topics a.row:hover .t{text-decoration:underline;text-underline-offset:4px;text-decoration-thickness:1px;}
.topics li.pending .t{color:var(--secondary);}
.related{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));border-top:1px solid var(--border);border-left:1px solid var(--border);margin-bottom:clamp(3rem,7vw,5rem);}
.related a{display:flex;gap:0.8rem;align-items:baseline;padding:1rem 1.2rem;border-right:1px solid var(--border);border-bottom:1px solid var(--border);text-decoration:none;color:var(--heading);font-family:var(--font-heading);font-size:1.2rem;line-height:1.2;transition:background 0.2s;}
.related a:hover{background:var(--surface);}
.related a span{font-size:0.95rem;color:var(--quote);}
.research{list-style:none;border-top:1px solid var(--border);max-width:900px;}
.research li{border-bottom:1px solid var(--border);padding:1.1rem 0;}
.research a{font-family:var(--font-heading);font-size:1.35rem;text-decoration:none;}
.research p{font-size:0.95rem;color:var(--secondary);}
.back{display:inline-block;margin:0 0 clamp(3rem,7vw,5rem);font-size:0.78rem;font-weight:600;letter-spacing:0.1em;text-transform:uppercase;text-decoration:none;}
/* article */
.art{max-width:760px;}
.art .byline{font-size:0.8rem;color:var(--quote);letter-spacing:0.04em;}
.art .intro{font-family:var(--font-heading);font-size:clamp(1.3rem,2.5vw,1.6rem);color:var(--heading);line-height:1.4;}
.art figure{margin:clamp(2rem,5vw,3rem) 0;border:1px solid var(--border);background:var(--surface);padding:clamp(0.8rem,2vw,1.2rem);}
.art figure img{display:block;width:100%;height:auto;}
.art figcaption{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;font-size:0.78rem;color:var(--quote);padding-top:0.8rem;}
.art .body h2{font-family:var(--font-heading);font-weight:400;font-size:clamp(1.6rem,3.2vw,2.1rem);color:var(--heading);line-height:1.15;margin:2.4rem 0 0.8rem;}
.art .body h3{font-family:var(--font-heading);font-weight:500;font-size:1.35rem;color:var(--heading);margin:1.8rem 0 0.6rem;}
.art .body p,.art .body li{font-size:1.06rem;margin-bottom:1.1rem;}
.art .body ul,.art .body ol{padding-left:1.3rem;margin-bottom:1.1rem;}
.art .refs{margin-top:2.6rem;border-top:1px solid var(--border);padding-top:1.4rem;}
.art .refs h2{font-family:var(--font-heading);font-weight:400;font-size:1.5rem;color:var(--heading);margin-bottom:0.8rem;}
.art .refs ol{padding-left:1.3rem;font-size:0.92rem;color:var(--secondary);}
@media (max-width:820px){.ind-grid{grid-template-columns:minmax(0,1fr);}.sai-intro{grid-template-columns:minmax(0,1fr);gap:0.6rem;}.ind-card{min-height:0;}}
@media (max-width:520px){.topics .row{grid-template-columns:2.4rem minmax(0,1fr);}.topics .row .chip{grid-column:2;justify-self:start;}}
"""

NAV_SPACING = '<style>@media (min-width:721px) and (max-width:1060px){.nav-links{gap:1rem!important}.nav-links a,.nav-dd-toggle{font-size:0.68rem!important;letter-spacing:0.05em!important}.nav-logo{font-size:1.05rem!important}}.nav-dd-right .nav-dd-menu{left:auto;right:0;}</style>'

NAV = """<nav class="site">
  <div class="inner">
    <a href="/" class="nav-logo">Lubna Ali Khan</a>
    <button class="nav-toggle" id="navToggle" aria-label="Toggle navigation" aria-expanded="false">
      <span class="nav-toggle-line"></span><span class="nav-toggle-line"></span><span class="nav-toggle-line"></span>
    </button>
    <ul class="nav-links" id="navLinks">
      <li><a href="/" class="nav-close-link">Home</a></li>
      <li><a href="/#about" class="nav-close-link">About</a></li>
      <li><a href="/#services" class="nav-close-link">Services</a></li>
      <li><a href="/#work" class="nav-close-link">Work</a></li>
      <li><a href="/case-studies" class="nav-close-link">Case Studies</a></li>
      <li class="nav-dd"><button type="button" class="nav-dd-toggle nav-dd-active" aria-current="true" aria-haspopup="true" aria-expanded="false">Insights<span class="nav-dd-caret" aria-hidden="true">&#9662;</span></button><ul class="nav-dd-menu"><li><a href="/infographics" class="nav-close-link">Infographics</a></li><li><a href="/essays" class="nav-close-link">Essays</a></li><li><a href="/seo-across-industries" class="nav-close-link">SEO Across Industries</a></li></ul></li>
      <li class="nav-dd nav-dd-right"><button type="button" class="nav-dd-toggle" aria-haspopup="true" aria-expanded="false">Tools<span class="nav-dd-caret" aria-hidden="true">&#9662;</span></button><ul class="nav-dd-menu"><li><a href="/tools/verityflow" class="nav-close-link">VerityFlow</a></li><li><a href="/schema-health-checker" class="nav-close-link">Schema Health Checker</a></li><li><a href="/schema-markup-generator" class="nav-close-link">Schema Markup Generator</a></li><li><a href="/tools" class="nav-close-link">All tools</a></li></ul></li>
      <li><a href="/#contact" class="nav-close-link">Contact</a></li>
    </ul>
  </div>
</nav>"""

FOOT = """<div data-cs-previews></div>

<footer>
  <div class="footer-inner">
    <p class="footer-copy">&copy; 2026 Lubna Ali Khan</p>
    <div class="footer-links">
      <a href="/">Home</a><a href="/case-studies">Work</a><a href="/essays">Essays</a><a href="/infographics">Infographics</a><a href="/seo-across-industries">SEO Across Industries</a><a href="/tools">Tools</a><a href="/about">About</a><a href="/#contact">Contact</a>
    </div>
  </div>
</footer>

<script>
(function(){
  var toggle=document.getElementById('navToggle'),nav=document.querySelector('nav.site'),links=document.getElementById('navLinks');
  if(toggle&&nav&&links){
    toggle.addEventListener('click',function(){var open=links.classList.toggle('open');nav.classList.toggle('nav-open',open);toggle.setAttribute('aria-expanded',open);});
    document.querySelectorAll('.nav-close-link').forEach(function(a){a.addEventListener('click',function(){links.classList.remove('open');nav.classList.remove('nav-open');toggle.setAttribute('aria-expanded','false');});});
  }
  document.querySelectorAll('.nav-dd-toggle').forEach(function(btn){
    btn.addEventListener('click',function(ev){ev.preventDefault();ev.stopPropagation();var menu=btn.closest('.nav-dd').querySelector('.nav-dd-menu');var open=menu.classList.toggle('open');btn.setAttribute('aria-expanded',open?'true':'false');});
  });
  document.addEventListener('click',function(ev){
    if(!ev.target.closest('.nav-dd')){
      document.querySelectorAll('.nav-dd-menu.open').forEach(function(m){m.classList.remove('open');});
      document.querySelectorAll('.nav-dd-toggle[aria-expanded="true"]').forEach(function(b){b.setAttribute('aria-expanded','false');});
    }
  });
})();
</script>
<script src="/case-studies/previews.js" defer></script>
</body>
</html>
"""


def page(title, desc, path, robots, jsonld, body):
    url = SITE + path
    out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />

<title>{e(title)}</title>
<meta name="description" content="{e(desc)}" />
<link rel="canonical" href="{url}" />
<meta name="robots" content="{robots}" />
<meta name="author" content="Lubna Ali Khan" />

<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(desc)}" />
<meta property="og:site_name" content="Lubna Ali Khan" />

<link rel="icon" type="image/svg+xml" href="/favicon.svg" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400&family=Raleway:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
<script type="application/ld+json">
{json.dumps(jsonld, indent=2, ensure_ascii=False)}
</script>
<style>{CSS}</style>
{NAV_SPACING}
</head>
<body>

{NAV}

<main class="container">
{body}
</main>

{FOOT}"""
    out = apply_nav(out, path.lstrip("/") + "/index.html")
    check_dashes(out, path)
    return out


def crumbs(items):
    lis = []
    for i, (name, href) in enumerate(items):
        if href and i < len(items) - 1:
            lis.append(f'<li><a href="{href}">{e(name)}</a></li>')
        else:
            lis.append(f'<li aria-current="page">{e(name)}</li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(lis) + "</ol></nav>"


def crumbs_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (h or "")}
            for i, (n, h) in enumerate(items)
        ],
    }


def published(ind):
    return [t for t in ind["topics"] if t.get("status") == "published"]


def covers(ind):
    titles = [t["title"] for t in ind["topics"]]
    # skip the generic "Why X Is Different" and "Measuring ..." entries so the line says something specific
    picks = [x for x in titles if not x.startswith("Why ") and not x.startswith("Measuring ")][:3]
    return picks


# ------------------------------------------------------------------- builders
def build_landing(inds):
    path = BASE
    cr = [("Home", "/"), ("Insights", None), ("SEO Across Industries", path)]
    total = sum(len(i["topics"]) for i in inds)
    pub = sum(len(published(i)) for i in inds)
    cards = []
    for ind in inds:
        n = len(ind["topics"])
        p = len(published(ind))
        state = f"{p} of {n} published" if p else f"{n} topics &middot; in progress"
        cards.append(f"""  <a class="ind-card" href="{BASE}/{ind['slug']}">
    <span class="num" aria-hidden="true">{ind['num']}</span>
    <h3>{e(ind['name'])}</h3>
    <p class="covers"><span class="lbl">Includes</span> {" &middot; ".join(e(x) for x in covers(ind))}</p>
    <div class="meta"><span>{state}</span><span class="go">Explore &rarr;</span></div>
  </a>""")
    intro = "\n".join(f"    <p>{e(p)}</p>" for p in SECTION["intro"])
    note = (f"{pub} of {total} topics published" if pub else f"{len(inds)} industries &middot; {total} topics planned")
    body = f"""{crumbs(cr)}
<header class="sai-hero">
  <p class="eyebrow">Insights &middot; A research collection</p>
  <h1>{e(SECTION['title'])}</h1>
  <p class="lede">{e(SECTION['hero'])}</p>
  <p class="sub">{e(SECTION['subtitle'])}</p>
</header>

<section class="sai-intro" aria-label="About this collection">
  <p class="label">About the collection</p>
  <div>
{intro}
  </div>
</section>

<div class="sec-head"><h2 class="sec">Industries</h2><p class="note">{note}</p></div>
<div class="ind-grid">
{chr(10).join(cards)}
</div>"""
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": SECTION["title"],
                "description": SECTION["subtitle"],
                "url": SITE + path,
                "author": {"@type": "Person", "name": "Lubna Ali Khan", "url": SITE + "/"},
                "hasPart": [{"@type": "CollectionPage", "name": i["title"], "url": f"{SITE}{BASE}/{i['slug']}"} for i in inds if published(i)],
            },
            crumbs_ld(cr),
        ],
    }
    if not ld["@graph"][0]["hasPart"]:
        del ld["@graph"][0]["hasPart"]
    title = "SEO Across Industries | Lubna Ali Khan"
    desc = "How search strategy changes across business models: an SEO research collection by Lubna Ali Khan covering fintech, marketplaces, healthcare, e-commerce, SaaS, professional services, education and hospitality."
    return path, page(title, desc, path, "index, follow", ld, body)


def build_industry(ind, inds):
    path = f"{BASE}/{ind['slug']}"
    cr = [("Home", "/"), ("SEO Across Industries", BASE), (ind["name"], path)]
    pub = published(ind)
    rows = []
    for k, t in enumerate(ind["topics"], 1):
        st = t.get("status", "coming-soon")
        chip = f'<span class="chip {st}">{STATUS_LABEL.get(st, "Coming soon")}</span>'
        inner = f'<span class="n" aria-hidden="true">{k:02d}</span><span class="t">{e(t["title"])}</span>{chip}'
        if st == "published":
            rows.append(f'  <li><a class="row" href="{path}/{topic_slug(t)}">{inner}</a></li>')
        else:
            rows.append(f'  <li class="pending"><div class="row">{inner}</div></li>')
    tagline = f'\n  <p class="lede">{e(ind["tagline"])}</p>' if ind.get("tagline") else ""
    if pub:
        note = ""
    else:
        note = '\n  <p class="status-note">This collection is being written. Each topic gets its own short article and infographic, published one at a time. The list below shows what is planned.</p>'
    research = ""
    if ind.get("research"):
        items = "\n".join(
            f'  <li><a href="{e(r["url"])}">{e(r["title"])}</a>' + (f'<p>{e(r["summary"])}</p>' if r.get("summary") else "") + "</li>"
            for r in ind["research"])
        research = f'\n<div class="sec-head"><h2 class="sec">Related research</h2></div>\n<ul class="research">\n{items}\n</ul>'
    others = "\n".join(f'  <a href="{BASE}/{o["slug"]}"><span>{o["num"]}</span>{e(o["name"])}</a>' for o in inds if o is not ind)
    body = f"""{crumbs(cr)}
<header class="sai-hero">
  <p class="eyebrow">SEO Across Industries &middot; {ind['num']}</p>
  <h1>{e(ind['title'])}</h1>{tagline}{note}
</header>

<div class="sec-head"><h2 class="sec">Topics</h2><p class="note">{len(pub)} of {len(ind['topics'])} published</p></div>
<ol class="topics">
{chr(10).join(rows)}
</ol>{research}

<div class="sec-head"><h2 class="sec">Other industries</h2></div>
<div class="related">
{others}
</div>"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": ind["title"], "url": SITE + path,
         "isPartOf": {"@type": "CollectionPage", "name": SECTION["title"], "url": SITE + BASE},
         "author": {"@type": "Person", "name": "Lubna Ali Khan", "url": SITE + "/"}},
        crumbs_ld(cr)]}
    if pub:
        ld["@graph"][0]["hasPart"] = [{"@type": "Article", "headline": t["title"], "url": f"{SITE}{path}/{topic_slug(t)}"} for t in pub]
    robots = "index, follow" if pub else "noindex, follow"
    title = f"{ind['title']} | Lubna Ali Khan"
    desc = (ind.get("tagline") or f"How SEO works for {ind['name'].lower()}.") + " Part of the SEO Across Industries collection by Lubna Ali Khan."
    return path, page(title, desc, path, robots, ld, body), bool(pub)


def build_article(ind, t, inds):
    slug = topic_slug(t)
    path = f"{BASE}/{ind['slug']}/{slug}"
    src = os.path.join(CONTENT, ind["slug"], slug + ".html")
    if not os.path.exists(src):
        sys.exit(f"Stopped: {t['title']} is marked published but {src} is missing.")
    body_html = open(src, encoding="utf-8").read().strip()
    for key in ("date", "intro"):
        if not t.get(key):
            sys.exit(f"Stopped: {t['title']} is published but has no {key} in the JSON.")
    mins = max(1, round((words(body_html) + words(t["intro"])) / 220))
    cr = [("Home", "/"), ("SEO Across Industries", BASE), (ind["name"], f"{BASE}/{ind['slug']}"), (t["title"], path)]
    fig = ""
    info = t.get("infographic")
    if info:
        fig = f"""
  <figure>
    <a href="{e(info['src'])}" target="_blank" rel="noopener"><img src="{e(info['src'])}" alt="{e(info['alt'])}" loading="lazy"{f' width="{info["width"]}" height="{info["height"]}"' if info.get('width') else ''} /></a>
    <figcaption><span>Infographic by Lubna Ali Khan</span><a href="{e(info['src'])}" download>Download full size</a></figcaption>
  </figure>"""
    refs = ""
    if t.get("references"):
        refs = '\n  <section class="refs"><h2>References</h2><ol>' + "".join(
            f'<li><a href="{e(r["url"])}" rel="noopener">{e(r["title"])}</a></li>' for r in t["references"]) + "</ol></section>"
    siblings = [x for x in ind["topics"] if x is not t]
    rel_rows = []
    for x in siblings:
        st = x.get("status", "coming-soon")
        chip = f'<span class="chip {st}">{STATUS_LABEL.get(st, "Coming soon")}</span>'
        inner = f'<span class="n" aria-hidden="true">&middot;</span><span class="t">{e(x["title"])}</span>{chip}'
        if st == "published":
            rel_rows.append(f'  <li><a class="row" href="{BASE}/{ind["slug"]}/{topic_slug(x)}">{inner}</a></li>')
        else:
            rel_rows.append(f'  <li class="pending"><div class="row">{inner}</div></li>')
    others = "\n".join(f'  <a href="{BASE}/{o["slug"]}"><span>{o["num"]}</span>{e(o["name"])}</a>' for o in inds if o is not ind)
    body = f"""{crumbs(cr)}
<article class="art">
<header class="sai-hero">
  <p class="eyebrow">{e(ind['title'])}</p>
  <h1>{e(t['title'])}</h1>
  <p class="intro">{e(t['intro'])}</p>
  <p class="byline">By <a href="/">Lubna Ali Khan</a> &middot; <time datetime="{e(t['date'])}">{nice_date(t['date'])}</time> &middot; {mins} min read</p>
</header>{fig}
  <div class="body">
{body_html}
  </div>{refs}
</article>

<div class="sec-head"><h2 class="sec">More on {e(ind['name'])}</h2></div>
<ol class="topics">
{chr(10).join(rel_rows)}
</ol>

<div class="sec-head"><h2 class="sec">Other industries</h2></div>
<div class="related">
{others}
</div>"""
    art = {"@type": "Article", "headline": t["title"], "description": t["intro"], "datePublished": t["date"],
           "url": SITE + path, "author": {"@type": "Person", "name": "Lubna Ali Khan", "url": SITE + "/"},
           "isPartOf": {"@type": "CollectionPage", "name": ind["title"], "url": f"{SITE}{BASE}/{ind['slug']}"}}
    if info:
        art["image"] = SITE + info["src"] if info["src"].startswith("/") else info["src"]
    ld = {"@context": "https://schema.org", "@graph": [art, crumbs_ld(cr)]}
    title = f"{t['title']} | {ind['title']} | Lubna Ali Khan"
    return path, page(title, t["intro"], path, "index, follow", ld, body)


def write(path, text):
    rel = path[len(BASE):].strip("/")
    # landing and industry pages are folders with index.html (an industry
    # folder also holds its article pages); articles are <slug>.html
    if rel.count("/") == 1:
        dest = os.path.join(OUT, rel + ".html")
    else:
        dest = os.path.join(OUT, rel, "index.html") if rel else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(text)
    return dest


def main():
    data = json.load(open(os.path.join(ROOT, "scripts", "seo-industries.json"), encoding="utf-8"))
    inds = data["industries"]
    check_dashes(json.dumps(data, ensure_ascii=False), "seo-industries.json")
    indexable = []
    p, html_ = build_landing(inds)
    write(p, html_)
    indexable.append(p)
    for ind in inds:
        p, html_, idx = build_industry(ind, inds)
        write(p, html_)
        if idx:
            indexable.append(p)
        for t in published(ind):
            p, html_ = build_article(ind, t, inds)
            write(p, html_)
            indexable.append(p)
    print("Built. URLs for sitemap.xml and llms.txt (noindex pages left out):")
    for u in indexable:
        print("  " + SITE + u)


if __name__ == "__main__":
    main()
