/*
  Case study previews for lubnaalikhan.com
  ----------------------------------------
  THIS IS THE ONE PLACE TO EDIT a case study's title, hook or tag.
  Every preview card on the site reads from the list below, and so do
  the titles on the case study pages and the /case-studies index.

  To add a case study: add one entry to CASE_STUDIES (newest last).
  "slug" must match the page file name in /case-studies/ (without .html).

  How a page shows previews:
    <div data-cs-previews></div>                  2 cards, chosen per page
    <div data-cs-previews data-count="all"></div> every case study
    <div data-cs-previews data-pick="slug-a,slug-b"></div>  these ones only
    <div data-cs-previews data-exclude="slug"></div>        all but this one
  Optional: data-heading="..." changes the small heading above the cards.

  Any element with data-cs="slug" and data-cs-field="title" (or "hook",
  "num") gets its text replaced from this list, so static titles stay in step.
*/
(function () {
  var CASE_STUDIES = [
    {
      num: "01",
      slug: "technical-seo-crawl-indexing-audit",
      tag: "Technical SEO",
      title: "1,000+ Pages Not Indexed: What a 500-URL Crawl Found",
      hook: "A technical SEO investigation of a large finance content site."
    },
    {
      num: "02",
      slug: "financial-glossary-content-gap-mapping",
      tag: "Content research",
      title: "700 Financial Terms, 489 Unmatched: Mapping a Glossary Against a Content Library",
      hook: "Financial terminology research, taxonomy development, and sitemap comparison."
    },
    {
      num: "03",
      slug: "fintech-company-research-duplicate-checks",
      tag: "Market research",
      title: "60 New Companies, Zero Duplicates: Checking a Fintech List Against 1,067 Past Names",
      hook: "Company intelligence, market mapping, and commercial research."
    },
    {
      num: "04",
      slug: "website-ux-user-journey-review",
      tag: "UX review",
      title: "The Button That Didn't Respond: Reviewing User Journeys on Two Websites",
      hook: "Website reviews covering navigation, calls to action, forms, and account interactions."
    }
  ];

  var BY_SLUG = {};
  CASE_STUDIES.forEach(function (c) { BY_SLUG[c.slug] = c; });

  var CSS =
    ".csp{border-top:1px solid var(--border,#D5D2CE);padding:3rem 0 3.5rem;}" +
    ".csp-in{max-width:var(--max,1240px);margin:0 auto;padding:0 var(--gutter,clamp(1.5rem,5vw,4rem));}" +
    ".csp-head{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;flex-wrap:wrap;margin-bottom:1.4rem;}" +
    ".csp-eyebrow{font-family:var(--font-body,'Raleway',sans-serif);font-size:.72rem;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:var(--quote,#66788A);margin:0;}" +
    ".csp-all{font-family:var(--font-body,'Raleway',sans-serif);font-size:.72rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--secondary,#505A66);text-decoration:none;border-bottom:1px solid var(--border,#D5D2CE);padding-bottom:1px;}" +
    ".csp-all:hover{color:var(--heading,#4A5F7A);border-color:var(--heading,#4A5F7A);}" +
    ".csp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;}" +
    ".csp-card{display:flex;flex-direction:column;text-decoration:none;border:1px solid var(--border,#D5D2CE);background:var(--surface,#FFFFFF);padding:1.5rem 1.4rem 1.3rem;transition:border-color .2s;}" +
    ".csp-card:hover{border-color:var(--heading,#4A5F7A);}" +
    ".csp-top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:.9rem;}" +
    ".csp-num{font-family:var(--font-heading,'Cormorant Garamond',Georgia,serif);font-size:2.2rem;font-weight:300;line-height:1;color:var(--quote,#66788A);}" +
    ".csp-tag{font-family:var(--font-body,'Raleway',sans-serif);font-size:.66rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--heading,#4A5F7A);border:1px solid var(--border,#D5D2CE);padding:.2rem .5rem;}" +
    ".csp-title{font-family:var(--font-heading,'Cormorant Garamond',Georgia,serif);font-size:1.45rem;font-weight:400;line-height:1.18;color:var(--heading,#4A5F7A);margin:0 0 .55rem;}" +
    ".csp-hook{font-family:var(--font-body,'Raleway',sans-serif);font-size:.9rem;line-height:1.6;color:var(--secondary,#505A66);margin:0 0 1.1rem;flex:1;}" +
    ".csp-more{font-family:var(--font-body,'Raleway',sans-serif);font-size:.72rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--heading,#4A5F7A);}";

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch];
    });
  }

  // Same page always gets the same pair, but different pages get different pairs.
  function pageSeed() {
    var p = location.pathname, h = 0;
    for (var i = 0; i < p.length; i++) h = (h * 31 + p.charCodeAt(i)) >>> 0;
    return h;
  }

  function choose(el) {
    var pick = el.getAttribute("data-pick");
    if (pick) {
      return pick.split(",").map(function (s) { return BY_SLUG[s.trim()]; }).filter(Boolean);
    }
    var ex = (el.getAttribute("data-exclude") || "").split(",").map(function (s) { return s.trim(); });
    var list = CASE_STUDIES.filter(function (c) { return ex.indexOf(c.slug) === -1; });
    var count = el.getAttribute("data-count") || "2";
    if (count === "all") return list;
    count = parseInt(count, 10) || 2;
    var start = pageSeed() % list.length, out = [];
    for (var i = 0; i < Math.min(count, list.length); i++) out.push(list[(start + i) % list.length]);
    return out;
  }

  function card(c) {
    return '<a class="csp-card" href="/case-studies/' + esc(c.slug) + '">' +
      '<span class="csp-top"><span class="csp-num">' + esc(c.num) + '</span>' +
      (c.tag ? '<span class="csp-tag">' + esc(c.tag) + '</span>' : '') + '</span>' +
      '<span class="csp-title">' + esc(c.title) + '</span>' +
      '<span class="csp-hook">' + esc(c.hook) + '</span>' +
      '<span class="csp-more">Read the case study &rarr;</span></a>';
  }

  function render() {
    if (!document.getElementById("csp-style")) {
      var st = document.createElement("style");
      st.id = "csp-style"; st.textContent = CSS;
      document.head.appendChild(st);
    }
    document.querySelectorAll("[data-cs-previews]").forEach(function (el) {
      var items = choose(el);
      if (!items.length) { el.style.display = "none"; return; }
      var heading = el.getAttribute("data-heading") || "From my case studies";
      el.classList.add("csp");
      el.setAttribute("aria-label", "Case studies");
      el.innerHTML = '<div class="csp-in"><div class="csp-head"><p class="csp-eyebrow">' + esc(heading) +
        '</p><a class="csp-all" href="/case-studies">All case studies &rarr;</a></div>' +
        '<div class="csp-grid">' + items.map(card).join("") + '</div></div>';
    });
    document.querySelectorAll("[data-cs][data-cs-field]").forEach(function (el) {
      var c = BY_SLUG[el.getAttribute("data-cs")], f = el.getAttribute("data-cs-field");
      if (c && c[f]) el.textContent = c[f];
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", render);
  else render();
})();
