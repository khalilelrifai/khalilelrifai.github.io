"""Add distinct roadside service pages using the generated site's shared shell."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-11-28"
SERVICE_DATE = "2026-12-03"
DOMAIN = "https://abrprotowing.com"
DATA = json.loads((ROOT / "_src/local_seo.json").read_text(encoding="utf-8"))
e = html.escape

def path(d):
    return "/services/" + d["slug"] + ".html"

LINKS = "<ul>" + "".join(f'<li><a href="{path(d)}">{e(d["name"])}</a> — {e(d["short"])}</li>' for d in DATA) + "</ul>"
CARDS = '<section class="section" id="roadside-help"><div class="wrap"><div class="section-head"><span class="kicker">Roadside assistance</span><h2>Find the right help for your vehicle</h2><p class="muted">Call for an upfront quote and confirm availability in Mississauga and the GTA.</p></div><div class="grid grid-3">' + "".join(f'<a class="card" href="{path(d)}"><h3>{e(d["name"])}</h3><p>{e(d["short"])}</p><span class="more">Service details →</span></a>' for d in DATA) + "</div></div></section>\n"

def one(s, a, b):
    if s.count(a) != 1:
        raise ValueError("Expected one anchor: " + a[:80])
    return s.replace(a, b, 1)

def linked(text, phrase=None, href=None):
    """Turn one phrase of a section into a link to a related page."""
    return one(text, phrase, f'<a href="{href}">{phrase}</a>') if phrase else text

def render(base, d):
    old_title = "Roadside Assistance Mississauga &amp; GTA | ABR PRO Towing - Roadside Assistance"
    old_desc = "Roadside assistance in Mississauga and the GTA. Call or text (647) 892-5167 any time to check availability for battery boosts, lockouts or tire changes."
    old_url = DOMAIN + "/services/roadside-assistance.html"
    url = DOMAIN + path(d)
    h = base.replace(old_title, e(d["title"])).replace(old_desc, e(d["desc"]))
    h = one(h, f'<link rel="canonical" href="{old_url}">', f'<link rel="canonical" href="{url}">')
    h = one(h, f'<meta property="og:url" content="{old_url}">', f'<meta property="og:url" content="{url}">')
    m = re.search(r'<script type="application/ld\+json">\n([\s\S]*?)\n</script>', h)
    g = json.loads(m.group(1))
    for o in g["@graph"]:
        if o["@type"] == "WebPage":
            o.update({"@id": url + "#webpage", "url": url, "name": d["title"], "description": d["desc"]})
        elif o["@type"] == "Service":
            o.update({"@id": url + "#service", "name": d["h1"], "serviceType": d["name"], "url": url, "description": d["desc"]})
        elif o["@type"] == "BreadcrumbList":
            o["itemListElement"][2].update({"name": "Roadside Assistance", "item": old_url})
            o["itemListElement"].append({"@type": "ListItem", "position": 4, "name": d["name"], "item": url})
        elif o["@type"] == "FAQPage":
            o["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q,a in d["faq"]]
    h = one(h, m.group(0), '<script type="application/ld+json">\n' + json.dumps(g, ensure_ascii=False, indent=1) + '\n</script>')
    h = one(h, '<li aria-current="page">Roadside Assistance</li>', f'<li><a href="/services/roadside-assistance.html">Roadside Assistance</a></li><li aria-current="page">{e(d["name"])}</li>')
    h = one(h, '<h1>Roadside Assistance in Mississauga and the GTA</h1>', f'<h1>{e(d["h1"])}</h1>')
    h = one(h, "<p class=\"lead\">Dead battery, flat tire or keys locked in the car? We'll come to you and, in many cases, get you back on the road without a tow.</p>", f'<p class="lead">{e(d["lead"])}</p>')
    a = h.index("<h2>Battery boost (jump start)</h2>")
    z = h.index('    </div>\n    <aside class="aside-stack">', a)
    content = f'<p>{e(d["intro"])}</p>\n' + "\n".join(f'<h2>{e(q)}</h2>\n<p>{linked(e(a), *link)}</p>' for q, a, *link in d["sections"])
    content += '\n<h2>Service area and quotes</h2>\n<p>ABR PRO Towing - Roadside Assistance serves Mississauga and the GTA in authorized locations. Restricted towing zones are excluded. Call <a href="tel:+16478925167">(647) 892-5167</a> for a quote and an estimated arrival time. See our <a href="/service-areas.html">service areas</a> and <a href="/reviews.html">Google reviews</a>.</p>\n'
    content += "<p>If towing is needed, read <a href=\"https://www.ontario.ca/page/know-your-rights-when-getting-tow\">Ontario's towing consumer rights</a> before authorizing the tow.</p>\n<h2>Frequently asked questions</h2>\n"
    content += '<div class="faq">' + "".join(f'<details><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q,a in d["faq"]) + '</div>\n<h2>More roadside assistance services</h2>\n' + LINKS + "\n"
    return h[:a] + content + h[z:]

def apply():
    def read(p):
        return (ROOT / p).read_text(encoding="utf-8")
    def write(p, s):
        (ROOT / p).write_text(s, encoding="utf-8")
    base = read("services/roadside-assistance.html")
    for d in DATA:
        write(path(d).lstrip("/"), render(base,d))
    marker = '<section class="section soft" id="reviews">'
    for p in ("index.html", "services/index.html"):
        write(p, one(read(p), marker, CARDS + marker))
    h = "<h2>Mississauga neighbourhoods we cover</h2>"
    write("towing-mississauga.html", one(read("towing-mississauga.html"), h, "<h2>Specific roadside services</h2>\n" + LINKS + "\n" + h))
    h = "<h2>Battery boost (jump start)</h2>"
    write("services/roadside-assistance.html", one(base, h, "<h2>Choose the roadside help you need</h2>\n" + LINKS + "\n" + h))
    changed = {"/", "/towing-mississauga.html", "/services/roadside-assistance.html"}
    sm = re.sub(
        r'(<loc>https://abrprotowing\.com(/[^<]*)</loc><lastmod>)([^<]+)',
        lambda m: m.group(1) + max(m.group(3), DATE) if m.group(2) in changed else m.group(0),
        read("sitemap.xml"),
    )
    sm = one(sm, "</urlset>", "".join(f'  <url><loc>{DOMAIN}{path(d)}</loc><lastmod>{d.get("updated", SERVICE_DATE)}</lastmod></url>\n' for d in DATA) + "</urlset>")
    write("sitemap.xml", sm)
    write("llms.txt", one(read("llms.txt"), "\n## Key pages", "\n" + "\n".join(f'- [{d["name"]}]({DOMAIN}{path(d)}): {d["short"]}' for d in DATA) + "\n\n## Key pages"))
