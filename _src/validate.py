"""Check generated site without third-party dependencies."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "_src/site.json").read_text())
DOMAIN = S["domain"]
PROHIBITED = re.compile(r"\b(?:highways?|QEW|Gardiner|shoulders?|401|403|410|407|427)\b", re.I)
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings=[]; self.links=[]; self.canonical=[]; self.ids=[]; self.h1=0; self.title=""; self.in_title=False
        self.meta={}; self.schema=[]; self.in_schema=False; self.raw=""; self.text=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"): self.headings.append(int(tag[1]))
        if tag=="h1": self.h1+=1
        if tag=="title": self.in_title=True
        if a.get("id"): self.ids.append(a["id"])
        if tag=="link" and a.get("rel")=="canonical": self.canonical.append(a.get("href"))
        if tag=="meta" and a.get("name"): self.meta[a["name"]]=a.get("content","")
        for k in ("href","src"):
            if a.get(k,"").startswith("/") and not a[k].startswith("//"): self.links.append(a[k])
        if tag=="script" and a.get("type")=="application/ld+json": self.in_schema=True; self.raw=""
    def handle_endtag(self,tag):
        if tag=="title": self.in_title=False
        if tag=="script" and self.in_schema: self.schema.append(json.loads(self.raw)); self.in_schema=False
    def handle_data(self,d):
        if self.in_title: self.title+=d
        if self.in_schema: self.raw+=d
        else: self.text.append(d)
def parse(p):
    page=Page(); page.feed(p.read_text()); return page
def target(path):
    p=ROOT / unquote(path.lstrip("/"))
    return p / "index.html" if p.is_dir() else p
pages=[p for p in ROOT.glob("*.html")]+list((ROOT/"services").glob("*.html"))
parsed={p:parse(p) for p in pages}
offers=json.loads((ROOT/"_src/commercial_offers.json").read_text())
if not offers.get("publication_enabled"):
    # The Ontario disclosure is independent of customer quotes.
    amount=re.compile(r"\$\s*\d|\b\d+(?:\.\d+)?\s*CAD\b|\bstarting (?:from|at|price|rate)\b", re.I)
    for p,page in parsed.items():
        if p==ROOT/"towing-rates.html":
            continue
        markup=p.read_text()
        assert "commercial-amount" not in markup and not amount.search(markup), (p,"unexpected advertised price")
        assert not re.search(r'"(?:price|priceRange|lowPrice|highPrice|priceSpecification)"\s*:', json.dumps(page.schema)), (p,"unexpected price in schema")
sitemap=ET.parse(ROOT/"sitemap.xml")
urls=[e.text for e in sitemap.findall(".//{*}loc")]
assert len(urls)==len(set(urls)) and len(urls)>=10
titles=set(); descriptions=set()
# Every service page must be reachable from the shared footer and named in the business catalogue.
service_urls={u for u in urls if urlsplit(u).path.startswith("/services/") and u.endswith(".html")}
for url in urls:
    assert url.startswith(DOMAIN+"/"),url
    p=target(urlsplit(url).path); page=parsed[p]
    assert page.canonical==[url],(p,page.canonical)
    assert "noindex" not in page.meta.get("robots",""),p
    assert page.h1==1,(p,page.h1)
    assert all(b <= a + 1 for a, b in zip(page.headings, page.headings[1:])), p
    assert page.title not in titles and page.title,p
    titles.add(page.title)
    desc=page.meta.get("description","")
    assert desc and desc not in descriptions,p
    descriptions.add(desc)
    assert page.schema,p
    entities=[e for graph in page.schema for e in graph.get("@graph",[]) if e.get("@id")==DOMAIN+"/#business"]
    assert len(entities)==1,p
    entity=entities[0]
    assert entity["name"]==S["name"] and "geo" not in entity and "aggregateRating" not in entity and "priceRange" not in entity,p
    assert entity["telephone"]==S["phone_schema"],p
    assert entity["address"]["addressLocality"]=="Mississauga",p
    assert "Restricted towing zones are excluded." in p.read_text(),p
    footer=p.read_text().split('<footer class="site-footer">',1)[1].split("</footer>",1)[0]
    missing=[u for u in service_urls if f'href="{urlsplit(u).path}"' not in footer]
    assert not missing,(p,"service missing from footer",missing)
    catalogue={i["itemOffered"]["url"] for i in entity["hasOfferCatalog"]["itemListElement"]}
    assert catalogue==service_urls,(p,"catalogue differs from service pages",catalogue^service_urls)
for p,page in parsed.items():
    assert len(page.ids)==len(set(page.ids)),(p,"duplicate id")
    for raw in page.links:
        u=urlsplit(raw); t=target(u.path)
        assert t.exists(),(p,raw)
        if u.fragment and t in parsed: assert unquote(u.fragment) in parsed[t].ids,(p,raw)
    # Check customer-visible copy, descriptions, and structured data; not numerical SVG geometry.
    for content in [" ".join(page.text), page.meta.get("description",""), json.dumps(page.schema,ensure_ascii=False)]:
        # JSON-LD has no highway references; phone numbers or street numbers are not matched here.
        assert not PROHIBITED.search(content),(p,PROHIBITED.search(content).group() if PROHIBITED.search(content) else "")
assert "abrprotowing.com"==(ROOT/"CNAME").read_text().strip()
robots=(ROOT/"robots.txt").read_text()
for bot in ["Googlebot","Bingbot","OAI-SearchBot"]: assert f"User-agent: {bot}\nAllow: /" in robots,bot
assert "User-agent: GPTBot\nDisallow: /" in robots
assert not PROHIBITED.search((ROOT/"llms.txt").read_text())
for f in [*pages, *(ROOT/n for n in ("css/site.css","sitemap.xml","robots.txt","llms.txt","_src/build.py","_src/site.json"))]:
    assert not re.search(r"^(?:<{7}|>{7}) ", f.read_text(encoding="utf-8"), re.M), f"{f.name}: unresolved merge conflict"
assert (ROOT/"img/abr-pro-logo.webp").read_bytes()[:4]==b"RIFF"
for n in ("roadside-assistance","battery-boost","car-lockout","flat-tire-change","fuel-delivery"):
    assert "Need help right now?" in (ROOT/f"services/{n}.html").read_text(encoding="utf-8"),f"{n}: the closing headline must not ask for a tow"
assert (ROOT/"img/share-cover.jpg").read_bytes()[:3]==b"\xff\xd8\xff" and (ROOT/"img/share-cover.jpg").stat().st_size<300_000,"sharing picture"
def webp_size(path):
    data=path.read_bytes()
    assert data[:4]==b"RIFF" and data[8:12]==b"WEBP",f"{path.name} is not a WebP file"
    if data[12:16]==b"VP8X": return 1+int.from_bytes(data[24:27],"little"),1+int.from_bytes(data[27:30],"little")
    assert data[12:16]==b"VP8 ",f"{path.name}: unexpected WebP type"
    return int.from_bytes(data[26:28],"little")&0x3fff,int.from_bytes(data[28:30],"little")&0x3fff
gallery=json.loads((ROOT/"_src/site.json").read_text(encoding="utf-8"))["gallery"]
used={"img/photos/"+n for i in gallery for n in (Path(i["src"]).name,Path(i["src"]).stem+"-640.webp")}
assert {str(p.relative_to(ROOT)) for p in (ROOT/"img/photos").glob("*")}==used,"img/photos and the gallery list differ"
for i in gallery:
    full=ROOT/i["src"].lstrip("/"); small=full.with_name(full.stem+"-640.webp")
    assert webp_size(full)==(i["w"],i["h"]),f"{full.name}: size in site.json is wrong"
    assert webp_size(small)[0]==640 and small.stat().st_size<60_000 and full.stat().st_size<160_000,f"{full.name}: too heavy"
    assert b"EXIF" not in full.read_bytes()+small.read_bytes(),f"{full.name}: remove camera and location data"
    assert len(i["alt"])>=30,f"{full.name}: describe the photo"
    for page in i["pages"]: assert i["src"] in target(page).read_text(encoding="utf-8"),f"{full.name} is missing from {page}"
for p in [ROOT/"index.html",ROOT/"reviews.html"]:
    assert S["gbp_owner_share_url"] in p.read_text(),p
assert not S.get("google_reviews",{}).get("enabled") or S["google_reviews"].get("place_id")
if S.get("google_reviews",{}).get("enabled"):
    for p in [ROOT/"index.html", ROOT/"reviews.html"]:
        content = p.read_text()
        assert 'class="live-reviews"' in content, p
        assert S["google_reviews"]["place_id"] in content, p
        assert S["gbp_review_url"] in content, p
print(f"PASS: {len(pages)} HTML pages; {len(urls)} sitemap URLs; schema, local links, identity, crawler access, review fallback and restricted-zone regression checks")
