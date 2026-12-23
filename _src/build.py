#!/usr/bin/env python3
"""Static site generator for abrprotowing.com.

Usage:  python3 _src/build.py
Reads _src/site.json and writes every .html page, sitemap.xml, robots.txt and llms.txt
into the repo root. No dependencies beyond the Python standard library.
GitHub Pages (Jekyll) ignores folders that start with "_", so _src/ is never published.

Where things live: design.py holds the page components and menus, areas.py and specialty.py
hold page text, css/site.css holds colours, type and spacing.
"""
import html
import json
import os
import re
import sys

import commercial_offers
import local_seo
import specialty
import towing_rates
from areas import (
    AREA_BLURBS, AREA_HELP, CITY_COVERS, CITY_FAQ, CITY_PHOTO, CITY_PICKUPS, CITY_REPORT, GTA_CITY_PAGES,
    MISSISSAUGA_HOODS, MISSISSAUGA_ROADS, NEARBY, OPERATOR_LOOKUP, REPORT_ANCHOR, REPORTING,
)
from design import (
    AREAS, CERTIFICATE_NUMBER, CITY, DISCLOSURE, DOMAIN, EMAIL, GBP, NAME, OTHER_AREAS, PHONE, PHOTOS, QUOTE_TEXT, RATING, RATING_DATE,
    RATING_LINE, REGIONS, ROOT, S, SERVICE_GROUPS, SERVICE_NAMES, TEL, actions, area_href, area_items, area_slug, area_tiles,
    call_btn, callbar, city_links, closing, crumbs, e, faq_block, fmt_date, footer, gallery_section, glance,
    google_buttons, header, icon, live_reviews, page_hero, page_photo, plate, problem_tiles, help_panel,
    related_panel, reviews_section, service_groups, service_path, service_rows, text_btn, tow_form,
)

TODAY = S.get("content_updated", "2026-11-26")
ASSET_VERSION = "20261223h"
RATES_CONFIG, RATE_GROUPS = towing_rates.load(ROOT)
RATES_PREVIEW = towing_rates.preview_requested("--rates-preview" in sys.argv)
RATES_RELEASED = not RATES_PREVIEW and RATES_CONFIG["publication"] is not None
COMMERCIAL_PREVIEW = RATES_PREVIEW or (
    os.environ.get("CF_PAGES") == "1" and os.environ.get("CF_PAGES_BRANCH") != "main"
)
COMMERCIAL_OFFERS = commercial_offers.load(ROOT, COMMERCIAL_PREVIEW)
CATALOGUE_RELEASE = commercial_offers.catalogue_release(ROOT, COMMERCIAL_PREVIEW)
HAS_RATES = RATES_RELEASED or RATES_PREVIEW
HAS_QUOTES = bool(CATALOGUE_RELEASE or COMMERCIAL_OFFERS)
LOGO_URL = DOMAIN + "/img/abr-pro-logo.webp"
SHARE_URL = DOMAIN + "/img/og-image.jpg"  # The cover, for links shared in chats and on social media.
COVER_ALT = "White ABR PRO TOWING truck with a blue sedan behind it on tow dollies"
H1_NAME = "&nbsp;".join(NAME.split(" ", 3)[:3]) + "&nbsp;" + NAME.split(" ", 3)[3]  # Keeps the name and its dash on one line.


# ------------------------------------------------------------------ service facts
SERVICES = [
    {
        "slug": "emergency-towing",
        "short": "Breakdowns, cars that won't start, local roadside stops — we tow you to your home, mechanic, dealer or body shop.",
        "bullets": ["Cars, SUVs, minivans and light trucks", "Local roadside, driveway and parking-lot pickups", "Delivered to the shop or address you choose"],
    },
    {
        "slug": "roadside-assistance",
        "short": "Dead battery, flat tire or keys locked inside? Often we can fix it on the spot so you can drive away.",
        "bullets": ["Battery boosts (jump starts)", "Flat tire changes with your spare", "Car lockout service"],
    },
    {
        "slug": "accident-recovery",
        "short": "After a collision we clear and secure your vehicle and tow it to a collision centre, body shop or storage you choose.",
        "bullets": ["Careful loading of damaged vehicles", "Tow to a Collision Reporting Centre or body shop", "Photos and paperwork for your insurance claim"],
    },
    {
        "slug": "vehicle-transport",
        "short": "Moving a car across the GTA or across Ontario? We transport non-running and running vehicles safely.",
        "bullets": ["Dealer, auction and private-sale pickups", "Non-running and project cars", "Local and long-distance trips"],
    },
]
# One line about each service, used wherever a service is listed.
SUMMARIES = {
    **{s["slug"]: e(s["short"], quote=False) for s in SERVICES},
    **{d["slug"]: e(d["short"]) for d in local_seo.DATA},
    **{path.rsplit("/", 1)[-1].removesuffix(".html"): e(g["short"]) for path, g in specialty.GUIDES.items()},
}


# ------------------------------------------------------------------ structured data
AREA_SERVED = [{"@type": "Place", "name": "Greater Toronto Area, Ontario, Canada"},
               *({"@type": "City", "name": f"{a}, {S['region']}"} for a in AREAS)]


def faq_schema(faqs):
    def plain(text):
        return html.unescape(re.sub(r"<[^>]+>", "", text))
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faqs
        ],
    }


def breadcrumb_schema(trail):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": html.unescape(label), "item": DOMAIN + href}
            for i, (label, href) in enumerate(trail)
        ],
    }


def business_entity():
    same = [u for u in [GBP] + list(S.get("social", {}).values()) if u]
    ent = {
        "@type": "AutomotiveBusiness",
        "@id": DOMAIN + "/#business",
        "name": NAME,
        "url": DOMAIN + "/",
        "telephone": S["phone_schema"],
        "email": EMAIL,
        "description": f"Towing and roadside assistance in {CITY} and authorized GTA locations. Call or text dispatch 24/7, including holidays. Service and equipment availability depend on the pickup and vehicle.",
        "logo": LOGO_URL,
        "image": LOGO_URL,
        "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": S["region"], "addressCountry": S["country"]},
        "areaServed": AREA_SERVED,
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59",
        }],
        "hasOfferCatalog": {
            "@type": "OfferCatalog", "name": "Towing services",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": name, "url": DOMAIN + service_path(slug)}}
                for slug, name in SERVICE_NAMES.items()
            ],
        },
    }
    if GBP:
        ent["hasMap"] = GBP
    if same:
        ent["sameAs"] = same
    return ent


