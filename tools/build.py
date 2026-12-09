#!/usr/bin/env python3
"""Build the site from content/site.json.

Adding a paper: put the PDF in papers/, the figure in img/, the abstract in
content/<slug>.abstract.html, add an entry to content/site.json, then run
    python3 tools/build.py
It rewrites index.html, papers/<slug>.html and sitemap.xml.
"""
import json, html, datetime, pathlib, hashlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://armanghavami.github.io/"
D = json.loads((ROOT / "content/site.json").read_text())
AREAS = {a["id"]: a for a in D["areas"]}
PAPERS = sorted(D["papers"], key=lambda p: p["date"], reverse=True)
CSSV = hashlib.md5((pathlib.Path(__file__).resolve().parent.parent / "style.css").read_bytes()).hexdigest()[:8]
TODAY = datetime.date.today().isoformat()
MONTHS = "January February March April May June July August September October November December".split()

ICONS = {
    "devices": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>',
    "electrochem": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M9 2h6M10 2v6L4.5 18.5A2.3 2.3 0 0 0 6.6 22h10.8a2.3 2.3 0 0 0 2.1-3.5L14 8V2"/><path d="M7 15h10"/></svg>',
    "ml": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="5" cy="6" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="12" r="2"/><circle cx="12" cy="6" r="2"/><circle cx="12" cy="18" r="2"/><path d="M7 6h3M7 18h3M14 6l3.5 4.5M14 18l3.5-4.5M6.2 7.6l4.6 8.8M6.2 16.4l4.6-8.8"/></svg>',
}
SCHOLAR = "https://scholar.google.com/citations?user=pzNCbY0AAAAJ"
GITHUB = "https://github.com/Armanghavami"
ZENODO = "https://zenodo.org/search?q=metadata.creators.person_or_org.name%3A%22Ghavami%2C%20Arman%22"


def esc(s):
    return html.escape(s, quote=True)


def nice_date(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


def bibtex(p):
    return (f"@misc{{{p['bibkey']},\n  author = {{Arman Ghavami}},\n  title  = {{{p['title']}}},\n"
            f"  year   = {{{p['date'][:4]}}},\n  doi    = {{{p['doi']}}},\n"
            f"  note   = {{{p['status']}, {p['venue']}}}\n}}")


def plain_cite(p):
    return f"Ghavami, A. ({p['date'][:4]}). {p['title']}. {p['status']}, {p['venue']}. https://doi.org/{p['doi']}"


def head(title, desc, canonical, prefix, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="Arman Ghavami">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
{extra}<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}style.css?v={CSSV}">
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="name" href="{prefix or './'}">Arman Ghavami</a>
    <nav><a href="{prefix}#research">Research</a><a href="{prefix}#papers">Papers</a><a href="{prefix}#projects">Projects</a><a href="{prefix}#about">About</a></nav>
  </div>
</header>
"""


FOOT = """<footer>
  <div class="wrap">© {y} Arman Ghavami · Code in the linked repositories is MIT licensed</div>
</footer>
<script>
document.querySelectorAll('[data-copy]').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var t = document.getElementById(b.dataset.copy).textContent;
    navigator.clipboard.writeText(t).then(function () {{
      var o = b.textContent; b.textContent = 'Copied'; setTimeout(function () {{ b.textContent = o; }}, 1400);
    }});
  }});
}});
document.querySelectorAll('.filters button').forEach(function (b) {{
  b.addEventListener('click', function () {{
    document.querySelectorAll('.filters button').forEach(function (x) {{ x.classList.toggle('on', x === b); }});
    var f = b.dataset.f;
    document.querySelectorAll('.pub').forEach(function (p) {{ p.hidden = f !== 'all' && p.dataset.area !== f; }});
  }});
}});
</script>
</body>
</html>
""".format(y=datetime.date.today().year)


def area_tag(aid):
    return f'<span class="area a-{aid}">{ICONS[aid]}{esc(AREAS[aid]["name"])}</span>'


def build_index():
    n_papers = len(PAPERS)
    counts = {a: sum(p["area"] == a for p in PAPERS) + sum(q["area"] == a for q in D["projects"]) for a in AREAS}
    desc = ("Arman Ghavami, independent researcher in Vienna. Open papers that test published results against exact rules, "
            "in semiconductor devices, electrochemistry and machine learning for science, with all data and code public.")
    ld = {
        "@context": "https://schema.org", "@type": "Person", "name": "Arman Ghavami",
        "jobTitle": "Independent researcher",
        "address": {"@type": "PostalAddress", "addressLocality": "Vienna", "addressCountry": "AT"},
        "url": BASE, "sameAs": [GITHUB, SCHOLAR],
        "knowsAbout": ["semiconductor device physics", "Schottky barriers", "reconfigurable transistors",
                       "electrocatalysis", "reaction kinetics", "machine learning for science"],
    }
    extra = ('<meta property="og:type" content="website">\n'
             f'<script type="application/ld+json">\n{json.dumps(ld, indent=1)}\n</script>\n')
    o = [head("Arman Ghavami · Research", desc, BASE, "", extra)]
    o.append(f"""<main class="wrap">

  <div class="hero">
    <h1>Arman Ghavami</h1>
    <p class="role">Independent researcher · Vienna, Austria</p>
    <p class="lead">I take results that are already published and check them against rules that must hold exactly. When a result breaks a rule, I work out why, and what measurement would settle it. My work so far covers semiconductor devices, electrochemistry and machine learning for science, and every number can be rerun from open data and code.</p>
    <div class="links">
      <a class="pill" href="{SCHOLAR}" rel="me"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 3 1 9l11 6 9-4.91V17h2V9L12 3zm-6.5 9.6V16c0 2.2 2.9 4 6.5 4s6.5-1.8 6.5-4v-3.4L12 16.2l-6.5-3.6z"/></svg>Google Scholar</a>
      <a class="pill" href="{GITHUB}" rel="me"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.53-1.34-1.29-1.7-1.29-1.7-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.71 1.26 3.37.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.25.45-2.28 1.18-3.08-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.62 1.59.23 2.76.11 3.05.74.8 1.18 1.83 1.18 3.08 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5z"/></svg>GitHub</a>
      <a class="pill" href="{ZENODO}"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4 4h16v3.2L9.1 17H20v3H4v-3.2L14.9 7H4z"/></svg>Zenodo</a>
    </div>
  </div>

  <div class="stats">
    <div><b>{n_papers}</b><span>open preprints</span></div>
    <div><b>{len(AREAS)}</b><span>research areas</span></div>
    <div><b>100%</b><span>data and code public</span></div>
  </div>

  <section id="research">
    <h2>Research</h2>
    <div class="areas">
