#!/usr/bin/env python3
"""Sets the same main menu on every page of lubnaalikhan.com.

Run from the repo root:  python3 scripts/update_nav.py

The menu is: Home, Work, Insights (Essays, Infographics, SEO Across
Industries), Tools (VerityFlow, Schema Health Checker, Schema Markup
Generator, All tools), About, and a "Request an audit" button.
Edit MENU below and run again to change it everywhere. Pages without a
<ul class="nav-links" id="navLinks"> menu (embeds, drafts) are left alone.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".vercel", "node_modules", "scripts", "public", "offers"}

INSIGHTS = [("/essays", "Essays"), ("/infographics", "Infographics"), ("/seo-across-industries", "SEO Across Industries")]
TOOLS = [("/tools/verityflow", "VerityFlow"), ("/schema-health-checker", "Schema Health Checker"),
         ("/schema-markup-generator", "Schema Markup Generator"), ("/tools", "All tools")]

CTA_CSS = ('<style id="nav-cta">.nav-links .nav-cta a{display:inline-block;border:1px solid var(--heading,#4A5F7A);'
           'color:var(--heading,#4A5F7A);padding:0.55rem 1rem;font-weight:600;transition:background 0.2s,color 0.2s;}'
           '.nav-links .nav-cta a:hover{background:var(--heading,#4A5F7A);color:#fff;}'
           '.nav-links{align-items:center;}'
           '@media (max-width:720px){.nav-links{align-items:stretch;}.nav-links .nav-cta{border-bottom:none;padding:0.9rem 0 0.4rem;}'
           '.nav-links .nav-cta a{display:block;text-align:center;padding:0.85rem 1rem;}}</style>')


def section_of(rel):
    rel = rel.replace(os.sep, "/")
    if rel == "index.html":
        return "home"
    if rel.startswith("case-studies/"):
        return "work"
    if rel.startswith(("essays/", "infographics/", "seo-across-industries/")):
        return "insights"
    if rel.startswith("tools") or rel in ("schema-health-checker.html", "schema-markup-generator.html", "fintech-radar.html"):
        return "tools"
    if rel == "about.html":
        return "about"
    return ""


def menu_html(active):
    def link(href, label, key):
        cur = ' aria-current="page"' if active == key else ""
        return f'<li><a href="{href}" class="nav-close-link"{cur}>{label}</a></li>'

    def dd(label, items, key, right=False):
        cls = "nav-dd nav-dd-right" if right else "nav-dd"
        act = ' nav-dd-active" aria-current="true' if active == key else ""
        lis = "".join(f'<li><a href="{h}" class="nav-close-link">{t}</a></li>' for h, t in items)
        return (f'<li class="{cls}"><button type="button" class="nav-dd-toggle{act}" aria-haspopup="true" '
                f'aria-expanded="false">{label}<span class="nav-dd-caret" aria-hidden="true">&#9662;</span></button>'
                f'<ul class="nav-dd-menu">{lis}</ul></li>')

    items = [
        link("/", "Home", "home"),
        link("/case-studies", "Work", "work"),
        dd("Insights", INSIGHTS, "insights"),
        dd("Tools", TOOLS, "tools", right=True),
        link("/about", "About", "about"),
        '<li class="nav-cta"><a href="/#contact" class="nav-close-link">Request an audit</a></li>',
    ]
    return '<ul class="nav-links" id="navLinks">\n      ' + "\n      ".join(items) + "\n    </ul>"


UL_RE = re.compile(r'<ul class="nav-links" id="navLinks">.*?</ul>(?=\s*</div>\s*</nav>)', re.S)


def apply(html, rel):
    if not UL_RE.search(html):
        return html
    html = UL_RE.sub(lambda m: menu_html(section_of(rel)), html, count=1)
    if 'id="nav-cta"' not in html:
        html = html.replace("</head>", CTA_CSS + "\n</head>", 1)
    return html


def main():
    changed = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".html"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, ROOT)
            s = open(path, encoding="utf-8").read()
            new = apply(s, rel)
            if new != s:
                open(path, "w", encoding="utf-8").write(new)
                changed += 1
    print(f"Menu updated on {changed} pages.")


if __name__ == "__main__":
    main()