# ------------------------------------------------------------------ page shell
def layout(path, title, desc, body, schema=None, noindex=False, active=None):
    url = DOMAIN + path
    graph = [
        business_entity(),
        {"@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/", "name": NAME, "publisher": {"@id": DOMAIN + "/#business"}, "inLanguage": "en-CA"},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
         "isPartOf": {"@id": DOMAIN + "/#website"}, "about": {"@id": DOMAIN + "/#business"}, "inLanguage": "en-CA"},
    ] + (schema or [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")
    styles = '<link rel="stylesheet" href="/css/towing-rates.css">\n' if path == towing_rates.PATH else ""
    if path == commercial_offers.PATH:
        styles += commercial_offers.STYLE
        if COMMERCIAL_OFFERS:
            styles += commercial_offers.OFFER_CSS
    return f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.className="js";setTimeout(function(){{if(!window.abrReady)document.documentElement.className=""}},3000)</script>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-image-preview:large'}">
<meta name="theme-color" content="#000000">
<meta name="geo.region" content="CA-ON">
<meta name="geo.placename" content="{CITY}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:locale" content="en_CA">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SHARE_URL}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{COVER_ALT}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/abr-pro-logo.webp" type="image/webp">
<link rel="preload" href="/fonts/overpass-abr.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={ASSET_VERSION}">
{styles}<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{header(path, active, HAS_RATES, HAS_QUOTES)}
<main id="main">
{body}
</main>
{footer(HAS_RATES, HAS_QUOTES, int(TODAY[:4]))}
{callbar(waits="data-first-contact" in body)}
<script src="/js/site.js?v={ASSET_VERSION}" defer onerror="document.documentElement.className=''"></script>
<script src="/js/google-reviews.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ pages
PAGES = []  # (path, file, html, include in sitemap)


def add(path, html_out, sitemap=True):
    PAGES.append((path, path.lstrip("/") + ("index.html" if path.endswith("/") else ""), html_out, sitemap))


def end(*args, **kwargs):
    """The closing contact block, with the quote guide linked only while that page is published."""
    return closing(*args, quotes=HAS_QUOTES, **kwargs)


# ---------- Home
HOME_FAQ = [
    ("How can I get a tow truck near me in Mississauga or the GTA?",
     "We dispatch as soon as you call and give you an honest arrival time on the phone based on where you are, traffic and the time of day. Restricted towing zones are excluded. Call 911 if there is immediate danger."),
    ("How can I compare cheap towing quotes in Mississauga and the GTA?",
     "Looking for affordable towing in Mississauga or the GTA? Compare the total quoted price, towing distance, vehicle type, equipment requirements and applicable charges. Call or text ABR PRO Towing - Roadside Assistance for a competitive upfront quote based on your pickup location, vehicle condition and destination. We'll explain what is included before dispatch and identify any work requiring an on-site assessment."),
    ("Are you really open 24 hours?",
     f"Yes. {NAME} answers calls 24 hours a day, 7 days a week, including nights, weekends and holidays."),
    ("Can you tow my car to my own mechanic or body shop?",
     "Yes. In Ontario you have the right to choose where your vehicle is towed (unless police direct otherwise). We'll take it to your home, your mechanic, your dealership or the body shop your insurer recommends."),
    ("Do you help if I just need a boost, a tire change or a lockout?",
     "Yes. Our <a href=\"/services/roadside-assistance.html\">roadside assistance</a> covers battery boosts, flat tire changes using your spare, and car lockouts — often no tow is needed."),
    ("Which areas do you cover?",
     f"We serve {CITY} and authorized GTA locations, including {', '.join(OTHER_AREAS[:-1])} and {OTHER_AREAS[-1]}. Call to confirm availability for your pickup. See our <a href=\"/service-areas.html\">service areas</a>."),
]


def hero_photo():
    """ABR's own truck, cropped so the door logo and the certificate number stay in view on every screen."""
    return f"""<figure class="hero-photo">
    <picture>
      <source media="(max-width: 899px)" srcset="/img/hero/abr-white-tow-truck-480.webp 480w, /img/hero/abr-white-tow-truck-800.webp 800w" sizes="100vw" width="800" height="429">
      <img src="/img/hero/abr-white-tow-truck-1120.webp" width="1120" height="810" alt="{COVER_ALT}" fetchpriority="high">
    </picture>
    <figcaption>{plate()} <span>Our Ontario certificate number, also on this truck.</span></figcaption>
  </figure>"""


def facts():
    certified = "<b>Ontario-certified operator</b> <small>Certificate and maximum rates</small>"
    if HAS_RATES:
        certified = f'<a href="{DISCLOSURE}">{certified}</a>'
    items = [
        ("clock", "<b>24/7 dispatch</b> <small>Nights, weekends and holidays</small>"),
        ("receipt", "<b>Upfront quote</b> <small>You approve it before we dispatch</small>"),
        ("certificate", certified),
    ]
    return '<ul class="facts">' + "".join(f"<li>{icon(name)}<div>{text}</div></li>" for name, text in items) + "</ul>"


def hero_rating():
    """The dated Google rating, close to the call button."""
    if not RATING:
        return ""
    r = S["google_review_snapshot"]
    return (f'<p class="hero-rating"><a href="#reviews"><span class="stars" aria-hidden="true">★★★★★</span>'
            f'<span><b>{e(r["rating"])}<span class="sr-only"> out of 5</span> from {int(r["count"])} Google reviews</b> '
            f'<small>{RATING_DATE}</small></span></a></p>')


def posts_section():
    posts = S.get("posts", [])
    if not posts:
        return ""
    items = "".join(
        f'<li><time datetime="{e(p["date"])}">{fmt_date(p["date"])}</time><h3>{e(p["title"])}</h3><p>{e(p["text"])}</p></li>'
        for p in posts[:3])
    return f'\n<section class="section" id="updates"><div class="wrap"><h2>Latest updates</h2><ul class="updates">{items}</ul></div></section>'


home_body = f"""
<div class="start">
<section class="hero">
  <div class="hero-copy">
    <div class="hero-title"><h1>24/7 Towing &amp; Roadside Assistance in Mississauga, Oakville &amp; the GTA</h1>
    {hero_rating()}</div>
    <p class="lead">Need a tow or roadside help in Mississauga or the Greater Toronto Area? Call or text with your pickup and vehicle details for an upfront quote and to check availability.</p>
    {actions(first=True)}
  </div>
  {hero_photo()}
</section>

<section class="help" id="services" aria-labelledby="help-title">
  <div class="wrap">
    <h2 id="help-title">What do you need help with?</h2>
    {problem_tiles()}
    <div class="help-notes">
      <p class="help-note">{icon("alert")}<span>Had a collision? If anyone is hurt, call 911 first. Then see <a href="/services/accident-recovery.html">what to do</a> and <a href="{REPORT_ANCHOR}">where to report it</a>.</span></p>
      <p class="help-note">{icon("receipt")}<span>Not urgent? <a href="/contact.html#request">Request a quote online</a>.</span></p>
    </div>
    {service_groups()}
    <p class="section-more"><a href="/services/">View all services</a></p>
  </div>
</section>
<div class="wrap start-facts">{facts()}</div>
</div>

<section class="section" aria-labelledby="steps-title">
  <div class="wrap split">
    <div>
      <h2 id="steps-title">Help on the way in four steps</h2>
      <ol class="steps">
        <li><h3>Call or text</h3><p>Reach us 24/7 at <a href="{TEL}">{PHONE}</a>.</p></li>
        <li><h3>Share your location</h3><p>Tell us where you are, or text a map pin, and where the car needs to go.</p></li>
        <li><h3>Get a price and ETA</h3><p>We quote you up front and give you a realistic arrival time.</p></li>
        <li><h3>We tow or fix it</h3><p>We secure your vehicle and deliver it where you choose, or get you running on the spot.</p></li>
      </ol>
    </div>
    <div class="panel" id="request">
      <h2 id="commercial-pricing">Get an upfront quote</h2>
      <p>{QUOTE_TEXT}</p>
      <ul class="links">
        {f'<li><a href="{commercial_offers.PATH}">See what affects your quote</a></li>' if HAS_QUOTES else ""}
        <li><a href="/contact.html#request">Request a quote online</a></li>
      </ul>
    </div>
  </div>
</section>
{reviews_section()}
{gallery_section()}

<section class="section soft" id="areas" aria-labelledby="areas-title">
  <div class="wrap">
    <h2 id="areas-title">Areas we serve</h2>
    <p>We help drivers in Mississauga and across the GTA, from local streets and residential areas to accessible commercial properties and parking lots. Call to confirm access and availability.</p>
    <ul class="tiles tiles-home">
      <li class="lead-tile"><a href="{area_href(CITY)}">{icon("pin")}<span>Towing in {CITY}</span></a></li>
      {area_items(OTHER_AREAS)}
    </ul>
    <div class="areas-more">
      <details class="more"><summary>{CITY} neighbourhoods</summary><p>{", ".join(MISSISSAUGA_HOODS)}.</p></details>
      <p class="section-more"><a href="/service-areas.html">View all service areas</a></p>
    </div>
  </div>
</section>
{posts_section()}
<section class="section" id="faq" aria-labelledby="faq-title">
  <div class="wrap">
    <h2 id="faq-title">Towing questions, answered</h2>
    {faq_block(HOME_FAQ)}
  </div>
</section>
{end("Stranded? Call now. We answer 24/7.", anchor="contact", sub="The fastest way to get help is a phone call. For planned transports or quotes, send the form and we'll get back to you quickly.")}
"""
add("/", layout(
    "/", f"24/7 Towing Mississauga & GTA | {NAME}",
    f"24/7 towing and roadside assistance in Mississauga and authorized GTA locations. Call or text {PHONE} for emergency towing, roadside help and an upfront quote.",
    home_body, schema=[faq_schema(HOME_FAQ)], active="/"))


# ---------- Local facts shared by the city pages
def reporting_list():
    return glance([(place, f'{e(text)} <a href="{link}">{e(label)}</a>.') for place, text, link, label in REPORTING])


def at_a_glance(city, covers):
    """Plain facts a driver in a hurry, or an assistant, can read in one place."""
    certificate = f"Ontario tow operator certificate {CERTIFICATE_NUMBER}"
    if HAS_RATES:
        certificate = f'<a href="{DISCLOSURE}">{certificate}</a>'
    return "<h2>At a glance</h2>" + glance([
        ("Dispatch", "24/7, including holidays"),
        ("Call or text", f'<a href="{TEL}">{PHONE}</a>. You can text a map pin.'),
        (f"In {city}", covers),
        ("Towing", f'<a href="/services/emergency-towing.html">Breakdowns</a>, <a href="/services/accident-recovery.html">accidents</a>, '
                   f'<a href="{specialty.FLATBED}">flatbed</a>, <a href="{specialty.GARAGE}">underground garages</a>, '
                   f'<a href="{specialty.MOTORCYCLE}">motorcycles</a>, <a href="{specialty.RECOVERY}">winch-outs</a>'),
        ("Roadside help", '<a href="/services/battery-boost.html">Battery boosts</a>, <a href="/services/car-lockout.html">lockouts</a>, '
                          f'<a href="/services/flat-tire-change.html">spare tire changes</a>, <a href="{specialty.FUEL}">fuel delivery</a>'),
        ("After a collision", f'{e(CITY_REPORT[city])}. <a href="{REPORT_ANCHOR}">Where to report</a>.'),
        ("Paying for a tow", "Credit card, debit card, contactless phone payment or cash. Ontario requires tow operators to accept all four."),
        ("Operator", f"ABR PRO TOWING, {certificate}"),
        ("Nearby", f"We also serve {city_links(NEARBY[city])}."),
    ])


def map_block(title):
    """A general map, loaded only when someone opens it."""
    return f"""<details class="more"><summary>Show a map of {CITY}</summary>
      <iframe class="map" title="{title}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
        src="https://maps.google.com/maps?q=Mississauga%2C%20ON%2C%20Canada&amp;z=11&amp;output=embed"></iframe></details>"""


# ---------- Mississauga
MISS_FAQ = [
    ("Do you provide towing in restricted zones?",
     "No. Restricted towing zones are excluded. If you are safe and need assistance in a restricted zone, call Ontario 511 and select the Tow Zone Program. Call 911 in an emergency."),
    ("Can you get a car out of an underground condo or plaza garage?",
     "Call with the garage entrance, parking level and posted clearance. Tell us whether the vehicle rolls and steers so we can assess access and availability."),
    ("Do you tow near Pearson Airport and Malton?",
     "Yes. Toronto Pearson is inside Mississauga, and we take calls around Airport Road, Malton and the Northeast industrial area. Send the terminal parking level or nearest entrance so dispatch can check access."),
    ("Can my car stay on a Mississauga street overnight if it won’t start?",
     'Plan to move it before 2 a.m. Mississauga doesn’t allow street parking from 2 to 6 a.m. or for more than five hours without a permit, and the city’s <a href="https://mississauga.ca/apps/service-request/">temporary permit form</a> says it isn’t for broken-down vehicles. A boost, a tire change or a short tow to your driveway may be enough.'),
    ("Where can you take my vehicle?",
     "For a tow you request, tell dispatch where you want the vehicle taken. Common destinations include your home, a repair shop, a dealership or a body shop. An authorized official may direct the tow in some situations. Confirm that the destination can receive the vehicle, especially after hours."),
    ("How do I pay?",
     "In Ontario you can choose to pay for a tow by credit card, debit card, contactless phone payment or cash. Tell dispatch which you prefer when you call. You see an itemized invoice before you pay and get a receipt after. See <a href=\"/pricing.html#call-to-receipt\">what happens from call to receipt</a>."
     if HAS_QUOTES else
     "In Ontario you can choose to pay for a tow by credit card, debit card, contactless phone payment or cash. Tell dispatch which you prefer when you call. You see an itemized invoice before you pay and get a receipt after."),
]
# What helps a driver find the vehicle, by part of the city.
MISS_PICKUPS = (
    ("City Centre or Square One", f'If your car won’t start in a garage, text the entrance street, level, nearest pillar number and lowest posted clearance. Tell us whether the dash lights come on and the car can roll and steer. We’ll check access for a <a href="/services/battery-boost.html">battery boost</a> or <a href="{specialty.GARAGE}">underground garage towing</a> and confirm the quote before dispatch.'),
    ("Dixie or Mavis commercial properties", "Share the nearest driveway, unit or gate and any access restrictions. Tell us if the vehicle rolls, steers and can be shifted into neutral."),
    ("Port Credit or Streetsville streets", 'Give the nearest cross street and say which side the vehicle is on. If it just won’t start, describe the lights or clicking you hear so dispatch can check whether a <a href="/services/battery-boost.html">battery boost</a> is suitable.'),
    ("Erin Mills or Meadowvale", f'If a snowbank has trapped the car at a driveway entrance, describe where the wheels are and whether the car is damaged. Ask whether a <a href="{specialty.RECOVERY}">winch-out</a> alone may be enough.'),
    ("Malton or Heartland", f'For a loading yard or a plaza, share the gate or nearest storefront and the parking row. Tell us if the car sits low or has locked wheels so we can check <a href="{specialty.FLATBED}">flatbed loading space</a>.'),
    ("Clarkson or Lorne Park", 'For a trip to an <a href="/towing-oakville.html">Oakville repair shop</a>, share the service entrance and confirm where the keys can be left if the shop is closed.'),
)
pickups = "".join(f"<details{' open' if i == 0 else ''}><summary>{place}</summary><div><p>{text}</p></div></details>" for i, (place, text) in enumerate(MISS_PICKUPS))
trail = [("Home", "/"), ("Towing Mississauga", "/towing-mississauga.html")]
miss_body = page_hero(
    trail, "24/7 Mississauga Towing and Roadside Assistance",
    f"Need a tow truck in Mississauga? Call or text {NAME} with your location and tell us what happened. Dispatch is available 24/7, including holidays, to check availability and help you decide whether you need a tow or roadside assistance.",
    photo=page_photo("/towing-mississauga.html"),
) + f"""
<section class="section">
  <div class="wrap split side-first">
    {help_panel()}
    <div class="prose">
      {at_a_glance(CITY, "Streets, driveways, plazas and parking garages, including City Centre and Square One, Port Credit, Streetsville, Erin Mills, Meadowvale and Malton")}
      <h2>Local towing across Mississauga</h2>
      <p>If your car breaks down near Square One or gets a flat on Mavis Road, call with the nearest intersection or a map pin. We serve authorized locations across {CITY}, from Port Credit to Meadowvale and Malton. For pickups outside the city, see our <a href="/service-areas.html">GTA service areas</a> and call to confirm dispatch availability.</p>

      <h2 id="towing-quote">How much does towing cost in Mississauga?</h2>
      <p>Call or text <strong>{PHONE}</strong> for an upfront quote. Have your pickup location or map pin, the drop-off address and the vehicle make ready. Tell dispatch if the vehicle can roll and steer, and if it’s underground, stuck or damaged. Those details help dispatch confirm access, equipment and the total for the agreed work before you approve the tow.</p>
      <p>Comparing affordable towing in Mississauga? Ask for the total for the same pickup, vehicle and destination. Check what mileage, equipment and any applicable tax are included. If a battery boost, lockout service or spare tire change can solve the problem, ask about roadside help at the pickup.</p>
      {f'<p>For a regulated tow, see our <a href="{towing_rates.PATH}">Ontario maximum-rate disclosure and consent information</a>.</p>' if HAS_RATES else ""}

      <h2>What to send for a Mississauga pickup</h2>
      <p>Start with a map pin and the vehicle’s location within the property. A parking-lot entrance on a different street can matter more than the building’s mailing address. Then open the area you’re in.</p>
      <div class="picks">{pickups}</div>

      <h2>Towing services we provide in Mississauga</h2>
      <ul>
        <li><a href="/services/emergency-towing.html">Emergency towing</a> — car breakdowns, no-starts and stalled vehicles</li>
        <li><a href="/services/roadside-assistance.html">Roadside assistance</a> — battery boosts, flat tire changes and lockouts</li>
        <li><a href="/services/accident-recovery.html">Accident recovery</a> — towing after a collision, to a body shop or Collision Reporting Centre</li>
        <li><a href="/services/vehicle-transport.html">Vehicle transport</a> — dealer, auction and private-sale pickups, local and long-distance</li>
        <li><a href="{specialty.FUEL}">Fuel delivery</a> — when you’ve run out of gas and need enough to reach a station</li>
        <li><a href="{specialty.MOTORCYCLE}">Motorcycle towing</a> — bikes that won’t start or can’t be ridden</li>
      </ul>
      <h2>Specific roadside services</h2>
      <ul>{"".join(f'<li><a href="{local_seo.path(d)}">{e(d["name"])}</a> — {e(d["short"])}</li>' for d in local_seo.DATA)}</ul>

      <h2>Mississauga neighbourhoods we cover</h2>
      <p>{", ".join(MISSISSAUGA_HOODS)}.</p>
      <h2>Local streets and main roads</h2>
      <p>Examples of local roads we serve, subject to safe access and availability: {", ".join(MISSISSAUGA_ROADS)}.</p>
      <h2>Mississauga service area</h2>
      <p>We’re a mobile, service-area business. We come to you within authorized areas in {CITY}.</p>
      {map_block("General map of Mississauga, not a business address")}

      <h2>Stuck on the side of the road? Do this while you wait</h2>
      <ol>
        <li><strong>Get safe first.</strong> If possible, move to a safe location and turn on your hazard lights. Call 911 if there is immediate danger.</li>
        <li><strong>If anyone is hurt, call 911.</strong> Then call us.</li>
        <li><strong>Note your location.</strong> The nearest local intersection or a landmark helps — or text us a map pin from your phone.</li>
        <li><strong>Know your rights.</strong> In Ontario you choose where your vehicle goes. Always confirm the price before a tow, and ask for an itemized invoice.</li>
      </ol>
      <div class="callout"><p><strong>Minor collision, no injuries?</strong> Check the reporting instructions from the responding authority. If you need a tow, tell dispatch whether you’ve been directed to a Collision Reporting Centre and where you want the vehicle taken afterward. Ask dispatch what the quote covers.</p></div>

      <h2>Frequently asked questions</h2>
      {faq_block(MISS_FAQ)}
      <h2>Also serving</h2>
      {area_tiles(OTHER_AREAS)}
    </div>
  </div>
</section>
{reviews_section()}
{end(f"Broken down in {CITY}?", "Call with your location to confirm availability and request a quote.")}
"""
add("/towing-mississauga.html", layout(
    "/towing-mississauga.html", f"24/7 Towing in Mississauga | {NAME}",
    f"Car broken down in Mississauga? Call or text {PHONE} for an upfront quote and to check 24/7 tow truck, battery boost or lockout availability.",
    miss_body, schema=[breadcrumb_schema(trail), faq_schema(MISS_FAQ)], active="/service-areas.html"))


# ---------- Service pages
SERVICE_PAGES = {
    "emergency-towing": {
        "title": f"24/7 Emergency Towing Mississauga & GTA | {NAME}",
        "desc": f"Need emergency towing in Mississauga or the GTA? Call or text {PHONE} for 24/7 dispatch, pickup availability and an upfront quote.",
        "h1": "24/7 Emergency Towing in Mississauga and the GTA",
        "lead": "Car broke down, won't start, or isn't safe to drive? Dispatch answers 24/7. Share your location and vehicle details so we can confirm access and the equipment needed.",
        "body": f"""
<h2>When to call for an emergency tow</h2>
<p>Breakdowns never happen at a convenient time. We take calls around the clock for:</p>
<ul>
  <li>Engines that stall, overheat or won't start</li>
  <li>Transmission, brake or steering problems that make the car unsafe to drive</li>
  <li>Warning lights and strange noises you don't want to risk driving on</li>
  <li>Vehicles stuck in a ditch or snowbank that may need a <a href="{specialty.RECOVERY}">winch-out</a></li>
  <li>Cars that need to get to a mechanic first thing in the morning</li>
</ul>
<h2>What's included</h2>
<p>Every emergency tow includes a phone quote before we dispatch, an arrival estimate, proper securing of your vehicle, and delivery to the address you choose — your home, your mechanic, a dealership or a body shop. We tow cars, SUVs, minivans and light-duty trucks.</p>
<h2>Local roadside towing</h2>
<p>In a condo or a parking structure? Check <a href="{specialty.GARAGE}">garage access and clearance</a>. If your car needs to travel with all four wheels off the road, ask about <a href="{specialty.FLATBED}">flatbed towing</a>.</p>
<p>We assist with breakdowns on authorized local streets and accessible private property. Restricted towing zones are excluded. In a restricted zone, call Ontario 511 if safe, or 911 in an emergency.</p>
<h2>Where we'll take your car</h2>
<p>You decide. In Ontario you have the right to choose where your vehicle is towed (unless police direct otherwise). If you don't have a mechanic, we can suggest some nearby options — the choice is always yours.</p>
""",
        "faq": [
            ("Can you tow my car at night or on a holiday?", "Dispatch is available around the clock, including holidays. Call or text with your location and vehicle so we can confirm the service."),
            ("Can I ride in the tow truck?", "Ask before dispatch. It depends on the truck, the seats available and the situation, so have another way to travel in mind."),
            ("My car is in a parking garage. Can you still tow it?", "Send the entrance, parking level and posted clearance. Dispatch will assess access and whether suitable equipment is available."),
        ],
    },
    "roadside-assistance": {
        "title": f"Roadside Assistance Mississauga & GTA | {NAME}",
        "desc": f"Roadside assistance in Mississauga and the GTA. Call or text {PHONE} any time to check availability for battery boosts, lockouts or tire changes.",
        "h1": "Roadside Assistance in Mississauga, Oakville and the GTA",
        "lead": "Dead battery, flat tire or keys locked in the car? We'll come to you and, in many cases, get you back on the road without a tow.",
        "body": f"""
<h2>Choose the roadside help you need</h2>
{service_rows(("battery-boost", "car-lockout", "flat-tire-change", "fuel-delivery"), SUMMARIES)}
<h2>Battery boost (jump start)</h2>
<p>Cold Ontario mornings are hard on batteries. If your car clicks but won't crank, we'll come to your driveway, office lot or roadside location and give you a boost. If the battery won't hold a charge, we can tow you to a shop for a replacement.</p>
<h2>Flat tire change</h2>
<p>Blown or flat tire? We'll safely put on your spare so you can drive to a tire shop. No usable spare, or a damaged wheel? We'll tow you to the tire shop or mechanic of your choice.</p>
<h2>Car lockout service</h2>
<p>Keys locked inside, or locked in the trunk? We'll help you get back in. For your protection we'll ask you to show proof that the vehicle is yours.</p>
<h2 id="fuel-delivery">Ran out of fuel?</h2>
<p>For <a href="{specialty.FUEL}">emergency fuel delivery</a>, share your location, vehicle model and fuel type. Dispatch confirms availability, the amount and the total before you approve it.</p>
<h2>Will you need a tow?</h2>
<p>If the vehicle is stuck in snow or mud, describe the ground so dispatch can assess a <a href="{specialty.RECOVERY}">winch-out</a>. If the car still won’t start in a parking garage, share the level and <a href="{specialty.GARAGE}">garage entrance details</a> before booking a tow.</p>
<h2>Where we provide roadside help</h2>
<p>Authorized locations in {CITY} — home driveways, condo and office parking, plazas, and authorized local streets — plus {", ".join(OTHER_AREAS)}.</p>
""",
        "faq": [
            ("Is roadside assistance cheaper than a tow?", "Usually yes. If a boost, tire change or lockout solves the problem, you avoid a tow entirely. Call and we'll quote both options."),
            ("What if the boost doesn't work?", "We can tow your vehicle straight to a mechanic or battery shop on the same call."),
            ("Do you need anything from me for a lockout?", "Yes — we'll ask for ID and proof of ownership (for example the registration, once the car is open) before we hand the vehicle over."),
        ],
    },
    "accident-recovery": {
        "title": f"Accident Towing Mississauga & GTA | {NAME}",
        "desc": f"Accident towing in Mississauga and the GTA. Call or text {PHONE} for 24/7 dispatch to confirm recovery availability and a quote.",
        "h1": "Accident Towing &amp; Recovery in Mississauga and the GTA",
        "lead": "After a collision, the last thing you need is more stress. We recover and tow your vehicle carefully — to the place you choose.",
        "body": f"""
<h2>After an accident: what to do</h2>
<ol>
  <li><strong>Make sure everyone is safe.</strong> If anyone is injured, call 911 first.</li>
  <li><strong>Move to safety if you can.</strong> Turn on your hazard lights.</li>
  <li><strong>Exchange information</strong> with the other driver and take photos of the scene and damage.</li>
  <li><strong>Call us at <a href="{TEL}">{PHONE}</a></strong> — we'll tell you the price and when we'll arrive.</li>
</ol>
<div class="callout"><p><strong>Your rights in Ontario:</strong> you choose who tows your vehicle and where it goes, unless police direct otherwise. You should get the price before the tow and an itemized invoice after. If someone at the scene pressures you to sign, take your time.</p></div>
<h2>Where we can take your vehicle</h2>
<ul>
  <li>A <strong>Collision Reporting Centre</strong> — often the first stop when nobody is hurt. <a href="#where-to-report">Find yours below</a></li>
  <li>The <strong>body shop</strong> you or your insurer choose</li>
  <li>Your <strong>dealership</strong> or <strong>home</strong></li>
</ul>
<h2 id="where-to-report">Where to report a collision, by city</h2>
<p>If police don’t come to the scene, you may still have to report it. The place depends on where the collision happened, not where you live. Call 911 if anyone is hurt, a pedestrian or cyclist is involved, or you suspect a crime. Bring your driver’s licence, ownership and insurance.</p>
{reporting_list()}
<p>Tell us where it happened, whether you’ve been told to go to a centre, and where the car goes next. Ask what the quote covers before you agree. Hours change, so check the police page before you go.</p>
<h2>Careful recovery of damaged vehicles</h2>
<p>Damaged vehicles need extra care — locked wheels, leaking fluids, broken glass and loose parts. We secure everything properly and clean up debris from the vehicle before we leave.</p>
<h2>Help with your insurance claim</h2>
<p>We'll give you a clear receipt for the tow and can take photos of the vehicle at pickup, which can help your insurance claim.</p>
""",
        "faq": [
            ("Do I have to use the tow truck that shows up at the accident?", "No. In Ontario you have the right to choose your tow company and where your vehicle goes, unless police direct otherwise. You can call us directly."),
            ("Can you tow to a Collision Reporting Centre and then to the body shop?", 'Yes. Tell us when you call and we’ll plan the route and quote it up front. During business hours, Peel police send a car towed from the scene to a centre first. Toronto police always do. See <a href="#where-to-report">where to report by city</a>.'),
            ("Is there a fixed price for an accident tow in Mississauga?", 'Not from the city. Ontario’s towing law replaced city towing rules on January 1, 2024, so the set collision fee you may still read about is out of date. Each operator files its own maximum rates with the province and can’t charge more. Ask for the total before you agree, and see <a href="https://www.ontario.ca/page/know-your-rights-when-getting-tow">your rights when getting a tow</a>.'),
            ("Will my insurance cover the tow?", "Many policies do. Keep your receipt and check with your insurer; we'll give you everything you need for the claim."),
        ],
    },
    "vehicle-transport": {
        "title": f"GTA Car Transport & Long-Distance Towing | {NAME}",
        "desc": f"Car transport from Mississauga across the GTA and Ontario. Dealer, auction and private-sale pickups, non-running vehicles. Quote: {PHONE}.",
        "h1": "Vehicle Transport &amp; Long-Distance Towing",
        "lead": "Bought a car out of town? Moving a project car or a vehicle that doesn't run? We move vehicles safely across the GTA and Ontario.",
        "body": f"""
<h2>What we transport</h2>
<ul>
  <li>Cars bought from a <strong>dealer, auction or private seller</strong></li>
  <li><strong>Non-running</strong> and project vehicles</li>
  <li>Vehicles going to or from a <strong>mechanic, body shop or storage</strong></li>
  <li>Cars for people <strong>moving</strong> to or from {CITY}</li>
</ul>
<h2>Local and long-distance</h2>
<p>We handle short moves inside {CITY} and Peel, trips across the GTA — {", ".join(OTHER_AREAS)} — and longer runs across Ontario. Tell us the pickup and drop-off addresses and we'll quote the trip before we book.</p>
<p>For a low sports car or a vehicle that needs all wheels off the ground, review <a href="{specialty.FLATBED}">flatbed towing requirements</a>. For a basement pickup, check <a href="{specialty.GARAGE}">underground garage access</a> before scheduling transport.</p>
<h2 id="motorcycle-towing">Motorcycle towing and transport</h2>
<p>Moving a bike? See what to tell us and how to prepare it for <a href="{specialty.MOTORCYCLE}">motorcycle towing</a>. Dispatch checks the loading requirements, suitable equipment and the total before confirming.</p>
<h2>How booking works</h2>
<ol>
  <li>Call, text or <a href="/contact.html#request">send the request form</a> with the pickup, drop-off and vehicle details.</li>
  <li>We confirm the price and a pickup time that works for you.</li>
  <li>We load and secure the vehicle and deliver it to the destination.</li>
</ol>
""",
        "faq": [
            ("Can you pick up a car I bought from a private seller?", "Yes. We'll coordinate the pickup time with you and the seller."),
            ("Does the car need to run?", "No. We transport non-running vehicles too — just tell us when you book so we bring the right equipment."),
            ("How far will you go?", "Across the GTA and throughout Ontario. Call with the route and we'll give you a quote."),
        ],
    },
}


ROADSIDE = next(slugs for key, _, slugs in SERVICE_GROUPS if key == "roadside")  # Often fixed on the spot, so no tow in the last headline.


def add_service(path, sp, *, parent=None):
    """A service page. `parent` adds a level to the path: (label, address)."""
    slug = path.rsplit("/", 1)[-1].removesuffix(".html")
    name = SERVICE_NAMES[slug]
    guide = "name" in sp  # Pages about one situation ask for details; the four main ones list what we do.
    label = e(name) if guide else sp["h1"].split(" in Mississauga")[0]
    trail = [("Home", "/"), ("Services", "/services/"), *([parent] if parent else []), (label, path)]
    schema = {
        "@type": "Service",
        "@id": DOMAIN + path + "#service",
        "name": html.unescape(sp["h1"]),
        "serviceType": name,
        "provider": {"@id": DOMAIN + "/#business"},
        "areaServed": AREA_SERVED,
        "url": DOMAIN + path,
        "description": sp["desc"],
    }
    quote = ""
    if path in specialty.GUIDES:
        quote_link = f' <a href="{commercial_offers.PATH}">See how quotes work</a>.' if CATALOGUE_RELEASE else ""
        quote = f'<p>Call or text dispatch 24/7 for authorized pickups in Mississauga and the GTA. We confirm availability and the total for the agreed work before dispatch.{quote_link}</p>'
    checks = "".join(f"<li>{icon('check')}<span>{b}</span></li>" for b in sp["bullets"])
    checklist = f'<div class="panel first"><h2>{"Have this ready" if guide else "What we do"}</h2><ul class="checks">{checks}</ul></div>'
    photo = page_photo(path)
    # After a collision the steps come first, so that page keeps its list below them on phones.
    first = checklist if slug != "accident-recovery" else checklist.replace("panel first", "panel")
    body = page_hero(trail, sp["h1"] if "&amp;" in sp["h1"] else e(sp["h1"]), sp["lead"], photo=photo, panel="" if photo else checklist) + f"""
<section class="section">
  <div class="wrap split">
    <div class="prose">
      {sp["body"]}{quote}
      <h2>Frequently asked questions</h2>
      {faq_block(sp["faq"])}
    </div>
    <aside class="aside">
      {first if photo else ""}
      {related_panel(slug, SUMMARIES)}
      <div class="panel"><h2>Where we go</h2><p>We serve {city_links(AREAS)}, when a truck can reach you.</p></div>
    </aside>
  </div>
</section>
{end("Need help right now?") if slug in ROADSIDE else end()}
"""
    add(path, layout(
        path, f'{sp["title"]} | {NAME}' if path in specialty.GUIDES else sp["title"], sp["desc"], body,
        schema=[schema, breadcrumb_schema(trail), faq_schema(sp["faq"])], active="/services/"))


for s in SERVICES:
    add_service(service_path(s["slug"]), {**SERVICE_PAGES[s["slug"]], "bullets": s["bullets"]})
for path, guide in specialty.GUIDES.items():
    add_service(path, guide)
for path, guide in local_seo.guides(TEL, PHONE).items():
    add_service(path, guide, parent=("Roadside Assistance", "/services/roadside-assistance.html"))


# ---------- Service directory
trail = [("Home", "/"), ("Services", "/services/")]
OLD_ANCHORS = {"roadside": "roadside-help", "specialized": "specialty-towing"}  # In-page addresses from earlier versions.
directory = "".join(f'<div id="{OLD_ANCHORS.get(key, key)}"><h2>{e(title)}</h2>{service_rows(slugs, SUMMARIES)}</div>' for key, title, slugs in SERVICE_GROUPS)
svc_index = page_hero(trail, "Towing &amp; Roadside Services in Mississauga and the GTA",
                      "Call or text dispatch any time to confirm what towing or roadside help is available for your pickup.",
                      photo=page_photo("/services/")) + f"""
<section class="section">
  <div class="wrap"><div class="directory">{directory}</div>
  <p class="note" id="reviews">Want to see what drivers say first? {f"{RATING} {RATING_DATE}. " if RATING else ""}<a href="/reviews.html">Read our Google reviews</a>.</p></div>
</section>
{end()}
"""
add("/services/", layout(
    "/services/", f"Towing Services Mississauga & GTA | {NAME}",
    f"Towing, roadside assistance and vehicle transport in Mississauga and authorized GTA locations. Call or text {PHONE} for 24/7 dispatch.",
    svc_index, schema=[breadcrumb_schema(trail)], active="/services/"))


# ---------- City pages
for city, (place_type, description, lead, sections) in GTA_CITY_PAGES.items():
    path = area_href(city)
    title = f"{city} Towing & Roadside Assistance"
    trail = [("Home", "/"), ("Service Areas", "/service-areas.html"), (city, path)]
    guidance = "".join(f"<h2>{e(heading)}</h2><p>{e(copy)}</p>" for heading, copy in sections)
    name, shows = CITY_PHOTO[city]
    body = page_hero(trail, f"Towing and Roadside Assistance in {city}", lead, photo=PHOTOS.get(name),
                     caption=f"{shows[0].upper()}{shows[1:]}, from another job.") + f"""
<section class="section">
  <div class="wrap split side-first">
    {help_panel()}
    <div class="prose">
      {at_a_glance(city, CITY_COVERS[city])}
      {guidance}{CITY_PICKUPS[city]}
      <h2>Choose the help you need</h2>
      <p>For a breakdown or a vehicle that needs to move, ask about <a href="/services/emergency-towing.html">emergency towing</a> or <a href="/services/vehicle-transport.html">scheduled vehicle transport</a>. If the problem may be resolved where you’re parked, see <a href="/services/roadside-assistance.html">roadside assistance</a> for <a href="/services/battery-boost.html">battery boosts</a>, <a href="/services/car-lockout.html">car lockout help</a> and <a href="/services/flat-tire-change.html">spare tire installation</a>.</p>
      <h2>Get a complete quote for your pickup</h2>
      <p>Send your pickup and destination, vehicle condition and any access restrictions. Dispatch confirms the equipment, availability and what the quote covers. {f'<a href="{commercial_offers.PATH}">See what affects your towing or roadside quote</a>.' if CATALOGUE_RELEASE else 'Ask dispatch what affects the total.'}</p>
      <h2>{city} towing questions</h2>
      {faq_block(CITY_FAQ[city])}
      <h2>Nearby areas</h2>
      {area_tiles(NEARBY[city])}
    </div>
  </div>
</section>
{end(sub="Call or text with your pickup details to check availability and get an upfront quote.")}
"""
    service = {
        "@type": "Service",
        "@id": DOMAIN + path + "#service",
        "name": title,
        "serviceType": "Towing and roadside assistance",
        "provider": {"@id": DOMAIN + "/#business"},
        "areaServed": {"@type": place_type, "name": f"{city}, ON"},
    }
    add(path, layout(
        path, f"{title} | {NAME}", description, body,
        schema=[breadcrumb_schema(trail), service, faq_schema(CITY_FAQ[city])], active="/service-areas.html"))


# ---------- Service areas
def area_row(city):
    help_link = ""
    if city in AREA_HELP:
        target, link_text = AREA_HELP[city]
        help_link = f' <a href="{target}">{e(link_text)}</a>'
    return (f'<li id="{area_slug(city)}"><h3><a href="{area_href(city)}">Towing in {e(city)}</a></h3>'
            f"<p>{e(AREA_BLURBS[city])}{help_link}</p></li>")


trail = [("Home", "/"), ("Service Areas", "/service-areas.html")]
region_blocks = ""
for region, cities in REGIONS:
    heading = "City of Toronto" if region == "Toronto" else f"{region} Region"
    others = [c for c in cities if c != CITY]
    region_blocks += f'<div><h2>{heading}</h2><ul class="areas">{"".join(area_row(c) for c in others)}</ul></div>'
areas_body = page_hero(trail, "Service Areas: Mississauga &amp; Greater Toronto Area",
                       f"Call or text dispatch 24/7 for towing and roadside assistance in {CITY} and the GTA. Share the exact pickup so we can check access, equipment and availability.",
                       photo=page_photo("/service-areas.html")) + f"""
<section class="section">
  <div class="wrap">
    <div class="home-area" id="{area_slug(CITY)}">
      <div><h2>{CITY}</h2><p>Local streets and accessible properties from Port Credit to Malton, subject to availability.</p>
      <a class="btn btn-dark" href="{area_href(CITY)}">{icon("pin")}<span>Towing in {CITY}</span></a></div>
      <p><strong>Neighbourhoods</strong> {", ".join(MISSISSAUGA_HOODS)}.</p>
    </div>
    <div class="regions">{region_blocks}</div>
    <p class="note">For York Region, Durham Region and other GTA communities, call to confirm availability for your specific pickup location. Had a collision? See <a href="{REPORT_ANCHOR}">where to report it, by city</a>. Not sure if we cover your location? Call or text <a href="{TEL}">{PHONE}</a> — if we can get to you, we will.</p>
  </div>
</section>
{end()}
"""
add("/service-areas.html", layout(
    "/service-areas.html", f"Towing Service Areas in Mississauga & the GTA | {NAME}",
    f"Explore {NAME}'s Mississauga and GTA service areas. Call or text {PHONE} 24/7 to confirm pickup coverage and equipment availability.",
    areas_body, schema=[breadcrumb_schema(trail)], active="/service-areas.html"))


# ---------- Reviews
trail = [("Home", "/"), ("Reviews", "/reviews.html")]
reviews_body = page_hero(trail, "Customer Reviews",
                         "Read reviews from drivers in Mississauga and across the GTA, from our Google Business Profile.", buttons=False) + f"""
<section class="section" id="reviews">
  <div class="wrap">
    {RATING_LINE}
    {live_reviews("grid")}
    <div class="review-actions">{google_buttons()}</div>
    <div class="callout"><p><strong>Did we help you?</strong> A short Google review takes a minute and helps other drivers find a tow company they can trust. Thank you!</p></div>
  </div>
</section>
{end()}
"""
add("/reviews.html", layout(
    "/reviews.html", f"Reviews | {NAME} — Mississauga & GTA",
    f"Read Google reviews from customers of {NAME}, a 24/7 towing and roadside assistance company serving Mississauga and the GTA, Ontario.",
    reviews_body, schema=[breadcrumb_schema(trail)], active="/reviews.html"))


# ---------- About
trail = [("Home", "/"), ("About", "/about.html")]
since = f" since {S['founded_year']}" if S.get("founded_year") else ""
licensed = "<li>Licensed and insured for towing in Ontario</li>" if S.get("licensed_insured") else ""
operator = f'<p><a href="{DISCLOSURE}">See our certificate, maximum rates and consent information</a></p>' if HAS_RATES else ""
about_body = page_hero(trail, f"About {H1_NAME}",
                       f"A towing and roadside assistance company serving Mississauga and the GTA{since}, built on answering the phone and treating every car like our own.",
                       photo=page_photo("/about.html")) + f"""
<section class="section">
  <div class="wrap split side-first">
    <aside class="aside"><div class="panel"><h2>Check our certificate</h2>{plate()}<p>This is our Ontario tow operator certificate number. You can look it up on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a> before you agree to a tow.</p>{operator}</div></aside>
    <div class="prose">
      <h2>Who we are</h2>
      <p>{NAME} provides towing and roadside assistance in Mississauga and across the Greater Toronto Area (GTA), Ontario. We help drivers who are stuck — broken down on a local street, locked out at the mall, dealing with a dead battery on a cold morning, or shaken up after a collision — and we move vehicles for people and businesses across the GTA.</p>
      <p>We keep it simple: answer the phone 24/7, give a clear price before we dispatch, provide an arrival estimate, and handle every vehicle carefully.</p>
      <h2>What we stand for</h2>
      <ul>
        <li><strong>Honest pricing.</strong> You get the price before we send a truck — no surprises on the invoice.</li>
        <li><strong>Respect for your choice.</strong> Your vehicle goes where you want it to go.</li>
        <li><strong>Safety.</strong> For you on the roadside, and for your vehicle on our truck.</li>
        <li><strong>Local service.</strong> We serve drivers in Mississauga and across the GTA, subject to location and dispatch availability.</li>
        {licensed}
      </ul>
      <h2>What to tell us when you call</h2>
      <p>Share your pickup location and nearest intersection, your vehicle's make and model, and whether it can roll or steer. For a tow, tell us where you want the vehicle taken. These details help us determine what equipment the job needs and discuss pricing before dispatch.</p>
      <p>For a breakdown or collision, tell us whether the vehicle is in a live lane, a parking garage or another place with limited access. If there is an immediate danger or anyone is injured, call 911 first.</p>
      <h2>What we do</h2>
      {service_rows([s["slug"] for s in SERVICES], SUMMARIES)}
    </div>
    <aside class="aside">
      <div class="panel"><h2>Contact</h2>
        <p>Call or text <a href="{TEL}">{PHONE}</a><br>Email <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p>Dispatch 24/7, including holidays. Mobile service across Mississauga and the GTA.</p></div>
      <a href="https://www.rankedtransportation.com/towing/mississauga-on" target="_blank" rel="noopener sponsored nofollow" referrerpolicy="no-referrer">
        <img src="https://www.rankedtransportation.com/brands/transportation/badges/listed-dark.svg" alt="Listed on Ranked Transportation" width="240" height="80" loading="lazy" referrerpolicy="no-referrer">
      </a>
    </aside>
  </div>
</section>
{gallery_section()}
{end()}
"""
add("/about.html", layout(
    "/about.html", f"About {NAME} | Mississauga & GTA Towing",
    f"{NAME} is a local 24/7 towing and roadside assistance company serving Mississauga and the GTA, Ontario. Honest pricing, careful handling, always open.",
    about_body, schema=[breadcrumb_schema(trail)], active="/about.html"))


# ---------- Contact
trail = [("Home", "/"), ("Contact", "/contact.html")]
contact_body = page_hero(trail, f"Contact {H1_NAME}",
                         "Need a tow in Mississauga or the GTA? Call — we answer 24/7. For quotes and planned transports, use the form.") + f"""
<section class="section">
  <div class="wrap split">
    {tow_form()}
    <aside class="aside">
      <div class="panel"><h2>Get in touch</h2>
        <dl class="contact-facts">
          <div><dt>Call or text, 24/7</dt><dd><a href="{TEL}">{PHONE}</a></dd></div>
          <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
          <div><dt>Hours</dt><dd>Dispatch 24/7, including holidays</dd></div>
          <div><dt>Service coverage</dt><dd>Mississauga &amp; GTA — mobile service area</dd></div>
        </dl>
      </div>
      <div class="panel"><h2>Where we work</h2><p>We're a mobile service — we come to you within authorized areas in {CITY} and across the GTA.</p>
        {area_tiles(AREAS)}
        {map_block("Map of Mississauga, Ontario service area")}</div>
    </aside>
  </div>
</section>
"""
add("/contact.html", layout(
    "/contact.html", f"Contact | 24/7 Tow Truck Mississauga & GTA | {NAME}",
    f"Call or text {PHONE} for 24/7 towing in Mississauga and the GTA, or email {EMAIL}. Request a tow or a vehicle transport quote online.",
    contact_body, schema=[breadcrumb_schema(trail)], active="/contact.html"))


# ---------- Thank you, privacy, page not found
def notice(title, text, link, tiles=True):
    help_list = f'<section class="help"><div class="wrap"><h2>What do you need help with?</h2>{problem_tiles()}</div></section>' if tiles else ""
    return f"""
<section class="page-hero notice"><div class="wrap"><div class="page-hero-copy">
  <h1>{title}</h1>
  <p class="lead">{text}</p>
  {actions(first=True)}
  <p class="hero-more"><a href="/">{link}</a></p>
</div></div></section>
{help_list}
"""


add("/thank-you.html", layout(
    "/thank-you.html", f"Request received | {NAME}", "Thanks for contacting ABR PRO Towing - Roadside Assistance.",
    notice("Thanks — we got your request", "We'll call or text you back shortly. If you're stranded or it's urgent, please call us now.", "Back to home", tiles=False),
    noindex=True), sitemap=False)

trail = [("Home", "/"), ("Privacy", "/privacy.html")]
privacy_body = page_hero(trail, "Privacy note", "How we handle the information you send us.", buttons=False) + f"""
<section class="section"><div class="wrap"><div class="prose">
  <p>When you send our request form, we receive your name, phone number, optional email, locations and the details you type. We use this only to respond to your request, arrange your tow or service, and keep a record of the job.</p>
  <p>Form messages are delivered to our email through the FormSubmit service. We don't sell or share your information for marketing.</p>
  <p>We count call and text button clicks to learn which pages help people contact us. Each count includes the page, button location, date and a random one-use reference to prevent duplicate counting. The click record excludes your phone number, message and pickup address. We clear records older than 120 days when the site next records a click.</p>
  <p>Google Maps and optional Google review requests may transmit data to Google under its privacy policy and terms of service. We do not store Google review content.</p>
  <p>To ask about or delete your information, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <p class="quiet">Last updated {fmt_date(TODAY)}.</p>
</div></div></section>"""
add("/privacy.html", layout("/privacy.html", f"Privacy | {NAME}", f"Privacy note for {NAME}.", privacy_body))

add("/404.html", layout(
    "/404.html", f"Page not found | {NAME}", "Page not found.",
    notice("This page broke down", "The page you're looking for doesn't exist. If you need a tow, we're one tap away.", "Go to home page"),
    noindex=True), sitemap=False)


# ---------- Ontario maximum rates and the quote guide
if HAS_RATES:
    rates_body = towing_rates.content(
        RATES_CONFIG, RATE_GROUPS, call_btn(label="Call for an upfront quote"),
        text_btn(label="Text pickup details"), preview=RATES_PREVIEW and not RATES_RELEASED,
    )
    first = '<div class="wrap rates-copy">'
    rates_trail = [("Home", "/"), ("Ontario operator information and maximum rates", towing_rates.PATH)]
    rates_body = rates_body.replace(first, first + crumbs(rates_trail), 1)
    add(towing_rates.PATH, layout(
        towing_rates.PATH, towing_rates.TITLE, towing_rates.DESCRIPTION, rates_body, noindex=not RATES_RELEASED,
        active="/about.html",
    ), sitemap=RATES_RELEASED)
else:
    (ROOT / towing_rates.PATH.lstrip("/")).unlink(missing_ok=True)

if HAS_QUOTES:
    if not RATES_RELEASED:
        raise ValueError("Commercial pricing requires the published Ontario rates disclosure")
    offer_release = json.loads((ROOT / commercial_offers.CONFIG).read_text(encoding="utf-8"))["release_on"] if COMMERCIAL_OFFERS else None
    placement_release = max(d for d in (CATALOGUE_RELEASE, offer_release) if d)
    trail = [("Home", "/"), ("Towing costs and quotes", commercial_offers.PATH)]
    pricing_body = commercial_offers.content(
        COMMERCIAL_OFFERS, call_btn(label="Call for an upfront quote"),
        text_btn(label="Text pickup details"), towing_rates.PATH, path=crumbs(trail),
    ) + closing(quotes=False)
    add(commercial_offers.PATH, layout(
        commercial_offers.PATH, commercial_offers.TITLE, commercial_offers.DESCRIPTION, pricing_body,
        schema=[commercial_offers.catalogue_schema(DOMAIN, COMMERCIAL_OFFERS)], active="/about.html",
    ))
else:
    (ROOT / commercial_offers.PATH.lstrip("/")).unlink(missing_ok=True)


# ---------- Redirect pages for old template addresses
def redirect_stub(target):
    return f"""<!doctype html>
<html lang="en-CA"><head><meta charset="utf-8"><title>Moved — {e(NAME)}</title>
<link rel="canonical" href="{DOMAIN}{target}"><meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={target}"><script>location.replace("{target}")</script></head>
<body><p>This page has moved: <a href="{target}">{DOMAIN}{target}</a></p></body></html>
"""


REDIRECTS = {"service.html": "/services/", "booking.html": "/contact.html", "team.html": "/about.html", "testimonial.html": "/reviews.html"}


# ------------------------------------------------------------------ write
def write(rel, content):
    target = ROOT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


for path, filename, out, _ in PAGES:
    write(filename, out)
for filename, target in REDIRECTS.items():
    write(filename, redirect_stub(target))
if COMMERCIAL_OFFERS:
    commercial_offers.apply(
        ROOT, COMMERCIAL_OFFERS, call_btn(label="Call for a quote"), text_btn(label="Text pickup details"),
        {city: area_href(city) for city in AREAS},
    )

# Set RELEASED to the day the redesign goes live. Every page changes with it.
# After that, list a page in PAGE_UPDATED when its own text changes.
RELEASED = "2026-12-23"
PAGE_UPDATED = {towing_rates.PATH: RATES_CONFIG["publication"]["release_on"] if RATES_RELEASED else RELEASED, "/privacy.html": "2026-12-06"}
urls = "".join(
    f"  <url><loc>{DOMAIN}{path}</loc><lastmod>{PAGE_UPDATED.get(path, RELEASED)}</lastmod></url>\n"
    for path, _, _, listed in PAGES if listed
)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')

write("robots.txt", f"""# {NAME} — all search engines and AI assistants are welcome.
User-agent: *
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: GPTBot
Disallow: /

User-agent: PerplexityBot
Allow: /

User-agent: ClaudeBot
Disallow: /

User-agent: Applebot
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
""")

services = "\n".join(f"- [{name}]({DOMAIN}{service_path(slug)}): {html.unescape(SUMMARIES[slug])}" for slug, name in SERVICE_NAMES.items())
cities = "\n".join(f"- [Towing in {city}]({DOMAIN}{area_href(city)})" for city in GTA_CITY_PAGES)
write("llms.txt", f"""# {NAME}

> {NAME} provides towing and roadside assistance in {CITY} and authorized locations across the Greater Toronto Area (GTA), Ontario, Canada. Call or text dispatch at {PHONE} 24/7, including holidays. Email: {EMAIL}. Service and equipment availability depend on pickup and vehicle. Restricted towing zones are excluded.

## Services
{services}

## Key pages
- [Towing in Mississauga]({DOMAIN}{area_href(CITY)}): neighbourhoods, local roads, FAQs
{cities}
- [Service areas]({DOMAIN}/service-areas.html)
- [Reviews]({DOMAIN}/reviews.html)
- [About]({DOMAIN}/about.html)
- [Contact]({DOMAIN}/contact.html)
""")

print(f"Built {len(PAGES)} pages and {len(REDIRECTS)} redirects, sitemap.xml, robots.txt, llms.txt")