""")
    for a in D["areas"]:
        c = counts[a["id"]]
        note = a["status"] or (f"{c} paper" + ("s" if c != 1 else "") if any(p["area"] == a["id"] for p in PAPERS)
                               else f"{c} open project" + ("s" if c != 1 else ""))
        o.append(f"""      <div class="areacard a-{a['id']}">
        <div class="ico">{ICONS[a['id']]}</div>
        <h3>{esc(a['name'])}</h3>
        <p>{esc(a['text'])}</p>
        <span class="note">{esc(note)}</span>
      </div>
""")
    o.append("""    </div>
  </section>

  <section id="papers">
    <h2>Papers</h2>
""")
    used = [a for a in AREAS if any(p["area"] == a for p in PAPERS)]
    if len(used) > 1:
        o.append('    <div class="filters"><button class="on" data-f="all">All</button>' +
                 "".join(f'<button data-f="{a}">{esc(AREAS[a]["name"])}</button>' for a in used) + "</div>\n")
    for p in PAPERS:
        url = f"papers/{p['slug']}.html"
        o.append(f"""    <article class="pub" data-area="{p['area']}">
      <a class="pthumb" href="{url}"><img src="img/{p.get('thumb', p['img'])}" alt="{esc(p['img_alt'])}" loading="lazy"></a>
      <div class="pbody">
        <p class="ptags">{area_tag(p['area'])}<span class="tag">{esc(p['status'])}</span><span class="date">{nice_date(p['date'])}</span></p>
        <h3><a href="{url}">{esc(p['title'])}</a></h3>
        <p class="meta">Arman Ghavami · {esc(p['venue'])} · doi {esc(p['doi'])} · {p['pages']} pages</p>
        <p>{esc(p['summary'])}</p>
        <p class="headline">{p['headline']}</p>
        <div class="actions">
          <a href="papers/{p['pdf']}">PDF</a>
          <a href="{url}">Abstract and figures</a>
          <a href="{p['code']}">Data and code</a>
          <a href="https://doi.org/{p['doi']}">Zenodo</a>
          <button class="linkbtn" data-copy="bib-{p['slug']}">Copy BibTeX</button>
          <pre id="bib-{p['slug']}" hidden>{esc(bibtex(p))}</pre>
        </div>
      </div>
    </article>
""")
    o.append("""  </section>

  <section id="projects">
    <h2>Projects</h2>
""")
    for q in D["projects"]:
        keys = "".join(f"<li>{k}</li>" for k in q["keys"])
        o.append(f"""    <article class="card nofig">
      <div>
        <p class="ptags">{area_tag(q['area'])}<span class="tag">{esc(q['status'])}</span></p>
        <h3><a href="{q['url']}">{esc(q['title'])}</a></h3>
        <p class="meta">{esc(q['meta'])}</p>
        <p>{esc(q['summary'])}</p>
        <ul class="key">{keys}</ul>
        <div class="actions"><a href="{q['url']}">Code and results</a></div>
      </div>
    </article>
""")
    o.append("""  </section>

  <section id="about" class="about">
    <h2>About</h2>
    <p>I work independently in Vienna. My research takes numbers that are already published, puts them next to rules that must hold exactly, and asks which conclusions survive. The rules come from physics and chemistry, such as the band gap sum at a metal contact. When a reading fails, I try to find out why, and what a measurement would need to settle it.</p>
    <p>All papers here come with their data, extraction protocols and code, so anyone can check a number or reuse the method. Comments, corrections and criticism are very welcome. The easiest way to reach me is through GitHub.</p>
  </section>

