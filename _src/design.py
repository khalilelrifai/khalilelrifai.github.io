"""Shared design: business facts, navigation structure and page components.

Page text lives in build.py, specialty.py, local_seo.json and commercial_offers.py.
Colours, type and spacing live in css/site.css. Behaviour lives in js/site.js.
"""
import datetime
import html
import json
from pathlib import Path

import commercial_offers
import local_seo
import specialty
import towing_rates

ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "_src/site.json").read_text(encoding="utf-8"))
e = html.escape

NAME = S["name"]
BRAND_NAME, BRAND_SEPARATOR, BRAND_DETAIL = NAME.partition(" - ")
DOMAIN = S["domain"].rstrip("/")
TEL = "tel:" + S["phone_e164"]
SMS = "sms:" + S["phone_e164"]
PHONE = S["phone_display"]
EMAIL = S["email"]
CITY = S["city"]
AREAS = S["service_areas"]
OTHER_AREAS = [a for a in AREAS if a != CITY]
GBP = S.get("gbp_url", "")
GBP_SHARE = S.get("gbp_owner_share_url", "")
GBP_REVIEW = S.get("gbp_review_url", "")
CERTIFICATE_NUMBER = "TO-230-263-512"
DISCLOSURE = towing_rates.PATH + "#ontario-maximums"  # Straight to the certificate and maximum rates.

SERVICE_NAMES = {
    "emergency-towing": "Emergency Towing",
    "roadside-assistance": "Roadside Assistance",
    "accident-recovery": "Accident Recovery",
    "vehicle-transport": "Vehicle Transport & Long-Distance Towing",
    **{d["slug"]: d["name"] for d in local_seo.DATA},
    **{path.rsplit("/", 1)[-1].removesuffix(".html"): g["name"] for path, g in specialty.GUIDES.items()},
}
# Shorter labels for menus and lists, where the full name would wrap.
SHORT_NAMES = {
    "vehicle-transport": "Vehicle Transport",
    "battery-boost": "Battery Boost",
    "car-lockout": "Car Lockout",
    "winch-out-recovery": "Winch-Out Recovery",
    "fuel-delivery": "Fuel Delivery",
    "underground-towing": "Underground Garage",
}
SERVICE_ICONS = {
    "emergency-towing": "tow", "roadside-assistance": "wrench", "accident-recovery": "crash",
    "vehicle-transport": "route", "battery-boost": "battery", "car-lockout": "key",
    "flat-tire-change": "tire", "underground-towing": "garage", "flatbed-towing": "flatbed",
    "winch-out-recovery": "stuck", "fuel-delivery": "fuel", "motorcycle-towing": "motorcycle",
}
# One grouping for the menu, homepage and service directory. Every service page belongs to one group.
SERVICE_GROUPS = (
    ("towing", "Towing services", ("emergency-towing", "flatbed-towing")),
    ("roadside", "Roadside assistance", ("roadside-assistance", "battery-boost", "car-lockout", "flat-tire-change", "fuel-delivery")),
    ("specialized", "Specialized towing", ("underground-towing", "motorcycle-towing")),
    ("recovery", "Recovery and transport", ("accident-recovery", "winch-out-recovery", "vehicle-transport")),
)
GROUP_TEXT = {
    "towing": "Cars, SUVs, minivans and light trucks that broke down or won’t start, taken to your home, mechanic, dealer or body shop.",
    "roadside": "Dead battery, flat tire, empty tank or keys locked inside. Often we can fix it on the spot so you can drive away.",
    "specialized": "Cars in condo and plaza garages, and motorcycles that can’t be ridden.",
    "recovery": "After a collision, out of snow or mud, or on a planned trip across the GTA or Ontario.",
}
# What a stranded driver would say, and the page that answers it.
PROBLEMS = (
    ("I need a tow truck", "emergency-towing"),
    ("My car won’t start", "battery-boost"),
    ("I’m locked out", "car-lockout"),
    ("I have a flat tire", "flat-tire-change"),
    ("I ran out of fuel", "fuel-delivery"),
    ("My vehicle is stuck", "winch-out-recovery"),
    ("I’m parked underground", "underground-towing"),
    ("I need a flatbed", "flatbed-towing"),
)
# The next pages a visitor is likely to need from each service page.
RELATED = {
    "emergency-towing": ("roadside-assistance", "flatbed-towing", "accident-recovery", "underground-towing"),
    "roadside-assistance": ("emergency-towing", "winch-out-recovery", "underground-towing", "vehicle-transport"),
    "accident-recovery": ("emergency-towing", "flatbed-towing", "vehicle-transport", "motorcycle-towing"),
    "vehicle-transport": ("flatbed-towing", "motorcycle-towing", "underground-towing", "emergency-towing"),
    "battery-boost": ("roadside-assistance", "car-lockout", "flat-tire-change", "emergency-towing"),
    "car-lockout": ("roadside-assistance", "battery-boost", "flat-tire-change", "emergency-towing"),
    "flat-tire-change": ("roadside-assistance", "battery-boost", "car-lockout", "emergency-towing"),
    "underground-towing": ("roadside-assistance", "battery-boost", "flatbed-towing", "emergency-towing"),
    "flatbed-towing": ("vehicle-transport", "underground-towing", "motorcycle-towing", "accident-recovery"),
    "winch-out-recovery": ("roadside-assistance", "emergency-towing", "accident-recovery", "flatbed-towing"),
    "fuel-delivery": ("roadside-assistance", "battery-boost", "car-lockout", "emergency-towing"),
    "motorcycle-towing": ("flatbed-towing", "vehicle-transport", "underground-towing", "accident-recovery"),
}
REGIONS = (
    ("Peel", ("Mississauga", "Brampton")),
    ("Toronto", ("Toronto", "Etobicoke")),
    ("Halton", ("Oakville", "Milton", "Burlington", "Halton Hills")),
    ("York", ("Vaughan",)),
)
if sorted(a for _, cities in REGIONS for a in cities) != sorted(AREAS):
    raise ValueError("REGIONS must list every service area once")
if sorted(s for *_, slugs in SERVICE_GROUPS for s in slugs) != sorted(SERVICE_NAMES):
    raise ValueError("SERVICE_GROUPS must list every service page once")


def service_path(slug):
    return f"/services/{slug}.html"


def short_name(slug):
    return SHORT_NAMES.get(slug, SERVICE_NAMES[slug])


def area_slug(city):
    return city.lower().replace(" ", "-")


def area_href(city):
    return f"/towing-{area_slug(city)}.html"


# ------------------------------------------------------------------ icons
# Drawn on one 24 px grid with one line weight. Tabler Icons (MIT licence), except tow, flatbed and stuck, drawn for ABR.
ICONS = {
    "tow": '<circle cx="6.5" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/><path d="M4.5 17.5H3v-4.2l1.9-4.1h4.2v4.3H21v4h-2M15 17.5H8.5M11.2 13.5 18.5 5v3.1a1.35 1.35 0 1 1-1.35 1.35"/>',
    "flatbed": '<circle cx="6" cy="18.5" r="1.9"/><circle cx="17.8" cy="18.5" r="1.9"/><path d="M4.1 18.5H2v-3h13.2v3H7.9M15.2 15.5V9.8h3.4l3.4 3.9v4.8h-2.3M15.9 18.5h-.7M3 12.6v-2l1.7-.7 1.6-2.4h3.6l2 2.5 1.3.6v2z"/>',
    "stuck": '<g transform="rotate(-14 12 11)"><path d="M4.6 14.6H3v-3.2l2.2-.9 2.4-3.6h6l3.4 3.7 3.6 1v3h-1.7M15 14.6H8.6"/><circle cx="6.6" cy="14.7" r="1.9"/><circle cx="17" cy="14.7" r="1.9"/></g><path d="M2 20.3c1.7 0 1.7-1.3 3.4-1.3s1.7 1.3 3.3 1.3 1.7-1.3 3.4-1.3 1.7 1.3 3.3 1.3 1.7-1.3 3.4-1.3 1.7 1.3 3.2 1.3"/>',
    "battery": '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM6 5V3M18 3v2M6.5 12h3M14.5 12h3M16 10.5v3"/>',
    "key": '<path d="m16.555 3.843 3.602 3.602a2.877 2.877 0 0 1 0 4.069l-2.643 2.643a2.877 2.877 0 0 1-4.069 0l-.301-.301-6.558 6.558a2 2 0 0 1-1.239.578L5.172 21H4a1 1 0 0 1-.993-.883L3 20v-1.172a2 2 0 0 1 .467-1.284l.119-.13L4 17h2v-2h2v-2l2.144-2.144-.301-.301a2.877 2.877 0 0 1 0-4.069l2.643-2.643a2.877 2.877 0 0 1 4.069 0M15 9h.01"/>',
    "tire": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M3 12h6M15 12h6M13.6 9.4 17 4.6M10.4 14.6 7 19.4M7 4.6l3.4 4.8M13.6 14.6l3.4 4.8"/>',
    "fuel": '<path d="M14 11h1a2 2 0 0 1 2 2v3a1.5 1.5 0 0 0 3 0V9l-3-3M4 20V6a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v14M3 20h12M18 7v1a1 1 0 0 0 1 1h1M4 11h10"/>',
    "garage": '<circle cx="7" cy="20" r="2"/><circle cx="17" cy="20" r="2"/><path d="M5 20H3v-6l2-5h9l4 5h1a2 2 0 0 1 2 2v4h-2M15 20H9M3 14h15M12 14V9M3 6l9-4 9 4"/>',
    "motorcycle": '<circle cx="5" cy="16" r="3"/><circle cx="19" cy="16" r="3"/><path d="M7.5 14h5l4-4H6M7.5 14l4-4M13 6h2l1.5 3 2 4"/>',
    "crash": '<circle cx="10" cy="17" r="2"/><path d="m7 6 4 5h1a2 2 0 0 1 2 2v4h-2M8 17H3M3 11h8M5 11V6M7 6H3M14 8V6M19 12h2M17.5 15.5 19 17M17.5 8.5 19 7"/>',
    "route": '<circle cx="5" cy="19" r="2"/><circle cx="19" cy="5" r="2"/><path d="M11 19h5.5a3.5 3.5 0 0 0 0-7h-8a3.5 3.5 0 0 1 0-7H13"/>',
    "wrench": '<path d="M7 10h3V7L6.5 3.5a6 6 0 0 1 8 8l6 6a2 2 0 0 1-3 3l-6-6a6 6 0 0 1-8-8z"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "text": '<path d="M8 9h8M8 13h6M18 4a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-5l-5 3v-3H6a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3z"/>',
    "clock": '<path d="M3 12a9 9 0 0 0 5.998 8.485M21 12a9 9 0 1 0-18 0M12 7v5M12 15h2a1 1 0 0 1 1 1v1a1 1 0 0 1-1 1h-1a1 1 0 0 0-1 1v1a1 1 0 0 0 1 1h2M18 15v2a1 1 0 0 0 1 1h1M21 15v6"/>',
    "star": '<path d="m12 17.75-6.172 3.245 1.179-6.873-5-4.867 6.9-1L12 2l3.086 6.253 6.9 1-5 4.867 1.179 6.873z"/>',
    "certificate": '<circle cx="15" cy="15" r="3"/><path d="M13 17.5V22l2-1.5 2 1.5v-4.5M10 19H5a2 2 0 0 1-2-2V7c0-1.1.9-2 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-1 1.73M6 9h12M6 12h3M6 15h2"/>',
    "receipt": '<path d="M5 21V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-3-2-2 2-2-2-2 2-2-2zM9 7h6M9 11h6M13 15h2"/>',
    "pin": '<circle cx="12" cy="11" r="3"/><path d="m17.657 16.657-4.243 4.243a2 2 0 0 1-2.827 0l-4.244-4.243a8 8 0 1 1 11.314 0"/>',
    "mail": '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM3 7l9 6 9-6"/>',
    "alert": '<path d="M12 9v4M10.363 3.591 2.257 17.125a1.914 1.914 0 0 0 1.636 2.871h16.214a1.914 1.914 0 0 0 1.636-2.87L13.637 3.59a1.914 1.914 0 0 0-3.274 0M12 16h.01"/>',
    "check": '<path d="m5 12 5 5L20 7"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="12" cy="12" r="3.5"/><path d="M17 7v.01"/>',
    "facebook": '<path d="M7 10v4h3v7h4v-7h3l1-4h-4V8a1 1 0 0 1 1-1h3V3h-3a5 5 0 0 0-5 5v2z"/>',
    "tiktok": '<path d="M21 7.917v4.034A9.948 9.948 0 0 1 16 10v4.5a6.5 6.5 0 1 1-8-6.326V12.5a2.5 2.5 0 1 0 4 2V3h4.083A6.005 6.005 0 0 0 21 7.917"/>',
}