</main>
""")
    o.append(FOOT)
    (ROOT / "index.html").write_text("".join(o))


def build_paper(p):
    url = f"{BASE}papers/{p['slug']}.html"
    y, m, d = p["date"].split("-")
    meta = "".join(f'<meta name="{k}" content="{esc(v)}">\n' for k, v in [
        ("citation_title", p["title"]), ("citation_author", "Ghavami, Arman"),
        ("citation_publication_date", f"{y}/{m}/{d}"), ("citation_online_date", f"{y}/{m}/{d}"),
        ("citation_doi", p["doi"]), ("citation_technical_report_institution", p["venue"]),
        ("citation_pdf_url", f"{BASE}papers/{p['pdf']}"), ("citation_abstract_html_url", url),
        ("citation_language", "en")])
    ld = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": p["title"][:110],
          "name": p["title"], "author": {"@type": "Person", "name": "Arman Ghavami", "url": BASE},
          "datePublished": p["date"], "identifier": f"https://doi.org/{p['doi']}",
          "url": url, "encoding": {"@type": "MediaObject", "contentUrl": f"{BASE}papers/{p['pdf']}",
                                   "encodingFormat": "application/pdf"},
          "about": AREAS[p["area"]]["name"], "isAccessibleForFree": True}
    extra = (meta + '<meta property="og:type" content="article">\n'
             f'<meta property="og:image" content="{BASE}img/{p["img"]}">\n'
             f'<script type="application/ld+json">\n{json.dumps(ld, indent=1)}\n</script>\n')
    abstract = (ROOT / f"content/{p['slug']}.abstract.html").read_text()
    keys = "".join(f"<li>{k}</li>" for k in p["keys"])
    others = [q for q in PAPERS if q["slug"] != p["slug"]]
    more = "".join(f'<li><a href="{q["slug"]}.html">{esc(q["title"])}</a><span>{area_tag(q["area"])} {nice_date(q["date"])}</span></li>' for q in others)
    o = [head(f"{p['title']} · Arman Ghavami", p["description"], url, "../", extra)]
    o.append(f"""<main class="wrap">
  <div class="paper-head">
    <p class="crumbs"><a href="../#papers">Papers</a> / {esc(AREAS[p['area']]['name'])}</p>
    <p class="ptags">{area_tag(p['area'])}<span class="tag">{esc(p['status'])}</span><span class="date">{nice_date(p['date'])}</span></p>
    <h1>{esc(p['title'])}</h1>
    <p class="authors">Arman Ghavami</p>
    <p class="meta">Independent researcher, Vienna · {esc(p['venue'])} · doi <a href="https://doi.org/{p['doi']}">{esc(p['doi'])}</a> · {p['pages']} pages</p>
    <div class="btns">
      <a class="btn primary" href="{p['pdf']}">Download PDF</a>
      <a class="btn" href="{p['code']}">Data and code</a>
      <a class="btn" href="https://doi.org/{p['doi']}">Zenodo record</a>
      <button class="btn" data-copy="bib">Copy BibTeX</button>
    </div>
    <p class="badgeline"><a href="https://doi.org/{p['doi']}"><img src="https://zenodo.org/badge/DOI/{p['doi']}.svg" alt="DOI {esc(p['doi'])}" height="20"></a></p>
  </div>
  <div class="keybox">
    <h2>Key results</h2>
    <ul>{keys}</ul>
  </div>
  <figure class="figure">
    <img src="../img/{p['img']}" alt="{esc(p['img_alt'])}" width="{p['img_w']}" height="{p['img_h']}">
    <figcaption>{esc(p['caption'])}</figcaption>
  </figure>
  <section>
    <h2>Abstract</h2>
    <div class="abstract">
{abstract}    </div>
  </section>
  <section>
    <h2>Cite</h2>
    <p class="plaincite" id="plain">{esc(plain_cite(p))}</p>
    <pre class="cite" id="bib">{esc(bibtex(p))}</pre>
    <div class="btns small"><button class="btn" data-copy="plain">Copy citation</button><button class="btn" data-copy="bib">Copy BibTeX</button></div>
  </section>
""")
    if others:
        o.append(f"""  <section>
    <h2>More papers</h2>
    <ul class="more">{more}</ul>
  </section>
""")
    o.append("</main>\n")
    o.append(FOOT.replace("Code in the linked repositories is MIT licensed", "<a href=\"../\">All papers and projects</a>"))
    (ROOT / f"papers/{p['slug']}.html").write_text("".join(o))


def build_sitemap():
    urls = [(BASE, TODAY)]
    for p in PAPERS:
        urls.append((f"{BASE}papers/{p['slug']}.html", TODAY))
        urls.append((f"{BASE}papers/{p['pdf']}", p["date"]))
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      f"{body}</urlset>\n")


if __name__ == "__main__":
    build_index()
    for p in PAPERS:
        build_paper(p)
    build_sitemap()
    print("built", len(PAPERS), "papers")