def icon(name, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


GOOGLE_G = (
    '<svg class="google-g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/>'
    '<path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/>'
    '<path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/>'
    '<path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>'
)


# ------------------------------------------------------------------ actions
def call_btn(cls="btn btn-call", label=None):
    return f'<a class="{cls}" href="{TEL}">{icon("phone")}<span>{label or f"Call {PHONE}"}</span></a>'


def text_btn(cls="btn btn-line", label="Text us"):
    return f'<a class="{cls}" href="{SMS}">{icon("text")}<span>{label}</span></a>'


def actions(first=False):
    """The call and text pair. `first` marks the pair the phone bar waits for."""
    marker = " data-first-contact" if first else ""
    return (
        f'<div class="btn-row actions"{marker}>'
        f'<a class="btn btn-call btn-two" href="{TEL}">{icon("phone")}<span><b>Call now</b> <small>{PHONE}</small></span></a>'
        f'<a class="btn btn-line btn-two" href="{SMS}">{icon("text")}<span><b>Text us</b> <small>your location</small></span></a></div>'
    )


def plate():
    return f'<span class="plate">{CERTIFICATE_NUMBER}</span>'


# ------------------------------------------------------------------ dates and ratings
def fmt_date(value):
    try:
        if len(value) == 7:
            return datetime.datetime.strptime(value, "%Y-%m").strftime("%B %Y")
        return datetime.datetime.strptime(value, "%Y-%m-%d").strftime("%B %-d, %Y")
    except ValueError:
        return e(value)


def rating_text():
    """Visible, dated rating line. Returns empty text when no snapshot has been checked."""
    r = S.get("google_review_snapshot") or {}
    if not all(r.get(k) for k in ("rating", "count", "checked")):
        return "", ""
    return f'Rated {e(r["rating"])} out of 5 from {int(r["count"])} Google reviews', f'as of {fmt_date(r["checked"])}'


RATING, RATING_DATE = rating_text()
# Stays on the page when Google's reviews can't load, so it links to them. js/google-reviews.js removes it when they do.
RATING_LINE = (f'<p class="review-snapshot"><a href="{e(GBP or GBP_SHARE)}" target="_blank" rel="noopener"><strong>{RATING}</strong></a> {RATING_DATE}</p>'
               if RATING else "")


# ------------------------------------------------------------------ photos
PHOTOS = {Path(i["src"]).stem: i for i in S.get("gallery", [])}


def photo_img(photo, sizes, *, lazy=True):
    src = photo["src"]
    small = src.removesuffix(".webp") + "-640.webp"
    load = 'loading="lazy" decoding="async"' if lazy else 'decoding="async"'
    return (f'<img src="{e(src)}" srcset="{e(small)} 640w, {e(src)} {photo["w"]}w" sizes="{sizes}" alt="{e(photo["alt"])}"'
            f' width="{photo["w"]}" height="{photo["h"]}" {load}>')


def page_photo(path):
    """The job photo assigned to a page in site.json, or None."""
    return next((i for i in PHOTOS.values() if path in i.get("pages", [])), None)


def gallery_section():
    shown = [i for i in PHOTOS.values() if not i.get("page_only")]
    if not shown:
        return ""
    items = "".join(
        f'<li><a href="{e(i["src"])}" data-photo>{photo_img(i, "(min-width: 1240px) 290px, (min-width: 700px) 24vw, 45vw")}</a></li>'
        for i in shown)
    return f"""
<section class="section" id="photos" aria-labelledby="photos-title">
  <div class="wrap">
    <div class="section-head"><h2 id="photos-title">Our trucks &amp; recent tows</h2>
    <p>ABR’s own photos, not stock pictures. Select one to see it larger.</p></div>
    <ul class="photos">{items}</ul>
  </div>
</section>"""


# ------------------------------------------------------------------ text blocks
def faq_block(faqs):
    items = "".join(f"<details><summary>{e(q)}</summary><div><p>{a}</p></div></details>" for q, a in faqs)
    return f'<div class="faq">{items}</div>'


def glance(rows):
    items = "".join(f"<div><dt>{e(k)}</dt><dd>{v}</dd></div>" for k, v in rows)
    return f'<dl class="glance">{items}</dl>'


def city_links(cities):
    """'A, B and C' with a link on each city, for use inside a sentence."""
    links = [f'<a href="{area_href(a)}">{e(a)}</a>' for a in cities]
    return ", ".join(links[:-1]) + (" and " if len(links) > 1 else "") + links[-1]


# ------------------------------------------------------------------ services and areas
def problem_tiles():
    items = "".join(
        f'<li><a href="{service_path(slug)}">{icon(SERVICE_ICONS[slug])}<span>{e(phrase)}</span></a></li>'
        for phrase, slug in PROBLEMS)
    return f'<ul class="problems">{items}</ul>'


def help_panel():
    """City pages: the eight problems, first on phones and beside the text on wide screens."""
    return f'<aside class="aside" aria-label="Get help with"><div class="panel"><h2>Get help with</h2>{problem_tiles()}</div></aside>'


def service_groups():
    """All service links by group. On phones js/site.js turns each heading into a button."""
    out = ""
    for key, title, slugs in SERVICE_GROUPS:
        links = "".join(f'<li><a href="{service_path(s)}">{e(SERVICE_NAMES[s])}</a></li>' for s in slugs)
        anchor = ' id="roadside-help"' if key == "roadside" else ""  # An address from an earlier version.
        out += f'<div class="fold"{anchor}><h3>{e(title)}</h3><div class="fold-body"><p>{e(GROUP_TEXT[key], quote=False)}</p><ul>{links}</ul></div></div>'
    return f'<div class="service-groups">{out}</div>'


def service_rows(slugs, summaries):
    """Compact service links with one line of explanation each."""
    items = "".join(
        f'<li><a href="{service_path(s)}">{icon(SERVICE_ICONS[s])}<span><b>{e(SERVICE_NAMES[s])}</b> <small>{summaries[s]}</small></span></a></li>'
        for s in slugs)
    return f'<ul class="rows">{items}</ul>'


def related_panel(slug, summaries):
    return (f'<div class="panel related"><h2>Other services</h2>{service_rows(RELATED[slug], summaries)}'
            '<p class="section-more"><a href="/services/">View all services</a></p></div>')


def area_items(cities):
    return "".join(f'<li><a href="{area_href(a)}">{e(a)}</a></li>' for a in cities)


def area_tiles(cities):
    return f'<ul class="tiles">{area_items(cities)}</ul>'


# ------------------------------------------------------------------ page blocks
def crumbs(trail):
    items = "".join(
        f'<li aria-current="page">{label}</li>' if i == len(trail) - 1 else f'<li><a href="{href}">{label}</a></li>'
        for i, (label, href) in enumerate(trail))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{items}</ol></nav>'


def trust_line():
    """24/7 and the Google rating under the buttons of every inner page. The dated figure is on the page it links to."""
    r = S.get("google_review_snapshot") or {}
    rating = f' <a href="/reviews.html"><span class="stars" aria-hidden="true">★</span> {e(r["rating"])} from {int(r["count"])} Google reviews</a>' if RATING else ""
    return f'<p class="hero-line"><b>24/7 dispatch</b>{rating}</p>'


def page_hero(trail, h1, lead, buttons=True, photo=None, caption="", panel=""):
    """The header of an inner page: a photo of the job, or a panel with what to have ready."""
    figure = panel
    if photo:
        caption = caption or e(photo["caption"], quote=False)
        # "crop" in site.json keeps the vehicle in view when a phone shows only a strip of the photo.
        crop = f' crop-{photo["crop"]}' if photo.get("crop") else ""
        figure = f'<figure class="page-photo{crop}">{photo_img(photo, "(min-width: 900px) 450px, 213px", lazy=False)}<figcaption>{caption}</figcaption></figure>'
    return f"""
<section class="page-hero{' has-photo' if photo else ' has-panel' if panel else ''}">
  <div class="wrap">
    <div class="page-hero-copy">
      {crumbs(trail)}
      <h1>{h1}</h1>
      <p class="lead">{lead}</p>
      {actions(first=True) + trust_line() if buttons else ""}
    </div>
    {figure}
  </div>
</section>"""


QUOTE_TEXT = ("Call or text with your pickup location, vehicle and the help you need. For towing, include your destination. "
              "We confirm the total before you approve dispatch.")


def closing(title="Need a tow right now?", sub=QUOTE_TEXT, quotes=True, anchor="commercial-pricing"):
    """The last block on a page. The anchor keeps in-page addresses from earlier versions working."""
    cost = f'<a href="{commercial_offers.PATH}">See what affects your quote</a>' if quotes else ""
    return f"""
<section class="closing" id="{anchor}" aria-label="Contact dispatch">
  <div class="wrap">
    <div><h2>{title}</h2><p>{sub}</p></div>
    <div>{actions()}
    <p class="closing-links"><a href="/contact.html#request">Request a quote online</a>{cost}</p></div>
  </div>
</section>"""


def google_buttons():
    out = ""
    if GBP or GBP_SHARE:
        out += f'<a class="btn btn-line" href="{e(GBP or GBP_SHARE)}" target="_blank" rel="noopener">{GOOGLE_G}<span>View our Google profile</span></a>'
    if GBP_REVIEW:
        out += f'<a class="btn btn-line" href="{e(GBP_REVIEW)}" target="_blank" rel="noopener">{icon("star")}<span>Leave us a review</span></a>'
    return f'<div class="btn-row">{out}</div>' if out else ""


def live_reviews(layout="row"):
    """Google's reviews, fetched when the panel comes near the screen. Their text is never stored in this site."""
    review = S.get("google_reviews", {})
    if not (review.get("enabled") and review.get("place_id")):
        return ""
    return (f'<div class="live-reviews" data-place="{e(review["place_id"])}" data-layout="{layout}">'
            '<button class="btn btn-line" type="button">Load Google reviews</button>'
            '<p role="status" aria-live="polite"></p><div class="google-results"></div></div>')


def reviews_section():
    return f"""
<section class="section soft" id="reviews" aria-labelledby="reviews-title">
  <div class="wrap">
    <div class="section-head"><h2 id="reviews-title">What {CITY} and GTA drivers say</h2>{RATING_LINE}</div>
    {live_reviews()}
    <p class="section-more"><a href="/reviews.html">Read more reviews</a>{f'<a href="{e(GBP_REVIEW)}" target="_blank" rel="noopener">Leave us a review</a>' if GBP_REVIEW else ""}</p>
  </div>
</section>"""


def tow_form(heading="Request a tow or a quote"):
    groups = "".join(
        f'<optgroup label="{e(title)}">' + "".join(f"<option>{e(SERVICE_NAMES[s])}</option>" for s in slugs) + "</optgroup>"
        for _, title, slugs in SERVICE_GROUPS)
    return f"""
<div class="form-card" id="request">
  <h2>{heading}</h2>
  <p>Use this form for planned tows or non-urgent quotes. <strong>Need help now? Call dispatch.</strong></p>
  <form class="tow-form" action="https://formsubmit.co/{EMAIL}" method="POST">
    <input type="hidden" name="_subject" value="New tow request — {e(NAME)} website">
    <input type="hidden" name="_next" value="{DOMAIN}/thank-you.html">
    <input type="hidden" name="_template" value="table">
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="form-grid">
      <div><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
      <div><label for="f-phone">Phone number</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" pattern="([^0-9]*[0-9]){{10,}}[^0-9]*" title="A phone number with area code, so we can call you back" required></div>
      <div><label for="f-service">Service</label><select id="f-service" name="service"><option>Other / not sure</option>{groups}</select></div>
      <div><label for="f-where">Pickup location</label><input id="f-where" name="pickup_location" placeholder="Local street address or intersection"></div>
      <div><label for="f-to">Drop-off (if towing)</label><input id="f-to" name="dropoff_location" placeholder="Home, mechanic, dealer, body shop…"></div>
      <div><label for="f-email">Email (optional)</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
      <div class="full"><label for="f-msg">Vehicle and details</label><textarea id="f-msg" name="message" placeholder="Year, make, model, whether it rolls, and the date you need"></textarea></div>
      <div class="full"><button class="btn btn-call btn-block" type="submit">Send request</button>
      <p class="form-note">We reply by phone or text. See our <a href="/privacy.html">privacy note</a>.</p></div>
    </div>
  </form>
</div>"""


# ------------------------------------------------------------------ header, footer and phone bar
LOGO = '<img class="brand-logo" src="/img/abr-pro-logo.webp" width="48" height="48" alt="">'
BRAND = (f'{LOGO}<span>{e(BRAND_NAME)} <small><span class="sr-only">{e(BRAND_SEPARATOR.strip())} </span>{e(BRAND_DETAIL)}</small></span>'
         if BRAND_DETAIL else f"{LOGO}<span>{e(NAME)}</span>")


def company_links(rates, quotes):
    links = [("/about.html", "Our Company"), ("/about.html#photos", "Our Work")]
    if quotes:
        links.append((commercial_offers.PATH, "Towing Quotes"))
    if rates:
        links.append((DISCLOSURE, "Ontario Operator Information & Maximum Rates"))
    return links


def link_list(links):
    return "<ul>" + "".join(f'<li><a href="{href}">{e(label)}</a></li>' for href, label in links) + "</ul>"


def header(path, active, rates, quotes):
    def top(href, label):
        current = ' aria-current="page"' if href == path else ' aria-current="true"' if href == active else ""
        return f'<a href="{href}"{current}>{label}</a>'

    def menu(key, href, label, body, wide=True):
        return (f'<li class="has-menu">{top(href, label)}'
                f'<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu-{key}" aria-label="{label} menu">{icon("chevron")}</button>'
                f'<div class="menu{" menu-wide" if wide else ""}" id="menu-{key}">{body}</div></li>')

    def group(title, links):
        return f'<div class="menu-group"><p>{e(title)}</p>{link_list(links)}</div>'

    services = "".join(group(title, [(service_path(s), short_name(s)) for s in slugs]) for _, title, slugs in SERVICE_GROUPS)
    areas = "".join(group(region, [(area_href(a), a) for a in cities]) for region, cities in REGIONS)
    return f"""<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/">{BRAND}</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav">{icon("menu")}{icon("close")}<span>Menu</span></button>
    <nav class="nav" id="nav" aria-label="Main">
      <ul class="nav-list">
        <li>{top("/", "Home")}</li>
        {menu("services", "/services/", "Services", services + '<a class="menu-all" href="/services/">View all services</a>')}
        {menu("areas", "/service-areas.html", "Service Areas", areas + '<a class="menu-all" href="/service-areas.html">View all service areas</a>')}
        <li>{top("/reviews.html", "Reviews")}</li>
        {menu("about", "/about.html", "About", link_list(company_links(rates, quotes)), wide=False)}
        <li>{top("/contact.html", "Contact")}</li>
      </ul>
    </nav>
    <a class="btn btn-call header-call" href="{TEL}">{icon("phone")}<span><span class="sr-only">Call </span>{PHONE}</span></a>
  </div>
</header>"""


def footer(rates, quotes, year):
    social = "".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener" aria-label="{k.title()}">{icon(k)}</a>'
        for k, u in S.get("social", {}).items() if u)
    if GBP or GBP_SHARE:
        social += f'<a href="{e(GBP or GBP_SHARE)}" target="_blank" rel="noopener" aria-label="Google Business Profile">{GOOGLE_G}</a>'
    services = link_list([(service_path(s), name) for s, name in SERVICE_NAMES.items()])
    areas = link_list([(area_href(a), f"Towing {a}") for a in AREAS])
    company = link_list([("/about.html", "About us"), ("/reviews.html", "Reviews"), ("/contact.html", "Contact"),
                         ("/contact.html#request", "Request a tow")]
                        + ([(commercial_offers.PATH, "Towing costs and quotes")] if quotes else []))
    disclosure = f'<ul class="disclosure">{towing_rates.FOOTER_LINK}</ul>' if rates else ""
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="/">{BRAND}</a>
        <p>Towing and roadside assistance in {CITY}, Ontario, and authorized GTA locations. Dispatch 24/7, including holidays.</p>
        <p class="footer-contact"><a class="footer-phone" href="{TEL}">{PHONE}</a> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <div class="socials">{social}</div>
      </div>
      <div class="fold footer-services"><h2>Services</h2><div class="fold-body">{services}</div></div>
      <div class="fold"><h2>Service areas</h2><div class="fold-body">{areas}</div></div>
      <div class="fold"><h2>Company</h2><div class="fold-body">{company}</div></div>
    </div>
    <div class="operator">
      <div>{plate()}{disclosure}</div>
      <p>Service and equipment availability depend on your pickup and vehicle. Services are available within our authorized operating areas. Restricted towing zones are excluded. <a href="https://www.ontario.ca/page/tow-zone-program">Ontario Tow Zone Program</a>.</p>
    </div>
    <div class="footer-bottom">
      <span>&copy; {year} {e(NAME)}. All rights reserved.</span>
      <nav aria-label="Legal"><a href="/privacy.html">Privacy</a><a href="/sitemap.xml">Sitemap</a></nav>
    </div>
  </div>
</footer>"""


def callbar(waits):
    """Phone contact bar. It waits below the screen while the page's own call and text pair is visible."""
    return f"""<nav class="callbar{' waits' if waits else ''}" aria-label="Quick contact">
  <a class="btn btn-call" href="{TEL}">{icon("phone")}<span>Call now</span></a>
  <a class="btn btn-light" href="{SMS}">{icon("text")}<span>Text us</span></a>
</nav>"""
