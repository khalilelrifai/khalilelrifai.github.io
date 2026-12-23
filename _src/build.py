#!/usr/bin/env python3
"""Static site generator for abrprotowing.com.

Usage:  python3 _src/build.py
Reads _src/site.json and writes every .html page, sitemap.xml, robots.txt and llms.txt
into the repo root. No dependencies beyond the Python standard library.
GitHub Pages (Jekyll) ignores folders that start with "_", so _src/ is never published.
"""
import datetime
import html
import json
import os
import re
import sys
from pathlib import Path

import commercial_offers
import local_seo
import specialty
import towing_rates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, "_src", "site.json"), encoding="utf-8"))
TODAY = S.get("content_updated", "2026-11-26")
CSS_VERSION = "20261223d"
PAGE_UPDATED = dict.fromkeys(("/about.html", "/services/", "/service-areas.html"), "2026-11-30")
PAGE_UPDATED.update(dict.fromkeys((
    "/", "/towing-mississauga.html", "/services/", "/services/emergency-towing.html",
    "/services/roadside-assistance.html", "/services/accident-recovery.html", "/service-areas.html",
), "2026-12-03"))
PAGE_UPDATED.update({"/": "2026-12-10", "/towing-mississauga.html": "2026-12-06", "/privacy.html": "2026-12-06"})
RATES_CONFIG, RATE_GROUPS = towing_rates.load(Path(ROOT))
RATES_PREVIEW = towing_rates.preview_requested("--rates-preview" in sys.argv)
RATES_RELEASED = not RATES_PREVIEW and RATES_CONFIG["publication"] is not None
COMMERCIAL_PREVIEW = RATES_PREVIEW or (
    os.environ.get("CF_PAGES") == "1" and os.environ.get("CF_PAGES_BRANCH") != "main"
)
COMMERCIAL_OFFERS = commercial_offers.load(Path(ROOT), COMMERCIAL_PREVIEW)
CATALOGUE_RELEASE = commercial_offers.catalogue_release(Path(ROOT), COMMERCIAL_PREVIEW)
if RATES_RELEASED:
    PAGE_UPDATED[towing_rates.PATH] = RATES_CONFIG["publication"]["release_on"]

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
WA = "https://wa.me/" + S["phone_e164"].lstrip("+")
GBP = S.get("gbp_url", "")
GBP_SHARE = S.get("gbp_owner_share_url", "")
GBP_REVIEW = S.get("gbp_review_url", "")
HAS_OG = False  # legacy preview retired
HAS_TOUCH = False  # legacy icon retired
LOGO_URL = DOMAIN + "/img/abr-pro-logo.webp"
OG_URL = DOMAIN + "/img/og-image.jpg"

e = html.escape


# ------------------------------------------------------------------ icons
def icon(name, cls="icon"):
    p = {
        "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
        "sms": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
        "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
        "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
        "truck": '<path d="M1 4h14v12H1z"/><path d="M15 8h4l3 3v5h-7z"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>',
        "bolt": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
        "crash": '<path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
        "route": '<circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/>',
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
        "check": '<polyline points="20 6 9 17 4 12"/>',
        "mail": '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>',
        "arrow": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
        "menu": '<line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>',
        "dollar": '<line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
        "hand": '<path d="M20 12V8a2 2 0 0 0-4 0v3"/><path d="M16 11V5a2 2 0 0 0-4 0v6"/><path d="M12 10V4a2 2 0 0 0-4 0v9"/><path d="M8 13v-2a2 2 0 0 0-4 0v3a8 8 0 0 0 8 8h1a7 7 0 0 0 7-7v-3"/>',
        "key": '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/>',
        "tire": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="12" y1="2" x2="12" y2="8"/><line x1="12" y1="16" x2="12" y2="22"/><line x1="2" y1="12" x2="8" y2="12"/><line x1="16" y1="12" x2="22" y2="12"/>',
        "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
        "whatsapp": '<path d="M3 21l1.65-3.8A9 9 0 1 1 7.6 20z"/><path d="M9 10a.5.5 0 0 0 1 0V9a.5.5 0 0 0-1 0v1a5 5 0 0 0 5 5h1a.5.5 0 0 0 0-1h-1a.5.5 0 0 0 0 1"/>',
        "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
        "instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/>',
        "tiktok": '<path d="M9 12a4 4 0 1 0 4 4V2a5 5 0 0 0 5 5"/>',
    }[name]
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'


LOGO_SVG = '<img class="brand-logo" src="/img/abr-pro-logo.webp" width="56" height="56" alt="">'
BRAND_LABEL = f'<span>{e(BRAND_NAME)}<small>{e(BRAND_SEPARATOR + BRAND_DETAIL)}</small></span>' if BRAND_DETAIL else e(NAME)


GOOGLE_G = (
    '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/>'
    '<path fill="#FF3D00" d="m6.3 14.7 6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/>'
    '<path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/>'
    '<path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>'
)

HERO_ART = """<svg class="hero-art" viewBox="0 0 600 320" role="img" aria-label="Illustration of a flatbed tow truck carrying a car">
  <defs><linearGradient id="road" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2a2e35"/><stop offset="1" stop-color="#15171a"/></linearGradient></defs>
  <rect x="0" y="262" width="600" height="58" fill="url(#road)"/>
  <g fill="#ffc21a" opacity=".9"><rect x="20" y="288" width="60" height="6" rx="3"/><rect x="140" y="288" width="60" height="6" rx="3"/><rect x="260" y="288" width="60" height="6" rx="3"/><rect x="380" y="288" width="60" height="6" rx="3"/><rect x="500" y="288" width="60" height="6" rx="3"/></g>
  <!-- chassis + deck -->
  <rect x="58" y="214" width="492" height="16" rx="3" fill="#30343a"/>
  <rect x="50" y="198" width="380" height="16" rx="3" fill="#ffc21a"/>
  <g fill="#15171a"><rect x="58" y="202" width="14" height="8"/><rect x="86" y="202" width="14" height="8"/><rect x="114" y="202" width="14" height="8"/></g>
  <!-- car on deck -->
  <path d="M86 197v-24c4-11 16-14 30-15l52-3 34-27c9-7 18-8 30-8h76c14 0 24 4 34 13l29 25 30 4c12 2 19 9 19 21v14z" fill="#eef1f5" stroke="#9aa3ad" stroke-width="3"/>
  <path d="M184 155l30-23c6-4 11-5 19-5h34v28zm93 0v-28h33c10 0 16 3 23 9l21 19z" fill="#5b6b80"/>
  <rect x="98" y="170" width="18" height="7" rx="3" fill="#ffc21a"/>
  <circle cx="148" cy="190" r="20" fill="#15171a"/><circle cx="148" cy="190" r="8" fill="#9aa3ad"/>
  <circle cx="356" cy="190" r="20" fill="#15171a"/><circle cx="356" cy="190" r="8" fill="#9aa3ad"/>
  <!-- cab -->
  <path d="M432 214V116c0-8 6-14 14-14h58c7 0 12 3 16 9l32 48c3 4 4 8 4 13v42z" fill="#ffc21a"/>
  <path d="M450 120h50c4 0 7 2 9 5l24 36h-83z" fill="#2a2e35"/>
  <rect x="438" y="92" width="62" height="12" rx="4" fill="#ff7a1a"/><rect x="446" y="94" width="14" height="8" rx="2" fill="#ffe08a"/><rect x="478" y="94" width="14" height="8" rx="2" fill="#ffe08a"/>
  <rect x="540" y="182" width="16" height="10" rx="2" fill="#fff4c2"/>
  <rect x="456" y="178" width="22" height="5" rx="2" fill="#15171a"/>
  <g fill="#15171a"><circle cx="112" cy="240" r="28"/><circle cx="180" cy="240" r="28"/><circle cx="500" cy="240" r="28"/></g>
  <g fill="#9aa3ad"><circle cx="112" cy="240" r="11"/><circle cx="180" cy="240" r="11"/><circle cx="500" cy="240" r="11"/></g>
  <g stroke="#ffc21a" stroke-width="4" stroke-linecap="round" opacity=".55"><line x1="0" y1="150" x2="30" y2="150"/><line x1="8" y1="176" x2="34" y2="176"/><line x1="0" y1="124" x2="20" y2="124"/></g>
</svg>"""


# ------------------------------------------------------------------ content data
SERVICES = [
    {
        "slug": "emergency-towing",
        "name": "Emergency Towing",
        "short": "Breakdowns, cars that won't start, local roadside stops — we tow you to your home, mechanic, dealer or body shop.",
        "icon": "truck",
        "bullets": ["Cars, SUVs, minivans and light trucks", "Local roadside, driveway and parking-lot pickups", "Delivered to the shop or address you choose"],
    },
    {
        "slug": "roadside-assistance",
        "name": "Roadside Assistance",
        "short": "Dead battery, flat tire or keys locked inside? Often we can fix it on the spot so you can drive away.",
        "icon": "bolt",
        "bullets": ["Battery boosts (jump starts)", "Flat tire changes with your spare", "Car lockout service"],
    },
    {
        "slug": "accident-recovery",
        "name": "Accident Recovery",
        "short": "After a collision we clear and secure your vehicle and tow it to a collision centre, body shop or storage you choose.",
        "icon": "crash",
        "bullets": ["Careful loading of damaged vehicles", "Tow to a Collision Reporting Centre or body shop", "Photos and paperwork for your insurance claim"],
    },
    {
        "slug": "vehicle-transport",
        "name": "Vehicle Transport & Long-Distance Towing",
        "short": "Moving a car across the GTA or across Ontario? We transport non-running and running vehicles safely.",
        "icon": "route",
        "bullets": ["Dealer, auction and private-sale pickups", "Non-running and project cars", "Local and long-distance trips"],
    },
]

# Every service page, in the order used by the footer and the business catalogue.
SERVICE_NAMES = {
    **{s["slug"]: s["name"] for s in SERVICES},
    **{d["slug"]: d["name"] for d in local_seo.DATA},
    **{path.rsplit("/", 1)[-1].removesuffix(".html"): g["name"] for path, g in specialty.GUIDES.items()},
}

MISSISSAUGA_HOODS = [
    "City Centre &amp; Square One", "Port Credit", "Streetsville", "Meadowvale", "Meadowvale Village", "Erin Mills",
    "Churchill Meadows", "Lisgar", "Malton", "Cooksville", "Clarkson", "Lorne Park", "Lakeview", "Mineola",
    "Applewood", "Rathwood", "Hurontario", "Mississauga Valleys", "Heartland", "East Credit", "Sheridan", "Fairview",
]
MISSISSAUGA_ROADS = [
    "Hurontario Street", "Dundas Street", "Eglinton Avenue", "Mavis Road", "Erin Mills Parkway",
    "Winston Churchill Boulevard", "Lakeshore Road", "Airport Road (Pearson area)",
]

AREA_BLURBS = {
    "Brampton": "Local breakdown assistance and vehicle transport in Brampton, including Bramalea and Mount Pleasant, subject to availability.",
    "Oakville": "Local service in Oakville, from Bronte to Glen Abbey, subject to availability.",
    "Etobicoke": "Local service in Etobicoke, including commercial areas and hotels, subject to availability.",
    "Burlington": "For a tow from Burlington to an Oakville repair shop, confirm the receiving entrance, key handoff and whether the shop can accept a non-running car.",
    "Vaughan": "For a pickup in a Vaughan plaza, give the nearest storefront, parking row and driveway. Mention if the exit is gated or the car has a damaged wheel.",
    "Halton Hills": "For a car stuck near Georgetown or Acton, name the nearest crossroad and describe the ground between the vehicle and the driveway.",
    "Milton": "For a dealer or yard pickup in Milton, check the release hours, who holds the keys and which gate a truck can use. Tell us if the car can roll.",
    "Toronto": "For a condo pickup in Toronto, send the ramp street, parking level and clearance. Tell us whether the concierge needs to arrange vehicle access.",
}

AREA_HELP = {
    "Burlington": (specialty.FLATBED, "Flatbed loading and drop-off"),
    "Vaughan": ("/services/flat-tire-change.html", "Check spare tire options"),
    "Halton Hills": (specialty.RECOVERY, "Request a winch-out assessment"),
    "Milton": ("/services/vehicle-transport.html", "Arrange vehicle transport"),
    "Toronto": (specialty.GARAGE, "Check underground access"),
}


# ------------------------------------------------------------------ fragments
def call_btn(cls="btn btn-call", label=None):
    label = label or f"Call {PHONE}"
    return f'<a class="{cls}" href="{TEL}">{icon("phone")}<span>{label}</span></a>'


def text_btn(cls="btn btn-ghost", label="Text us"):
    return f'<a class="{cls}" href="{SMS}">{icon("sms")}<span>{label}</span></a>'


def faq_block(faqs):
    items = "".join(
        f'<details><summary>{e(q)}</summary><div><p>{a}</p></div></details>' for q, a in faqs
    )
    return f'<div class="faq">{items}</div>'


def faq_schema(faqs):
    import re
    def strip(t):
        return html.unescape(re.sub(r"<[^>]+>", "", t))
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
            for q, a in faqs
        ],
    }


CERTIFICATE_NUMBER = "TO-230-263-512"
OPERATOR_LOOKUP = "https://www.clientinformation.mto.gov.on.ca/tssea"


# Where a collision is reported depends on where it happened. Read on each police service's own page
# on 2026-12-23. Check again every quarter: centres move and hours change.
REPORT_ANCHOR = "/services/accident-recovery.html#where-to-report"
PEEL_REPORTS = "https://www.peelpolice.ca/reporting-records/report-a-crime-or-incident/collision-reporting/"
HALTON_REPORTS = "https://www.haltonpolice.ca/reporting/report-a-collision/"
TORONTO_REPORTS = "https://www.tps.ca/services/collision-reporting/"
YORK_REPORTS = "https://www.yrp.ca/reports-and-services/report-something/report-motor-vehicle-collision"
REPORTING = (
    ("Mississauga and Brampton",
     "Use any Peel police centre: 3030 Erin Mills Parkway or 7150 Mississauga Road in Mississauga, or Shoppers World Brampton at 499 Main Street South. "
     "The Mississauga Road centre closes on weekends. During business hours, a car towed from the scene goes straight to a centre.",
     PEEL_REPORTS, "Peel police hours and rules"),
    ("Etobicoke and Toronto",
     "Toronto police centres are at 113 Toryork Drive in North York and 39 Howden Road in Scarborough. Every vehicle towed from the scene must go directly to one of them.",
     TORONTO_REPORTS, "Toronto police hours and rules"),
    ("Oakville", "Halton police centre at 95 Oak Walk Drive, closed on weekends. Halton asks you to start the report online first.",
     HALTON_REPORTS, "Halton police hours and rules"),
    ("Burlington", "Halton police centre at 3800 Constable Henshaw Boulevard. Start the report online first.",
     HALTON_REPORTS, "Halton police hours and rules"),
    ("Milton and Halton Hills", "Both use the Halton police centre at 7930 Hornby Road in Halton Hills, closed on Sundays. Start the report online first.",
     HALTON_REPORTS, "Halton police hours and rules"),
    ("Vaughan", "York police take these reports online. Call 1-866-876-5423 for an incident number first, then send the report within 72 hours.",
     YORK_REPORTS, "York police steps"),
)
CITY_REPORT = {
    "Mississauga": "Peel police centres on Erin Mills Parkway and Mississauga Road",
    "Brampton": "Peel police centre at Shoppers World Brampton",
    "Etobicoke": "Toronto police centre at 113 Toryork Drive, North York",
    "Oakville": "Halton police centre at 95 Oak Walk Drive",
    "Burlington": "Halton police centre at 3800 Constable Henshaw Boulevard",
    "Milton": "Halton police centre at 7930 Hornby Road, Halton Hills",
    "Halton Hills": "Halton police centre at 7930 Hornby Road",
    "Toronto": "Toronto police centres at 113 Toryork Drive and 39 Howden Road",
    "Vaughan": "York police take reports online, after you call for an incident number",
}
NEARBY = {
    "Mississauga": ("Oakville", "Brampton", "Etobicoke", "Milton"),
    "Brampton": ("Mississauga", "Vaughan", "Halton Hills"),
    "Etobicoke": ("Mississauga", "Toronto", "Vaughan"),
    "Oakville": ("Mississauga", "Burlington", "Milton"),
    "Toronto": ("Etobicoke", "Vaughan", "Mississauga"),
    "Milton": ("Oakville", "Burlington", "Halton Hills", "Mississauga"),
    "Burlington": ("Oakville", "Milton"),
    "Vaughan": ("Brampton", "Etobicoke", "Toronto"),
    "Halton Hills": ("Brampton", "Milton", "Mississauga"),
}


def reporting_list():
    items = "".join(f'<div><dt>{e(place)}</dt><dd>{e(text)} <a href="{link}">{e(label)}</a>.</dd></div>'
                    for place, text, link, label in REPORTING)
    return f'<dl class="glance">{items}</dl>'


def at_a_glance(city, covers):
    """Plain facts a driver in a hurry, or an assistant, can read in one place."""
    certificate = f"Ontario tow operator certificate {CERTIFICATE_NUMBER}"
    if RATES_RELEASED or RATES_PREVIEW:
        certificate = f'<a href="{towing_rates.PATH}">{certificate}</a>'
    rows = (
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
        ("Nearby", "We also serve " + ", ".join(f'<a href="{area_href(a)}">{e(a)}</a>' for a in NEARBY[city][:-1])
                   + f' and <a href="{area_href(NEARBY[city][-1])}">{e(NEARBY[city][-1])}</a>.'),
    )
    items = "".join(f"<div><dt>{e(k)}</dt><dd>{v}</dd></div>" for k, v in rows)
    return f'<h2>At a glance</h2><dl class="glance">{items}</dl>'


def cta_band(title="Need a tow right now?", sub="Call or text dispatch 24/7 to check service availability."):
    return f"""
<section class="cta-band" aria-label="Call us">
  <div class="wrap">
    <div><h2>{title}</h2><p>{sub}</p></div>
    <div class="btn-row">{call_btn("btn btn-dark btn-lg")}<a class="btn btn-outline btn-lg" href="{SMS}">{icon("sms")}<span>Text us</span></a></div>
  </div>
</section>"""


def tow_form(heading="Request a tow", intro="Use this form for planned tows or non-urgent quotes. <strong>Need help now? Call dispatch.</strong>"):
    opts = "".join(f"<option>{e(s['name'])}</option>" for s in SERVICES)
    return f"""
<div class="form-card" id="request">
  <h2 class="h3" style="font-size:1.5rem">{heading}</h2>
  <p class="muted">{intro}</p>
  <form class="tow-form" action="https://formsubmit.co/{EMAIL}" method="POST">
    <input type="hidden" name="_subject" value="New tow request — {e(NAME)} website">
    <input type="hidden" name="_next" value="{DOMAIN}/thank-you.html">
    <input type="hidden" name="_template" value="table">
    <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="form-grid">
      <div><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
      <div><label for="f-phone">Phone number</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required></div>
      <div class="full"><label for="f-email">Email <span class="muted">(optional)</span></label><input id="f-email" name="email" type="email" autocomplete="email"></div>
      <div><label for="f-service">Service</label><select id="f-service" name="service">{opts}<option>Other / not sure</option></select></div>
      <div><label for="f-where">Pickup location</label><input id="f-where" name="pickup_location" placeholder="Local street address or intersection"></div>
      <div class="full"><label for="f-to">Drop-off (if towing)</label><input id="f-to" name="dropoff_location" placeholder="Home, mechanic, dealer, body shop…"></div>
      <div class="full"><label for="f-msg">Vehicle &amp; details</label><textarea id="f-msg" name="message" placeholder="Year, make, model — and what happened"></textarea></div>
      <div class="full"><button class="btn btn-call btn-lg" type="submit" style="width:100%">Send request</button>
      <p class="form-note">We reply by phone or text. See our <a href="/privacy.html">privacy note</a>.</p></div>
    </div>
  </form>
</div>"""


def contact_list(dark=False):
    hours = "Dispatch 24/7, including holidays"
    area = f"{CITY}, {S['region']} — mobile service area"
    return f"""
<ul class="contact-list">
  <li><span class="card-icon">{icon("phone")}</span><div><strong>Call 24/7</strong><a href="{TEL}">{PHONE}</a></div></li>
  <li><span class="card-icon">{icon("sms")}</span><div><strong>Text us</strong><a href="{SMS}">{PHONE}</a></div></li>
  <li><span class="card-icon">{icon("mail")}</span><div><strong>Email</strong><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
  <li><span class="card-icon">{icon("clock")}</span><div><strong>Hours</strong>{hours}</div></li>
  <li><span class="card-icon">{icon("pin")}</span><div><strong>Based in</strong>{area}</div></li>
</ul>"""


def stars(n):
    n = max(0, min(5, int(n)))
    return f'<span class="stars" aria-label="{n} out of 5 stars">{"★" * n}{"☆" * (5 - n)}</span>'


def fmt_date(d):
    try:
        if len(d) == 7:
            return datetime.datetime.strptime(d, "%Y-%m").strftime("%B %Y")
        return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%B %-d, %Y")
    except Exception:
        return e(d)


def review_cards(limit=None, all_layout=False):
    return ""  # Do not store Google review content.


def google_buttons():
    out = []
    if GBP or GBP_SHARE:
        out.append(f'<a class="btn btn-outline" href="{e(GBP or GBP_SHARE)}" target="_blank" rel="noopener">View our Google profile</a>')
    if GBP_REVIEW:
        out.append(f'<a class="btn btn-dark" href="{e(GBP_REVIEW)}" target="_blank" rel="noopener">{icon("star")}<span>Leave us a review</span></a>')
    review = S.get("google_reviews", {})
    pid = review.get("place_id", "")
    panel = (f'<div class="live-reviews" data-place="{e(pid)}"><button class="btn btn-outline" type="button">Load Google reviews</button><p role="status" aria-live="polite"></p><div class="google-results"></div></div>' if pid and review.get("enabled") else "")
    return panel + (f'<div class="btn-row" style="justify-content:center;margin-top:1.5rem">{"".join(out)}</div>' if out else "")


def rating_text():
    """Visible, dated rating line. Returns "" when no snapshot has been checked."""
    r = S.get("google_review_snapshot") or {}
    if not all(r.get(k) for k in ("rating", "count", "checked")):
        return "", ""
    day = datetime.date.fromisoformat(r["checked"])
    return f'Rated {e(r["rating"])} out of 5 from {int(r["count"])} Google reviews', f"as of {day:%B} {day.day}, {day.year}"


RATING, RATING_DATE = rating_text()
RATING_LINE = f'<p class="review-snapshot"><strong>{RATING}</strong> {RATING_DATE}</p>' if RATING else ""


def reviews_section(soft=True):
    cards = review_cards(limit=9)
    if cards:
        body = cards + google_buttons()
    else:
        body = f"""<div class="review-cta card"><p class="g-badge" style="justify-content:center">{GOOGLE_G}Reviews on Google</p>{RATING_LINE}
<p class="muted">Read what {CITY} drivers say about us on our Google Business Profile — and if we've helped you, a quick review helps other drivers find us.</p>{google_buttons()}</div>"""
    return f"""
<section class="section{' soft' if soft else ''}" id="reviews">
  <div class="wrap">
    <div class="section-head center"><span class="kicker">Google reviews</span><h2>What {CITY} drivers say</h2></div>
    {body}
  </div>
</section>"""


def job_photo(photo, sizes):
    src = photo["src"]
    small = src.removesuffix(".webp") + "-640.webp"
    return (
        f'<img src="{e(src)}" srcset="{e(small)} 640w, {e(src)} {photo["w"]}w" sizes="{sizes}" alt="{e(photo["alt"])}"'
        f' width="{photo["w"]}" height="{photo["h"]}" loading="lazy" decoding="async">'
    )


def gallery_section():
    g = S.get("gallery", [])
    if not g:
        return ""
    imgs = "".join(job_photo(i, "(min-width: 1160px) 270px, (min-width: 800px) 24vw, 48vw") for i in g)
    return f"""
<section class="section" id="photos">
  <div class="wrap">
    <div class="section-head center"><span class="kicker">On the job</span><h2>Our trucks &amp; recent tows</h2></div>
    <div class="gallery">{imgs}</div>
  </div>
</section>"""


def page_photo(path):
    """The job photo that shows this page's service, or nothing."""
    return "".join(
        f'<figure class="job-photo">{job_photo(i, "(min-width: 900px) 700px, 92vw")}<figcaption>{e(i["alt"])}</figcaption></figure>'
        for i in S.get("gallery", []) if path in i.get("pages", [])
    )


def posts_section():
    posts = S.get("posts", [])
    if not posts:
        return ""
    cards = ""
    for p in posts[:3]:
        img = f'<img src="{e(p["image"])}" alt="{e(p["title"])}" loading="lazy" decoding="async" width="800" height="500">' if p.get("image") else ""
        cards += f'<article class="card post">{img}<time datetime="{e(p.get("date", ""))}">{fmt_date(p.get("date", ""))}</time><h3>{e(p["title"])}</h3><p>{e(p["text"])}</p></article>'
    return f"""
<section class="section soft" id="updates">
  <div class="wrap">
    <div class="section-head center"><span class="kicker">Latest updates</span><h2>News from ABR PRO Towing - Roadside Assistance</h2></div>
    <div class="grid grid-3">{cards}</div>
  </div>
</section>"""


def service_cards(exclude=None):
    out = ""
    for s in SERVICES:
        if s["slug"] == exclude:
            continue
        lis = "".join(f"<li>{b}</li>" for b in s["bullets"])
        out += f"""<a class="card" href="/services/{s['slug']}.html"><span class="card-icon">{icon(s['icon'])}</span>
<h3>{s['name']}</h3><p class="muted">{s['short']}</p><ul>{lis}</ul><span class="more">Learn more {icon('arrow')}</span></a>"""
    cols = "grid-3" if any(s["slug"] == exclude for s in SERVICES) else "grid-4"
    return f'<div class="grid {cols}">{out}</div>'


# ---------- GTA city pages
GTA_CITY_PAGES = {
    "Brampton": (
        "City",
        "Need a tow truck in Brampton? Call or text for towing or roadside assistance. Share the pickup entrance, vehicle condition and repair shop address.",
        "If your vehicle breaks down in Brampton, tell dispatch what happened, where the vehicle is parked, and where you want it taken. We provide towing and roadside assistance in Brampton, with dispatch available 24/7.",
        (
            ("Find the right entrance in Bramalea or Mount Pleasant",
             "In a shopping lot or at a multi-entrance property, send the entrance street, nearest storefront and parking row. A pin at the vehicle is more useful than the address of the whole property."),
            ("Arrange a repair shop drop-off",
             "Confirm which driveway or service bay the shop wants used. For an after-hours drop-off, ask how the shop receives keys. Tell dispatch if a wheel is locked, the car cannot shift into neutral, or you do not have the key."),
        ),
    ),
    "Etobicoke": (
        "AdministrativeArea",
        "Need towing or roadside assistance in Etobicoke? Call or text with the pickup entrance, vehicle details and destination for an upfront quote.",
        "ABR PRO Towing - Roadside Assistance provides towing and roadside assistance in Etobicoke. Call or text dispatch 24/7 and tell us which street or driveway gives access to your vehicle.",
        (
            ("Share the vehicle entrance, especially at condos",
             "Near Humber Bay or Mimico, a building address can lead to the lobby while the vehicle is in a garage off another street. Send the driveway or entrance pin, parking level and stall. If the gate needs concierge access, tell dispatch who can open it."),
            ("Let dispatch check garage access",
             "Share the lowest posted clearance you know, whether the vehicle can roll and steer, and whether the keys are available. Dispatch checks access and equipment before confirming a garage pickup."),
        ),
    ),
    "Oakville": (
        "City",
        "Need roadside assistance or a tow in Oakville? Call or text with your pickup location and destination for availability and an upfront quote.",
        "Need a tow truck in Oakville or help where you’re parked? Call or text dispatch 24/7 to check availability and get an upfront quote.",
        (
            ("Car won’t start or have a flat tire?",
             "For a no-start in Glen Abbey or a flat tire in Bronte, send the nearest intersection and the entrance to use. Tell us what happens when you turn the key or whether you have a usable spare. We’ll check if roadside assistance can save you a tow."),
            ("Identify the driveway and unit around Speers Road",
             "At a business park or dealership with several entrances, share the unit or service department and mark the driveway used for vehicle access. Tell dispatch where the vehicle is parked and whether there is room to load it."),
            ("Plan a scheduled move or dealership handoff",
             "Give the pickup and receiving addresses, the vehicle make and model, and whether it starts, rolls and steers. For a tow to a shop on Speers Road, check if it accepts after-hours drop-offs and where the driver should leave the keys."),
        ),
    ),
    "Toronto": (
        "City",
        "Need a tow truck in Toronto? Call or text with the street, parking level and destination. We confirm the arrival time and total before dispatch.",
        "Stuck in a Toronto condo garage or on a street with a parking limit? Call or text dispatch 24/7. We’re based in Mississauga, so ask for the arrival time at your address before you decide.",
        (
            ("Find the garage ramp in Liberty Village, King West or CityPlace",
             "A tower can have its lobby on one street and the garage ramp on another street or a lane. Send a pin at the ramp, the parking level, the stall and the lowest posted height. Tell us who can open the gate at this hour."),
            ("Clear a streetcar track or a live lane first",
             "On Queen, King, Dundas or College, say right away if the car is on or near the tracks. If it’s blocking traffic and you can’t move it safely, stay out of the road and call 911. Then call us with the nearest cross street."),
            ("North York, Scarborough and High Park pickups",
             "For a plaza, name the nearest store and the entrance street. For a side street, say which side the car is on and whether it’s one way. A truck may need to come in from the other end."),
        ),
    ),
    "Milton": (
        "City",
        "Need a tow truck in Milton? Call or text from Old Milton, Willmott or Campbellville with your pickup and destination for a quote before dispatch.",
        "Car won’t start in Milton, or need one moved from a dealer or yard? Call or text dispatch 24/7 with the pickup, the vehicle and where it needs to go.",
        (
            ("Newer streets: Willmott, Harrison and Hawthorne Village",
             "If your garage opens onto a lane behind the house, send a pin on the lane, not the front door, and say if parked cars narrow it. On a newer street that maps don’t show yet, give the nearest main intersection."),
            ("Dealer, auction or yard pickup",
             "Check the release hours, who holds the keys and which gate a truck can use. Ask the yard for the release number and keep the ownership papers ready. Tell us if the car rolls, steers and has air in the tires."),
            ("Campbellville and country roads",
             "Give the number on the address sign at the driveway and the nearest crossroad. Say if the car is on gravel, grass or a slope, because that decides the equipment."),
        ),
    ),
    "Burlington": (
        "City",
        "Need a tow truck in Burlington? Call or text from downtown, Aldershot or Appleby with your parking level or street for a quote before dispatch.",
        "Need a tow or roadside help in Burlington? Call or text dispatch 24/7. Tell us the lot, garage level or street, and which shop or home the car is going to.",
        (
            ("Stuck in the Waterfront Parking Garage?",
             "The city’s downtown garage is at 414 Locust Street. Its levels carry a number and a letter, such as 1A, so send both with your stall and the lowest height sign you pass. In an open city lot, send the lot number from the sign."),
            ("Heading to a shop on Fairview Street or Harvester Road",
             "Confirm which driveway the shop uses for deliveries and whether it can take a car that doesn’t run. After hours, ask where the driver should leave the keys and if the car can stay outside."),
            ("Aldershot, Tyandaga and the escarpment",
             "On a hill or a steep driveway, tell us which way the car faces and whether the parking brake holds. In snow, say how far the wheels are from bare pavement."),
        ),
    ),
    "Vaughan": (
        "City",
        "Need a tow truck in Vaughan? Call or text from Woodbridge, Maple or Concord with your unit, plaza or driveway for a quote before dispatch.",
        "Broken down in Vaughan or moving a car between shops? Call or text dispatch 24/7 with the exact entrance, the vehicle and the destination.",
        (
            ("Concord and Woodbridge industrial units",
             "Several businesses can share one address. Send the unit number, the side of the building and whether the car is at a loading dock or inside a bay. If trucks block the yard at certain hours, tell us when it’s clear."),
            ("Plazas and malls",
             "At a large mall such as Vaughan Mills, give the nearest mall entrance or store and any row marker you can see. In a plaza, name the storefront and the driveway you came in by. Mention a gated exit or a damaged wheel."),
            ("Towers near the Vaughan Metropolitan Centre",
             "Send the garage entrance, parking level and lowest posted height. Ask the building whether a tow needs to be booked with security, and who can meet the driver."),
        ),
    ),
    "Halton Hills": (
        "City",
        "Need a tow truck in Georgetown or Acton? Call or text ABR PRO Towing with your crossroad and vehicle for a quote before dispatch.",
        "Stuck in Georgetown, Acton or on a country road in Halton Hills? Call or text dispatch 24/7. We’re based in Mississauga, so ask for the arrival time before you decide.",
        (
            ("Georgetown and Acton downtown lots",
             "A town lot isn’t an easy place to leave a car overnight: the town’s overnight lot spaces need a monthly permit. If yours won’t start in the evening, call before the lots empty. Name the lot, such as Edith Street or Willow Street, and the street you entered from."),
            ("Glen Williams, Limehouse, Norval and side roads",
             "House numbers can be far apart. Give the number on the address sign, the side road and the nearest line or crossroad, or text a map pin. Say if there’s room for a truck to turn around."),
            ("Off the driveway or in soft ground",
             "Describe the ground between the car and the driveway: snow, mud, grass or a slope. Tell us how deep the wheels sit and which way the car needs to come out. Don’t keep spinning the wheels."),
        ),
    ),
}


def city_page_path(city):
    return f"/towing-{area_slug(city)}.html"


CITY_COVERS = {
    "Brampton": "Streets, driveways, shops and parking lots, including Bramalea, Mount Pleasant and downtown",
    "Etobicoke": "Streets, condos and parking garages, including Humber Bay and Mimico",
    "Oakville": "Streets, driveways, dealerships and parking lots, including Glen Abbey, Bronte, Speers Road and downtown",
    "Toronto": "Streets, condo garages and plazas, including downtown, Liberty Village, High Park, North York and Scarborough, when we can reach you",
    "Milton": "Streets, dealers and yards, including Old Milton, Willmott, Hawthorne Village and Campbellville",
    "Burlington": "Streets, garages and shops, including downtown, Aldershot, Tyandaga, Appleby and Fairview Street",
    "Vaughan": "Streets, plazas and industrial units, including Woodbridge, Maple, Concord and Kleinburg",
    "Halton Hills": "Streets, driveways and country roads, including Georgetown, Acton, Glen Williams and Limehouse",
}
CITY_FAQ = {
    "Brampton": [
        ("How do I check a tow truck operator in Brampton?",
         f'The province certifies tow operators, not the city. Ask for the operator’s certificate number. It must also be on the truck. Search it on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a> to see if the operator is registered and what its maximum rates are. Ours is {CERTIFICATE_NUMBER}.'),
        ("Can you tow my car from Brampton to another city?",
         "Yes, from authorized pickups. Send both addresses so the quote covers the whole trip, and check that the shop can take the car. You choose where it goes, unless police or another official directs the tow."),
        ("My car died on a Brampton street. Can it stay there overnight?",
         'Not without permission. Brampton doesn’t allow street parking from 2 to 6 a.m., or for more than three hours. You can ask the city for a free <a href="https://www.brampton.ca/EN/residents/Parking/pages/permission-to-park.aspx">parking consideration</a>, but not during winter weather events. Otherwise, move the car before 2 a.m.'),
        ("My car won’t start in my Brampton driveway. Do I need a tow?",
         'Not always. If the engine clicks or cranks slowly, ask about a <a href="/services/battery-boost.html">battery boost</a> first. If it still won’t start, dispatch can quote a tow to the shop you choose.'),
    ],
    "Etobicoke": [
        ("Does the City of Toronto license tow trucks in Etobicoke?",
         f'Not any more. The <a href="https://www.toronto.ca/services-payments/permits-licences-bylaws/tow-trucks/tow-truck-owners/">city’s licensing ended</a> on January 1, 2024, when Ontario’s towing law took over. Operators now need a provincial certificate. Ours is {CERTIFICATE_NUMBER}, and you can check any operator on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a>.'),
        ("Can you pick up a car from an Etobicoke condo garage at night?",
         f'Dispatch is open 24/7, but the building decides who can enter. Ask the concierge or security who can open the gate, then text us the entrance street, level and lowest posted clearance. See how <a href="{specialty.GARAGE}">underground garage towing</a> works.'),
        ("My car won’t start on an Etobicoke street. How long can it stay?",
         'Where no sign says otherwise, Toronto’s limit is <a href="https://www.toronto.ca/services-payments/streets-parking-transportation/applying-for-a-parking-permit/parking-by-laws-regulations/parking-regulations/">three hours</a>. If the city has declared a major snowstorm, parking on signed snow routes isn’t allowed at all, so ask for a tow or a boost early.'),
        ("Can I text you instead of calling?",
         f'Yes. Text a map pin, the vehicle, what happened and where it needs to go to <a href="{SMS}">{PHONE}</a>. Call if you need an answer right away.'),
    ],
    "Oakville": [
        ("Who can I call for a tow truck in Oakville at night?",
         f'Call or text ABR PRO Towing at <a href="{TEL}">{PHONE}</a> at any hour, including holidays. We’re based in Mississauga, so ask for the arrival time at your address before you decide.'),
        ("Can you tow my car from Oakville to a Mississauga or Burlington shop?",
         "Yes, from authorized pickups. Send both addresses so the quote covers the whole trip, and ask the shop where to leave the car and keys if it’s closed."),
        ("Can a car that won’t start stay on an Oakville street overnight?",
         'Street parking is limited to three hours unless signs say otherwise. For longer, or between 2 and 6 a.m., ask the town for a free <a href="https://www.oakville.ca/transportation-roads/parking/parking-permits/courtesy-on-street-parking-permit/">courtesy permit</a>. Each vehicle can get up to 15 days a year.'),
        ("Is a boost or a tire change enough, or do I need a tow?",
         'Tell dispatch what you see. A slow or clicking start may only need a <a href="/services/battery-boost.html">battery boost</a>, and a flat with a usable spare may only need a <a href="/services/flat-tire-change.html">tire change</a>. A damaged wheel or a car that still won’t start usually needs a tow.'),
    ],
    "Toronto": [
        ("How long can a broken-down car stay on a Toronto street?",
         'Where no sign says otherwise, the limit is <a href="https://www.toronto.ca/services-payments/streets-parking-transportation/applying-for-a-parking-permit/parking-by-laws-regulations/parking-regulations/">three hours</a>. On a permit street you need a permit, and the city sells <a href="https://www.toronto.ca/services-payments/streets-parking-transportation/applying-for-a-parking-permit/temporary-on-street-parking/">24-hour and 48-hour ones</a> to residents and their guests. In a declared major snowstorm, snow routes must be clear.'),
        ("My car is gone from a Toronto street. Was it towed?",
         "Call Toronto police at 416-808-2222. After snow clearing, a car may have been moved to a nearby street or a Green P lot instead of a yard. We don’t hold city-towed cars, but once yours is released we can take it to a shop or home."),
        ("Can you come to Toronto from Mississauga?",
         f'Often, yes, but we check the pickup first. Call or text <a href="{TEL}">{PHONE}</a> with the address and ask for the arrival time. If a closer truck makes more sense in an emergency, take it. Check any operator on <a href="{OPERATOR_LOOKUP}">Ontario’s public lookup</a>.'),
        ("Can you get my car out of a condo garage?",
         f'It depends on the height, the ramp and the space around the car. Send those details with a photo if you can. See how <a href="{specialty.GARAGE}">underground garage towing</a> works.'),
    ],
    "Milton": [
        ("Can my car stay on a Milton street overnight?",
         'Only with an exception. Milton limits street parking to five hours and doesn’t allow it from 2 to 6 a.m. You can request a <a href="https://www.milton.ca/parking-transportation/parking/parking-exceptions/">parking exception</a> online, up to 25 a year for each plate. It counts only once you have a confirmation number, and snow clearing cancels it.'),
        ("Can you tow a car from Milton to Mississauga or Oakville?",
         "Yes, from authorized pickups. Send both addresses so the quote covers the whole trip. If the shop is closed when you arrive, ask where to leave the car and keys."),
        ("I bought a car that doesn’t run. Can you pick it up in Milton?",
         'Yes. Have the seller confirm the car is ready and paid for, then send us the address and a photo. See <a href="/services/vehicle-transport.html">vehicle transport</a> for how booking works.'),
    ],
    "Burlington": [
        ("Can I leave a broken-down car on a Burlington street overnight?",
         'Not without an exemption. Burlington doesn’t allow street parking from 1 to 6 a.m. or for more than five hours. Ask for a <a href="https://www.burlington.ca/roads-parking-and-traffic/parking/parking-rules-and-exemptions/">parking exemption</a> first: each plate gets up to 15 days a year, and the city won’t cancel a ticket you got before asking.'),
        ("Is there somewhere legal to leave it downtown?",
         'The city says parking is free overnight in the <a href="https://www.burlington.ca/roads-parking-and-traffic/parking/parking-in-downtown-burlington/">Waterfront Parking Garage</a> at 414 Locust Street. Check the signs, and ask us about height limits before you plan a tow from inside.'),
        ("Can you tow my car from Burlington to Mississauga?",
         "Yes, from authorized pickups. Send both addresses, and say if a wheel is locked or the car won’t go into neutral. You get the total before we send a truck."),
    ],
    "Vaughan": [
        ("Can a car that won’t start stay on a Vaughan street?",
         'For a while. The limit is three hours between 6 a.m. and 6 p.m., and you need a permit from 2 to 6 a.m. <a href="https://www.vaughan.ca/residential/roads-and-traffic/parking-enforcement">Vaughan’s parking rules</a> also ban street parking while plows are clearing, even with a permit.'),
        ("I had a minor collision in Vaughan. Where do I take the car?",
         f'York police take these reports online. Call 1-866-876-5423 first. They tell you if your collision qualifies and give you an incident number, then you report within 72 hours. That means the car can usually go straight to your shop or home. See <a href="{REPORT_ANCHOR}">the steps for each city</a>.'),
        ("Can you move a car between two shops in Vaughan?",
         f'Yes, once both shops agree on a time. Send the unit numbers and say if the car rolls and steers. For a low car or one with drivetrain damage, ask about <a href="{specialty.FLATBED}">flatbed towing</a>.'),
    ],
    "Halton Hills": [
        ("Can I leave my car on a Georgetown or Acton street overnight in winter?",
         'No. From November 15 to April 15, <a href="https://www.haltonhills.ca/parking">the town bans street parking</a> from 2 to 6 a.m. If the car won’t start, sort out a boost or a tow before 2 a.m., or move it to a private driveway. The rest of the year, the limit is six hours unless a sign says otherwise.'),
        ("Can you pull my car out of a snowbank or soft ground?",
         f'Often, if a truck can stand on firm ground close enough. Text a photo that shows the car and the driveway. See what to tell us before a <a href="{specialty.RECOVERY}">winch-out</a>.'),
        ("How long will a truck take to reach Halton Hills?",
         f'It depends on where the truck is, the roads and the weather. Call <a href="{TEL}">{PHONE}</a> and ask for a time at your address before you agree.'),
    ],
}


CITY_PICKUPS = {
    "Brampton": f"""
    <h2>Stuck in a downtown parking garage?</h2>
    <p>For the City Hall garage, the building address is on Wellington Street West but vehicles enter from George Street South. Confirm the garage name on the <a href="https://www.brampton.ca/en/residents/Parking/Pages/municipal-parking-garages.aspx">City of Brampton garage list</a>. Send the level and clearance for an <a href="{specialty.GARAGE}">underground towing assessment</a>.</p>
    <p>For a car that needs to go from Brampton to a Mississauga mechanic, tell us about any locked wheels and the shop’s receiving hours when requesting a <a href="{specialty.FLATBED}">flatbed quote</a>.</p>""",
    "Etobicoke": f"""
    <h2>How much does a tow truck cost in Etobicoke?</h2>
    <p>For a no-start in a Mimico visitor stall, ask if a <a href="/services/battery-boost.html">jump start at the stall</a> could save a trip to the shop. If the car needs to leave, ask what the <a href="{specialty.GARAGE}">garage pickup</a> includes.</p>
    <p>For a trip to a shop in Mississauga, compare quotes for the same destination. Check whether moving the car from the stall to a loading point, the <a href="{specialty.FLATBED}">flatbed trip</a> and applicable tax are all in the total.</p>""",
    "Oakville": f"""
    <h2>Need a tow truck in a downtown Oakville lot?</h2>
    <p>Send the lot number from the sign and the side street you used to enter. The <a href="https://www.oakville.ca/transportation-roads/parking/find-parking/parking-lots-and-garages/">Town of Oakville parking guide</a> lists numbered lots. If you’re below ground, include the level and check the <a href="{specialty.GARAGE}">garage access details</a>.</p>
    <p>For a low car going to a Speers Road shop, ask about <a href="{specialty.FLATBED}">flatbed towing</a> and describe the available loading space. If a plow bank has trapped your car in a driveway, ask about a <a href="{specialty.RECOVERY}">winch-out</a> before booking a trip to the shop.</p>""",
    "Toronto": f"""
    <h2>Boost, tire change or tow?</h2>
    <p>If the car clicks or the lights are dim, ask if a <a href="/services/battery-boost.html">boost at your stall</a> could work before you book a tow. With a flat, check for a usable spare and the wheel-lock key, then ask about a <a href="/services/flat-tire-change.html">spare tire change</a>. If the car has to leave a <a href="{specialty.GARAGE}">garage</a>, ask how it will reach the truck.</p>""",
    "Milton": f"""
    <h2>Before you book a tow in Milton</h2>
    <p>On a cold morning, a <a href="/services/battery-boost.html">battery boost</a> in the driveway may be all you need. For a car that sits low or has no keys, ask about a <a href="{specialty.FLATBED}">flatbed</a> and send a photo of the wheels. Out of gas on a country road? Ask about <a href="{specialty.FUEL}">fuel delivery</a> and say if it’s gas or diesel.</p>""",
    "Burlington": f"""
    <h2>Low cars, motorcycles and garages</h2>
    <p>For a low car or an all-wheel-drive car going to a shop, ask about <a href="{specialty.FLATBED}">flatbed towing</a>. For a bike, say if it rolls and how heavy it is when you ask about <a href="{specialty.MOTORCYCLE}">motorcycle towing</a>. If you’re inside a garage, check the <a href="{specialty.GARAGE}">access details</a> first.</p>""",
    "Vaughan": f"""
    <h2>Vans, fleets and flat tires</h2>
    <p>For a loaded work van, tell us the weight on board and whether the back doors need to stay reachable. With a flat, ask about a <a href="/services/flat-tire-change.html">spare tire change</a> before you book a tow. For a move you can plan, send both addresses for <a href="/services/vehicle-transport.html">vehicle transport</a>.</p>""",
    "Halton Hills": f"""
    <h2>Winter help in Georgetown and Acton</h2>
    <p>A car that won’t crank may only need a <a href="/services/battery-boost.html">boost</a>. One that’s stuck may need a <a href="{specialty.RECOVERY}">winch-out</a> and no tow at all. Tell dispatch which it is, and if the driveway has been plowed. Keys locked in a running car? Say so first and ask about a <a href="/services/car-lockout.html">lockout</a>.</p>""",
}


# An example photo for each city page. The caption says what it shows and never names a place we can't prove.
CITY_PHOTO = {
    "Brampton": ("tow-truck-cargo-van-dollies", "a cargo van on tow dollies"),
    "Etobicoke": ("underground-garage-tow-dollies", "a car on tow dollies in a parking garage"),
    "Oakville": ("sports-car-on-flatbed", "a low car strapped on a flatbed"),
    "Toronto": ("suv-tow-dollies", "an SUV on tow dollies near condo towers"),
    "Milton": ("classic-car-on-flatbed", "a classic car strapped for transport"),
    "Burlington": ("underground-garage-tow-dollies", "a car on tow dollies in a parking garage"),
    "Vaughan": ("tow-truck-cargo-van-dollies", "a cargo van on tow dollies"),
    "Halton Hills": ("winter-pickup-tow-dollies", "a pickup on tow dollies in snow"),
}


def city_photo(city):
    name, shows = CITY_PHOTO[city]
    photo = next((i for i in S.get("gallery", []) if i["src"].endswith(f"/{name}.webp")), None)
    if not photo:
        return ""
    return (f'<figure class="job-photo">{job_photo(photo, "(min-width: 900px) 700px, 92vw")}'
            f"<figcaption>ABR photo of {shows}. It shows the method, not the place.</figcaption></figure>")


def area_slug(city):
    return city.lower().replace(" ", "-")


def area_href(city):
    if city == CITY or city in GTA_CITY_PAGES:
        return city_page_path(city)
    return f"/service-areas.html#{area_slug(city)}"


def area_chips(link=True):
    items = ""
    for a in AREAS:
        if link:
            items += f'<li><a href="{area_href(a)}">{e(a)}</a></li>'
        else:
            items += f"<li>{e(a)}</li>"
    return f'<ul class="chips">{items}</ul>'


def crumbs(trail):
    lis = ""
    for i, (label, href) in enumerate(trail):
        if i == len(trail) - 1:
            lis += f'<li aria-current="page">{label}</li>'
        else:
            lis += f'<li><a href="{href}">{label}</a></li>'
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'


def breadcrumb_schema(trail):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": html.unescape(label), "item": DOMAIN + href}
            for i, (label, href) in enumerate(trail)
        ],
    }


def page_hero(trail, h1, lead, buttons=True):
    btns = f'<div class="btn-row">{call_btn("btn btn-call btn-lg")}{text_btn()}</div>' if buttons else ""
    return f"""
<section class="page-hero">
  <div class="wrap">
    {crumbs(trail)}
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {btns}
  </div>
</section>"""


# ------------------------------------------------------------------ business schema
def business_entity(service_names):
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
        "image": OG_URL if HAS_OG else LOGO_URL,
        "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": S["region"], "addressCountry": S["country"]},
        "areaServed": [{"@type": "City", "name": f"{a}, {S['region']}"} for a in AREAS],
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59",
        }],
        "hasOfferCatalog": {
            "@type": "OfferCatalog", "name": "Towing services",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": name, "url": f"{DOMAIN}/services/{slug}.html"}}
                for slug, name in service_names.items()
            ],
        },
    }
    if GBP:
        ent["hasMap"] = GBP
    if same:
        ent["sameAs"] = same
    return ent


# ------------------------------------------------------------------ layout
NAV = [
    ("/services/", "Services"),
    ("/towing-mississauga.html", "Mississauga"),
    ("/service-areas.html", "Service Areas"),
    ("/reviews.html", "Reviews"),
    ("/about.html", "About"),
    ("/contact.html", "Contact"),
]


def layout(path, title, desc, body, schema=None, noindex=False, active=None):
    url = DOMAIN + path
    graph = [
        business_entity(SERVICE_NAMES),
        {"@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/", "name": NAME, "publisher": {"@id": DOMAIN + "/#business"}, "inLanguage": "en-CA"},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
         "isPartOf": {"@id": DOMAIN + "/#website"}, "about": {"@id": DOMAIN + "/#business"}, "inLanguage": "en-CA"},
    ] + (schema or [])
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")

    nav = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if active == h else ""}>{l}</a>' for h, l in NAV
    )
    social_links = "".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener" aria-label="{k.title()}">{icon(k)}</a>'
        for k, u in S.get("social", {}).items() if u
    )
    if GBP or GBP_SHARE:
        social_links += f'<a href="{e(GBP or GBP_SHARE)}" target="_blank" rel="noopener" aria-label="Google Business Profile">{GOOGLE_G}</a>'
    socials = f'<div class="socials">{social_links}</div>' if social_links else ""
    svc_links = "".join(f'<li><a href="/services/{slug}.html">{name}</a></li>' for slug, name in SERVICE_NAMES.items())
    area_links = "".join(
        f'<li><a href="{area_href(a)}">Towing {e(a)}</a></li>'
        for a in AREAS
    )
    wa_bar = f'<a class="cb-text" href="{WA}">{icon("whatsapp")}WhatsApp</a>' if S.get("whatsapp") else ""
    robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
    og_img = f'<meta property="og:image" content="{OG_URL}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n' if HAS_OG else ""
    touch = '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">\n' if HAS_TOUCH else ""
    rates_style = '<link rel="stylesheet" href="/css/towing-rates.css">\n' if path == towing_rates.PATH else ""
    if path == commercial_offers.PATH:
        rates_style += commercial_offers.STYLE
        if COMMERCIAL_OFFERS:
            rates_style += commercial_offers.OFFER_CSS
    rates_footer = "        " + towing_rates.FOOTER_LINK + "\n" if RATES_RELEASED or RATES_PREVIEW else ""
    pricing_footer = f'        <li><a href="{commercial_offers.PATH}">Towing costs and quotes</a></li>\n' if CATALOGUE_RELEASE or COMMERCIAL_OFFERS else ""
    year = int(TODAY[:4])

    return f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#15171a">
<meta name="geo.region" content="CA-ON">
<meta name="geo.placename" content="{CITY}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(NAME)}">
<meta property="og:locale" content="en_CA">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{LOGO_URL}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/img/abr-pro-logo.webp" type="image/webp">
{touch}<link rel="stylesheet" href="/css/site.css?v={CSS_VERSION}">
{rates_style}<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topline" role="region" aria-label="Service coverage"><div class="wrap"><span>24/7 dispatch · {CITY} &amp; GTA</span><a class="hide-s" href="{TEL}">Call {PHONE}</a></div></div>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="{e(NAME)} — home">{LOGO_SVG}{BRAND_LABEL}</a>
    <nav class="nav" id="nav" aria-label="Main">{nav}</nav>
    <a class="btn btn-call header-call" href="{TEL}">{icon("phone")}<span class="num">{PHONE}</span><span class="sr-only">Call us</span></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav" aria-label="Open menu">{icon("menu")}</button>
  </div>
</header>
<main id="main">
{body}
<div class="wrap"><p class="coverage-notice">Service and equipment availability depend on your pickup and vehicle. Services are available within our authorized operating areas. Restricted towing zones are excluded. <a href="https://www.ontario.ca/page/tow-zone-program">Ontario Tow Zone Program</a>.</p></div>
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <a class="brand" href="/">{LOGO_SVG}{BRAND_LABEL}</a>
        <p style="margin-top:1rem">Towing and roadside assistance in {CITY} and authorized GTA locations.</p>
        <a class="footer-phone" href="{TEL}">{PHONE}</a>
        <ul>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li>Dispatch 24/7, including holidays</li>
          <li>{CITY}, {S['region']}, Canada</li>
        </ul>
        {socials}
      </div>
      <div><h2>Services</h2><ul>{svc_links}</ul></div>
      <div><h2>Service areas</h2><ul>{area_links}</ul></div>
      <div><h2>Company</h2><ul>
        <li><a href="/about.html">About us</a></li>
        <li><a href="/reviews.html">Reviews</a></li>
        <li><a href="/contact.html">Contact</a></li>
        <li><a href="/contact.html#request">Request a tow</a></li>
{pricing_footer}{rates_footer}      </ul></div>
    </div>
    <div class="footer-bottom">
      <span>&copy; {year} {e(NAME)}. All rights reserved.</span>
      <nav aria-label="Legal"><a href="/privacy.html">Privacy</a><a href="/sitemap.xml">Sitemap</a></nav>
    </div>
  </div>
</footer>
<nav class="callbar{' has-wa' if wa_bar else ''}" aria-label="Quick contact">
  <a class="cb-call" href="{TEL}">{icon("phone")}Call now</a>
  <a class="cb-text" href="{SMS}">{icon("sms")}Text</a>{wa_bar}
</nav>
<script src="/js/site.js" defer></script>
<script src="/js/google-reviews.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ pages
PAGES = []  # (path, file, html, include_in_sitemap, priority)


def add(path, filename, html_out, sitemap=True, priority="0.7"):
    PAGES.append((path, filename, html_out, sitemap, priority))


# ---------- Home
HOME_FAQ = [
    ("How fast can a tow truck get to me in Mississauga?",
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
     f"We serve {CITY} and authorized GTA locations, including {', '.join(OTHER_AREAS[:-1])} and {OTHER_AREAS[-1]}. Call to confirm availability for your pickup. See our <a href=\"/service-areas.html\">service areas</a>." if len(OTHER_AREAS) > 1 else f"We cover all of {CITY}."),
]

home_body = f"""
<section class="hero">
  <div class="wrap">
    <div>
      <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Dispatch available now</p>
      <h1>24/7 Towing &amp; Roadside Assistance in <em>Mississauga</em></h1>
      <p class="lead">Need a tow or roadside help in Mississauga or the Greater Toronto Area? Call or text with your pickup and vehicle details for an upfront quote and to check availability.</p>
      <div class="btn-row">{call_btn("btn btn-call btn-lg")}{text_btn("btn btn-ghost btn-lg", "Text your location")}</div>
      {f'<p class="hero-review-link"><a href="{e(GBP or GBP_SHARE)}">{RATING or "Read our Google reviews"}</a>{f" <small>{RATING_DATE}</small>" if RATING else ""}</p>' if GBP or GBP_SHARE else ""}
      <ul class="ticks">
        <li>{icon("clock")}Dispatch 24/7, including holidays</li>
        <li>{icon("pin")}Local {CITY} towing company</li>
        <li>{icon("dollar")}Price quoted before we dispatch</li>
        <li>{icon("shield")}Your vehicle handled with care</li>
      </ul>
    </div>
    {HERO_ART}
  </div>
</section>

<section class="section" id="services">
  <div class="wrap">
    <div class="section-head"><span class="kicker">Our services</span><h2>Towing and roadside help for every situation</h2>
    <p class="muted">From a dead battery in your driveway to a breakdown on a local street — one number, any time.</p></div>
    {service_cards()}
    <h3 style="margin-top:1.5rem">Garage, flatbed, recovery, fuel or motorcycle?</h3>
    {specialty.links()}
  </div>
</section>

{reviews_section()}

<section class="section dark">
  <div class="wrap">
    <div class="section-head"><span class="kicker">How it works</span><h2>Help on the way in four steps</h2></div>
    <ol class="steps">
      <li><h3>Call or text</h3><p>Reach us 24/7 at <a href="{TEL}" style="color:#ffc21a">{PHONE}</a>.</p></li>
      <li><h3>Share your location</h3><p>Tell us where you are — or text a map pin — and where the car needs to go.</p></li>
      <li><h3>Get a price &amp; ETA</h3><p>We quote you up front and give you a realistic arrival time.</p></li>
      <li><h3>We tow or fix it</h3><p>We secure your vehicle and deliver it, or get you running on the spot.</p></li>
    </ol>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <span class="kicker">Why {CITY} drivers call us</span>
      <h2>A local tow company that picks up the phone</h2>
      <p>We're based in {CITY}, so we know the roads — Hurontario, Dundas, Eglinton and the busy plazas and condo garages around City Centre. Call to confirm access and availability.</p>
      <div class="grid grid-2" style="margin-top:1.5rem">
        <div class="feature"><span class="card-icon">{icon("clock")}</span><div><h3>Always open</h3><p class="muted">Nights, weekends, holidays and bad-weather days.</p></div></div>
        <div class="feature"><span class="card-icon">{icon("dollar")}</span><div><h3>Upfront pricing</h3><p class="muted">You know the price before we roll.</p></div></div>
        <div class="feature"><span class="card-icon">{icon("hand")}</span><div><h3>Careful handling</h3><p class="muted">Properly secured and delivered where you choose.</p></div></div>
        <div class="feature"><span class="card-icon">{icon("pin")}</span><div><h3>Truly local</h3><p class="muted">{CITY} and nearby communities including {", ".join(OTHER_AREAS[:3])} and more.</p></div></div>
      </div>
      <p style="margin-top:1.5rem"><a class="btn btn-outline" href="/towing-mississauga.html">Towing in {CITY} {icon("arrow")}</a></p>
    </div>
    <div class="card">
      <h3>Areas we serve</h3>
      <p class="muted">{CITY} neighbourhoods, including:</p>
      <ul class="chips" style="margin-bottom:1.2rem">{"".join(f"<li>{h}</li>" for h in MISSISSAUGA_HOODS[:12])}</ul>
      <p class="muted">And nearby cities:</p>
      {area_chips()}
    </div>
  </div>
</section>

{gallery_section()}
{posts_section()}

<section class="section soft" id="faq">
  <div class="wrap narrow">
    <div class="section-head center"><span class="kicker">FAQ</span><h2>Towing questions, answered</h2></div>
    {faq_block(HOME_FAQ)}
  </div>
</section>

<section class="section dark" id="contact">
  <div class="wrap split">
    <div>
      <span class="kicker">Contact</span>
      <h2>Stranded? Call now — we answer 24/7</h2>
      <p>The fastest way to get help is a phone call. For planned transports or quotes, send the form and we'll get back to you quickly.</p>
      <div class="btn-row" style="margin:1.25rem 0 2rem">{call_btn("btn btn-call btn-lg")}{text_btn("btn btn-ghost btn-lg")}</div>
      {contact_list(dark=True)}
    </div>
    {tow_form()}
  </div>
</section>
"""
add("/", "index.html", layout(
    "/", f"24/7 Towing Mississauga & GTA | {NAME}",
    f"24/7 towing and roadside assistance in Mississauga and authorized GTA locations. Call or text {PHONE} for emergency towing, roadside help and an upfront quote.",
    home_body, schema=[faq_schema(HOME_FAQ)], active=None), priority="1.0")


# ---------- Mississauga page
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
     "In Ontario you can choose to pay for a tow by credit card, debit card, contactless phone payment or cash. Tell dispatch which you prefer when you call. You see an itemized invoice before you pay and get a receipt after. See <a href=\"/pricing.html#call-to-receipt\">what happens from call to receipt</a>."),
]
hoods = "".join(f"<li>{h}</li>" for h in MISSISSAUGA_HOODS)
roads = "".join(f"<li>{r}</li>" for r in MISSISSAUGA_ROADS)
trail = [("Home", "/"), ("Towing Mississauga", "/towing-mississauga.html")]
miss_body = page_hero(
    trail, "24/7 Mississauga Towing and Roadside Assistance",
    f"Need a tow truck in Mississauga? Call or text {NAME} with your location and tell us what happened. Dispatch is available 24/7, including holidays, to check availability and help you decide whether you need a tow or roadside assistance."
) + f"""
<section class="section">
  <div class="wrap split">
    <div class="prose">
      {at_a_glance(CITY, "Streets, driveways, plazas and parking garages, including City Centre and Square One, Port Credit, Streetsville, Erin Mills, Meadowvale and Malton")}
      <h2>Local towing across Mississauga</h2>
      <p>If your car breaks down near Square One or gets a flat on Mavis Road, call with the nearest intersection or a map pin. We serve authorized locations across {CITY}, from Port Credit to Meadowvale and Malton. For pickups outside the city, see our <a href="/service-areas.html">GTA service areas</a> and call to confirm dispatch availability.</p>

      <h2 id="towing-quote">How much does towing cost in Mississauga?</h2>
      <p>Call or text <strong>{PHONE}</strong> for an upfront quote. Have your pickup location or map pin, the drop-off address and the vehicle make ready. Tell dispatch if the vehicle can roll and steer, and if it’s underground, stuck or damaged. Those details help dispatch confirm access, equipment and the total for the agreed work before you approve the tow.</p>
      <p>Comparing affordable towing in Mississauga? Ask for the total for the same pickup, vehicle and destination. Check what mileage, equipment and any applicable tax are included. If a battery boost, lockout service or spare tire change can solve the problem, ask about roadside help at the pickup.</p>
      {f'<p>For a regulated tow, see our <a href="{towing_rates.PATH}">Ontario maximum-rate disclosure and consent information</a>.</p>' if RATES_RELEASED or RATES_PREVIEW else ""}
      <div class="btn-row">{call_btn(label="Call for a quote")}{text_btn("btn btn-outline", "Text your pickup details")}</div>
      {page_photo("/towing-mississauga.html")}

      <h2>What to send for a Mississauga pickup</h2>
      <p>Start with a map pin and the vehicle’s location within the property. A parking-lot entrance on a different street can matter more than the building’s mailing address.</p>
      <ul>
        <li><strong>City Centre or Square One:</strong> If your car won’t start in a garage, text the entrance street, level, nearest pillar number and lowest posted clearance. Tell us whether the dash lights come on and the car can roll and steer. We’ll check access for a <a href="/services/battery-boost.html">battery boost</a> or <a href="{specialty.GARAGE}">underground garage towing</a> and confirm the quote before dispatch.</li>
        <li><strong>Dixie or Mavis commercial properties:</strong> Share the nearest driveway, unit or gate and any access restrictions. Tell us if the vehicle rolls, steers and can be shifted into neutral.</li>
        <li><strong>Port Credit or Streetsville streets:</strong> Give the nearest cross street and say which side the vehicle is on. If it just won’t start, describe the lights or clicking you hear so dispatch can check whether a <a href="/services/battery-boost.html">battery boost</a> is suitable.</li>
        <li><strong>Erin Mills or Meadowvale:</strong> If a snowbank has trapped the car at a driveway entrance, describe where the wheels are and whether the car is damaged. Ask whether a <a href="{specialty.RECOVERY}">winch-out</a> alone may be enough.</li>
        <li><strong>Malton or Heartland:</strong> For a loading yard or a plaza, share the gate or nearest storefront and the parking row. Tell us if the car sits low or has locked wheels so we can check <a href="{specialty.FLATBED}">flatbed loading space</a>.</li>
        <li><strong>Clarkson or Lorne Park:</strong> For a trip to an <a href="/towing-oakville.html">Oakville repair shop</a>, share the service entrance and confirm where the keys can be left if the shop is closed.</li>
      </ul>

      <h2>Towing services we provide in Mississauga</h2>
      <ul>
        <li><a href="/services/emergency-towing.html">Emergency towing</a> — car breakdowns, no-starts and stalled vehicles</li>
        <li><a href="/services/roadside-assistance.html">Roadside assistance</a> — battery boosts, flat tire changes and lockouts</li>
        <li><a href="/services/accident-recovery.html">Accident recovery</a> — towing after a collision, to a body shop or Collision Reporting Centre</li>
        <li><a href="/services/vehicle-transport.html">Vehicle transport</a> — dealer, auction and private-sale pickups, local and long-distance</li>
        <li><a href="{specialty.FUEL}">Fuel delivery</a> — when you’ve run out of gas and need enough to reach a station</li>
        <li><a href="{specialty.MOTORCYCLE}">Motorcycle towing</a> — bikes that won’t start or can’t be ridden</li>
      </ul>

      <h2>Mississauga neighbourhoods we cover</h2>
      <ul class="chips">{hoods}</ul>

      <h2>Local streets and main roads</h2>
      <p>Examples of local roads we serve, subject to safe access and availability:</p>
      <ul class="chips">{roads}</ul>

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
    </div>
    <aside class="aside-stack">
      <div class="card"><h3>Need a tow in Mississauga?</h3><p class="muted">Call or text to confirm availability.</p>
        <div class="btn-row">{call_btn("btn btn-call")}{text_btn("btn btn-outline", "Text us")}</div></div>
      <div class="card"><h3>Also serving</h3>{area_chips()}</div>
    </aside>
  </div>
</section>
{reviews_section()}
<section class="section">
  <div class="wrap">
    <div class="section-head"><h2>Mississauga service area</h2><p class="muted">We're a mobile, service-area business — we come to you within authorized areas in {CITY}.</p></div>
    <iframe class="map" title="General map of Mississauga, not a business address" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
      src="https://maps.google.com/maps?q=Mississauga%2C%20ON%2C%20Canada&amp;z=11&amp;output=embed"></iframe>
  </div>
</section>
{cta_band(f"Broken down in {CITY}?", "Call with your location to confirm availability and request a quote.")}
"""
add("/towing-mississauga.html", "towing-mississauga.html", layout(
    "/towing-mississauga.html", f"24/7 Towing in Mississauga | {NAME}",
    f"Car broken down in Mississauga? Call or text {PHONE} for an upfront quote and to check 24/7 tow truck, battery boost or lockout availability.",
    miss_body, schema=[breadcrumb_schema(trail), faq_schema(MISS_FAQ)], active="/towing-mississauga.html"), priority="0.9")


# ---------- Service pages
SERVICE_PAGES = {
    "emergency-towing": {
        "title": f"24/7 Emergency Towing Mississauga | {NAME}",
        "desc": f"Need emergency towing in Mississauga or the GTA? Call or text {PHONE} for 24/7 dispatch, pickup availability and an upfront quote.",
        "h1": "24/7 Emergency Towing in Mississauga",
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
        "title": f"Roadside Assistance Mississauga: Boost & Lockout | {NAME}",
        "desc": f"Roadside assistance in Mississauga and the GTA. Call or text {PHONE} any time to check availability for battery boosts, lockouts or tire changes.",
        "h1": "Roadside Assistance in Mississauga",
        "lead": "Dead battery, flat tire or keys locked in the car? We'll come to you and, in many cases, get you back on the road without a tow.",
        "body": f"""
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
        "title": f"Accident Towing & Recovery Mississauga | {NAME}",
        "desc": f"Accident towing in Mississauga and the GTA. Call or text {PHONE} for 24/7 dispatch to confirm recovery availability and a quote.",
        "h1": "Accident Towing &amp; Recovery in Mississauga",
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
        "title": f"Car Transport & Long-Distance Towing | {NAME}",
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

def add_service(path, name, bullets, sp, *, guide=False):
    label = name if guide else sp["h1"].replace(" in Mississauga", "")
    trail = [("Home", "/"), ("Services", "/services/"), (label, path)]
    svc_schema = {
        "@type": "Service",
        "@id": DOMAIN + path + "#service",
        "name": html.unescape(sp["h1"]),
        "serviceType": name,
        "provider": {"@id": DOMAIN + "/#business"},
        "areaServed": [{"@type": "City", "name": f"{a}, {S['region']}"} for a in AREAS],
        "url": DOMAIN + path,
        "description": sp["desc"],
    }
    related = service_cards(exclude=path.rsplit("/", 1)[-1].removesuffix(".html"))
    quote = ""
    if guide:
        quote_link = ' <a href="/pricing.html">See how quotes work</a>.' if CATALOGUE_RELEASE else ""
        quote = f'<p>Call or text dispatch 24/7 for authorized pickups in Mississauga and the GTA. We confirm availability and the total for the agreed work before dispatch.{quote_link}</p>'
    body = page_hero(trail, sp["h1"], sp["lead"]) + f"""
<section class="section">
  <div class="wrap split">
    <div class="prose">
      {sp["body"]}{quote}{page_photo(path)}
      <h2>Frequently asked questions</h2>
      {faq_block(sp["faq"])}
    </div>
    <aside class="aside-stack">
      <div class="card"><h3>{name}</h3><ul class="checks">{"".join(f"<li>{icon('check')}<span>{b}</span></li>" for b in bullets)}</ul>
        <div class="btn-row">{call_btn("btn btn-call")}{text_btn("btn btn-outline", "Text us")}</div></div>
      <div class="card"><h3>Serving</h3><p class="muted">Based in <a href="/towing-mississauga.html">{CITY}</a>, also covering:</p>{area_chips()}</div>
    </aside>
  </div>
</section>
<section class="section soft">
  <div class="wrap">
    <div class="section-head"><h2>Other services</h2></div>
    {related}
  </div>
</section>
{cta_band()}
"""
    title = f'{sp["title"]} | {NAME}' if guide else sp["title"]
    add(path, path.lstrip("/"), layout(
        path, title, sp["desc"], body,
        schema=[svc_schema, breadcrumb_schema(trail), faq_schema(sp["faq"])], active="/services/"), priority="0.8")


for s in SERVICES:
    add_service(f"/services/{s['slug']}.html", s["name"], s["bullets"], SERVICE_PAGES[s["slug"]])
for path, guide in specialty.GUIDES.items():
    add_service(path, guide["name"], guide["bullets"], guide, guide=True)

# ---------- Services index
trail = [("Home", "/"), ("Services", "/services/")]
svc_index = page_hero(trail, "Towing &amp; Roadside Services in Mississauga",
                      "Call or text dispatch any time to confirm what towing or roadside help is available for your pickup.") + f"""
<section class="section">
  <div class="wrap"><div class="section-head"><h2>Choose a service</h2></div>{service_cards()}</div>
</section>
{specialty.cards()}
{reviews_section()}
{cta_band()}
"""
add("/services/", "services/index.html", layout(
    "/services/", f"Towing Services Mississauga | {NAME}",
    f"Towing, roadside assistance and vehicle transport in Mississauga and authorized GTA locations. Call or text {PHONE} for 24/7 dispatch.",
    svc_index, schema=[breadcrumb_schema(trail)], active="/services/"), priority="0.8")


for city, (place_type, description, lead, sections) in GTA_CITY_PAGES.items():
    path = city_page_path(city)
    title = f"{city} Towing & Roadside Assistance"
    trail = [("Home", "/"), ("Service Areas", "/service-areas.html"), (city, path)]
    dispatch_guidance = "".join(f"<h2>{e(heading)}</h2><p>{e(copy)}</p>" for heading, copy in sections)
    body = page_hero(trail, f"Towing and Roadside Assistance in {city}", lead) + f"""
<section class="section">
  <div class="wrap narrow prose">
    {at_a_glance(city, CITY_COVERS[city])}
    {dispatch_guidance}{CITY_PICKUPS[city]}
    {city_photo(city)}
    <h2>Choose the help you need</h2>
    <p>For a breakdown or a vehicle that needs to move, ask about <a href="/services/emergency-towing.html">emergency towing</a> or <a href="/services/vehicle-transport.html">scheduled vehicle transport</a>. If the problem may be resolved where you’re parked, see <a href="/services/roadside-assistance.html">roadside assistance</a> for <a href="/services/battery-boost.html">battery boosts</a>, <a href="/services/car-lockout.html">car lockout help</a> and <a href="/services/flat-tire-change.html">spare tire installation</a>.</p>
    <h2>Get a complete quote for your pickup</h2>
    <p>Send your pickup and destination, vehicle condition and any access restrictions. Dispatch confirms the equipment, availability and what the quote covers. {('<a href="/pricing.html">See what affects your towing or roadside quote</a>.' if CATALOGUE_RELEASE else 'Ask dispatch what affects the total.')}</p>
    <h2>{city} towing questions</h2>
    {faq_block(CITY_FAQ[city])}
  </div>
</section>
{cta_band(sub="Call or text with your pickup details to check availability and get an upfront quote.")}
"""
    service = {
        "@type": "Service",
        "@id": DOMAIN + path + "#service",
        "name": title,
        "serviceType": "Towing and roadside assistance",
        "provider": {"@id": DOMAIN + "/#business"},
        "areaServed": {"@type": place_type, "name": f"{city}, ON"},
    }
    PAGE_UPDATED[path] = "2026-12-14"
    add(path, path.lstrip("/"), layout(
        path, f"{title} | {NAME}", description, body,
        schema=[breadcrumb_schema(trail), service, faq_schema(CITY_FAQ[city])], active="/service-areas.html",
    ))


# ---------- Service areas
trail = [("Home", "/"), ("Service Areas", "/service-areas.html")]
blocks = f"""<article class="card" id="{CITY.lower()}"><span class="kicker">Home base</span><h3>{CITY}</h3>
<p class="muted">Local streets and accessible properties from Port Credit to Malton, subject to availability.</p>
<a class="more" href="/towing-mississauga.html">Towing in {CITY} {icon('arrow')}</a></article>"""
for a in OTHER_AREAS:
    href, label = (city_page_path(a), f"Towing in {a}") if a in GTA_CITY_PAGES else (TEL, f"Call {PHONE}")
    help_link = ""
    if a in AREA_HELP:
        target, link_text = AREA_HELP[a]
        help_link = f' <a href="{target}">{e(link_text)}</a>'
    blocks += f"""<article class="card" id="{area_slug(a)}"><h3>Towing in {e(a)}</h3><p class="muted">{AREA_BLURBS.get(a, f"Towing, roadside assistance and vehicle transport in {e(a)}.")}{help_link}</p>
<a class="more" href="{href}">{e(label)} {icon('arrow')}</a></article>"""
PAGE_UPDATED.update(dict.fromkeys((
    "/", "/service-areas.html", "/towing-mississauga.html", "/services/",
    "/services/emergency-towing.html", *specialty.GUIDES,
    "/services/roadside-assistance.html", "/services/vehicle-transport.html",
), "2026-12-14"))
# These pages keep their own quote links after removal of the price cards.
PAGE_UPDATED.update(dict.fromkeys((
    *(city_page_path(city) for city in GTA_CITY_PAGES), specialty.FLATBED, specialty.GARAGE,
), "2026-12-17"))
areas_body = page_hero(trail, "Service Areas",
                       f"Call or text dispatch 24/7 for towing and roadside assistance in {CITY} and the GTA. Share the exact pickup so we can check access, equipment and availability.") + f"""
<section class="section">
  <div class="wrap"><div class="section-head"><h2>Cities we serve</h2></div><div class="grid grid-3">{blocks}</div>
  <p class="muted" style="margin-top:2rem">Not sure if we cover your location? Call or text <a href="{TEL}">{PHONE}</a> — if we can get to you, we will.</p></div>
</section>
{cta_band()}
"""
add("/service-areas.html", "service-areas.html", layout(
    "/service-areas.html", f"Towing Service Areas in Mississauga & the GTA | {NAME}",
    f"Explore {NAME}'s Mississauga and GTA service areas. Call or text {PHONE} 24/7 to confirm pickup coverage and equipment availability.",
    areas_body, schema=[breadcrumb_schema(trail)], active="/service-areas.html"), priority="0.7")


# ---------- Reviews
trail = [("Home", "/"), ("Reviews", "/reviews.html")]
all_reviews = review_cards(all_layout=True)
if all_reviews:
    rev_inner = all_reviews + google_buttons()
else:
    rev_inner = f"""<div class="review-cta card"><p class="g-badge" style="justify-content:center">{GOOGLE_G}Reviews on Google</p>{RATING_LINE}
<p class="muted">Our customer reviews live on our Google Business Profile.</p>{google_buttons()}</div>"""
reviews_body = page_hero(trail, "Customer Reviews",
                         f"Real reviews from drivers we've helped in {CITY} and nearby, from our Google Business Profile.", buttons=False) + f"""
<section class="section">
  <div class="wrap">{rev_inner}
  <div class="callout" style="max-width:720px;margin:2.5rem auto 0"><p><strong>Did we help you?</strong> A short Google review takes a minute and helps other drivers find a tow company they can trust. Thank you!</p></div></div>
</section>
{cta_band()}
"""
add("/reviews.html", "reviews.html", layout(
    "/reviews.html", f"Reviews | {NAME} — Mississauga Towing",
    f"Read Google reviews from customers of {NAME}, a 24/7 towing and roadside assistance company in Mississauga, ON.",
    reviews_body, schema=[breadcrumb_schema(trail)], active="/reviews.html"), priority="0.6")


# ---------- About
trail = [("Home", "/"), ("About", "/about.html")]
since = f" since {S['founded_year']}" if S.get("founded_year") else ""
licensed = "<li>Licensed and insured for towing in Ontario</li>" if S.get("licensed_insured") else ""
about_body = page_hero(trail, f"About {NAME}",
                       f"A local {CITY} towing and roadside assistance company{since}, built on answering the phone and treating every car like our own.", buttons=False) + f"""
<section class="section">
  <div class="wrap split">
    <div class="prose">
      <h2>Who we are</h2>
      <p>{NAME} is a towing and roadside assistance company based in {CITY}, Ontario. We help drivers who are stuck — broken down on a local street, locked out at the mall, dealing with a dead battery on a cold morning, or shaken up after a collision — and we move vehicles for people and businesses across the GTA.</p>
      <p>We keep it simple: answer the phone 24/7, give a clear price before we dispatch, provide an arrival estimate, and handle every vehicle carefully.</p>
      <h2>What to tell us when you call</h2>
      <p>Share your pickup location and nearest intersection, your vehicle's make and model, and whether it can roll or steer. For a tow, tell us where you want the vehicle taken. These details help us determine what equipment the job needs and discuss pricing before dispatch.</p>
      <p>For a breakdown or collision, tell us whether the vehicle is in a live lane, a parking garage or another place with limited access. If there is an immediate danger or anyone is injured, call 911 first.</p>
      <h2>What we stand for</h2>
      <ul>
        <li><strong>Honest pricing.</strong> You get the price before we send a truck — no surprises on the invoice.</li>
        <li><strong>Respect for your choice.</strong> Your vehicle goes where you want it to go.</li>
        <li><strong>Safety.</strong> For you on the roadside, and for your vehicle on our truck.</li>
        <li><strong>Local service.</strong> We live and work in {CITY} and the surrounding communities.</li>
        {licensed}
      </ul>
      <h2>What we do</h2>
      <ul>{"".join(f'<li><a href="/services/{s["slug"]}.html">{s["name"]}</a></li>' for s in SERVICES)}</ul>
    </div>
    <aside class="aside-stack">
      <div class="card"><h3>Contact</h3>{contact_list()}</div>
      <a href="https://www.rankedtransportation.com/towing/mississauga-on" target="_blank" rel="noopener sponsored nofollow" referrerpolicy="no-referrer">
        <img src="https://www.rankedtransportation.com/brands/transportation/badges/listed-dark.svg" alt="Listed on Ranked Transportation" width="240" height="80" loading="lazy" referrerpolicy="no-referrer">
      </a>
    </aside>
  </div>
</section>
{gallery_section()}
{reviews_section()}
{cta_band()}
"""
add("/about.html", "about.html", layout(
    "/about.html", f"About {NAME} | Local Mississauga Towing Company",
    f"{NAME} is a local 24/7 towing and roadside assistance company in Mississauga, ON. Honest pricing, careful handling, always open.",
    about_body, schema=[breadcrumb_schema(trail)], active="/about.html"), priority="0.6")


# ---------- Contact
trail = [("Home", "/"), ("Contact", "/contact.html")]
contact_body = page_hero(trail, "Contact ABR PRO Towing - Roadside Assistance",
                         f"Need a tow right now? Call — we answer 24/7. For quotes and planned transports, use the form.") + f"""
<section class="section">
  <div class="wrap split">
    <div>
      <h2>Get in touch</h2>
      {contact_list()}
      <h3 style="margin-top:2rem">Service areas</h3>
      {area_chips()}
    </div>
    {tow_form("Request a tow or a quote")}
  </div>
</section>
<section class="section soft">
  <div class="wrap">
    <div class="section-head"><h2>Where we work</h2><p class="muted">We're a mobile service — we come to you within authorized areas in {CITY} and nearby cities.</p></div>
    <iframe class="map" title="Map of Mississauga, Ontario service area" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
      src="https://maps.google.com/maps?q=Mississauga%2C%20ON%2C%20Canada&amp;z=11&amp;output=embed"></iframe>
  </div>
</section>
"""
add("/contact.html", "contact.html", layout(
    "/contact.html", f"Contact Us | 24/7 Tow Truck Mississauga | {PHONE}",
    f"Call or text {PHONE} for 24/7 towing in Mississauga, or email {EMAIL}. Request a tow or a vehicle transport quote online.",
    contact_body, schema=[breadcrumb_schema(trail)], active="/contact.html"), priority="0.8")


# ---------- Thank you / privacy / 404
ty_body = f"""
<section class="section"><div class="wrap narrow" style="text-align:center">
  <h1>Thanks — we got your request</h1>
  <p class="lead" style="color:var(--muted);margin-inline:auto">We'll call or text you back shortly. If you're stranded or it's urgent, please call us now.</p>
  <div class="btn-row" style="justify-content:center;margin-top:1.5rem">{call_btn("btn btn-call btn-lg")}<a class="btn btn-outline btn-lg" href="/">Back to home</a></div>
</div></section>"""
add("/thank-you.html", "thank-you.html", layout("/thank-you.html", f"Request received | {NAME}",
    "Thanks for contacting ABR PRO Towing - Roadside Assistance.", ty_body, noindex=True), sitemap=False)

privacy_body = page_hero([("Home", "/"), ("Privacy", "/privacy.html")], "Privacy note", "How we handle the information you send us.", buttons=False) + f"""
<section class="section"><div class="wrap narrow prose">
  <p>When you send our request form, we receive your name, phone number, optional email, locations and the details you type. We use this only to respond to your request, arrange your tow or service, and keep a record of the job.</p>
  <p>Form messages are delivered to our email through the FormSubmit service. We don't sell or share your information for marketing.</p>
  <p>We count call and text button clicks to learn which pages help people contact us. Each count includes the page, button location, date and a random one-use reference to prevent duplicate counting. The click record excludes your phone number, message and pickup address. We clear records older than 120 days when the site next records a click.</p>
  <p>Google Maps and optional Google review requests may transmit data to Google under its privacy policy and terms of service. We do not store Google review content.</p>
  <p>To ask about or delete your information, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <p class="muted">Last updated {fmt_date(TODAY)}.</p>
</div></section>"""
add("/privacy.html", "privacy.html", layout("/privacy.html", f"Privacy | {NAME}",
    f"Privacy note for {NAME}.", privacy_body), priority="0.2")

nf_body = f"""
<section class="section"><div class="wrap narrow" style="text-align:center">
  <p class="kicker">404</p>
  <h1>This page broke down</h1>
  <p class="lead" style="color:var(--muted);margin-inline:auto">The page you're looking for doesn't exist. If you need a tow, we're one tap away.</p>
  <div class="btn-row" style="justify-content:center;margin-top:1.5rem">{call_btn("btn btn-call btn-lg")}<a class="btn btn-outline btn-lg" href="/">Go to home page</a></div>
</div></section>"""
add("/404.html", "404.html", layout("/404.html", f"Page not found | {NAME}",
    "Page not found.", nf_body, noindex=True), sitemap=False)


# ---------- redirect stubs for old template URLs
def redirect_stub(target):
    return f"""<!doctype html>
<html lang="en-CA"><head><meta charset="utf-8"><title>Moved — {e(NAME)}</title>
<link rel="canonical" href="{DOMAIN}{target}"><meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={target}"><script>location.replace("{target}")</script></head>
<body><p>This page has moved: <a href="{target}">{DOMAIN}{target}</a></p></body></html>
"""


REDIRECTS = {"service.html": "/services/", "booking.html": "/contact.html", "team.html": "/about.html", "testimonial.html": "/reviews.html"}


# ------------------------------------------------------------------ write
# Centralized GTA copy updates shared by all generated pages.
GTA_COPY = dict([
  [
    "Need a tow on a local street or in a parking lot near Square One? ABR PRO Towing - Roadside Assistance sends a tow truck to you — day or night. One call gets you a clear price and an honest arrival time.",
    "Looking for a tow truck near you in Mississauga or across the Greater Toronto Area (GTA)? ABR PRO Towing - Roadside Assistance provides 24/7 emergency towing and roadside assistance in authorized locations. Call or text for an upfront quote and an estimated arrival time."
  ],
  [
    "We're based in Mississauga, so we know the roads — Hurontario, Dundas, Eglinton and the busy plazas and condo garages around City Centre. Call to confirm access and availability.",
    "We help drivers in Mississauga and across the GTA, from local streets and residential areas to accessible commercial properties and parking lots. Call to confirm access and availability."
  ],
  [
    "24/7 towing &amp; roadside assistance in Mississauga, ON. Emergency towing, battery boosts, lockouts, flat tires, accident recovery &amp; vehicle transport. Call (647) 892-5167.",
    "24/7 towing and roadside assistance in Mississauga and across the GTA. Emergency tow trucks, battery boosts, lockouts and upfront quotes. Call (647) 892-5167."
  ],
  [
    "24/7 towing & roadside assistance in Mississauga, ON. Emergency towing, battery boosts, lockouts, flat tires, accident recovery & vehicle transport. Call (647) 892-5167.",
    "24/7 towing and roadside assistance in Mississauga and across the GTA. Emergency tow trucks, battery boosts, lockouts and upfront quotes. Call (647) 892-5167."
  ],
  [
    "ABR PRO Towing - Roadside Assistance provides 24/7 towing and roadside assistance in Mississauga, Brampton, Oakville, Etobicoke, Milton, Toronto.",
    "ABR PRO Towing - Roadside Assistance provides 24/7 towing and roadside assistance in Mississauga and across the GTA, including Brampton, Oakville, Etobicoke, Milton and Toronto."
  ],
  [
    "We travel into Toronto for tows to and from Mississauga, dealer transfers and planned vehicle transport.",
    "We serve authorized locations in Toronto for local towing, roadside help and planned vehicle transport, subject to availability."
  ],
  [
    "24/7 towing and roadside assistance based in Mississauga, Ontario, serving surrounding GTA communities.",
    "24/7 towing and roadside assistance serving Mississauga and across the Greater Toronto Area (GTA), Ontario."
  ],
  [
    "ABR PRO Towing - Roadside Assistance is a 24/7 towing and roadside assistance company based in Mississauga, Ontario, Canada.",
    "ABR PRO Towing - Roadside Assistance is a 24/7 towing and roadside assistance company serving Mississauga and across the Greater Toronto Area (GTA), Ontario, Canada."
  ],
  [
    "Based in Mississauga, we tow and help drivers across Peel, Halton and the west GTA — 24/7.",
    "We provide towing and roadside assistance across the Greater Toronto Area (GTA), including Mississauga, Peel, Halton, Toronto, York and Durham. Call with your location to confirm dispatch availability in authorized areas."
  ],
  [
    "ABR PRO Towing - Roadside Assistance is a towing and roadside assistance company based in Mississauga, Ontario.",
    "ABR PRO Towing - Roadside Assistance provides towing and roadside assistance in Mississauga and across the Greater Toronto Area (GTA), Ontario."
  ],
  [
    "Mississauga and nearby communities including Brampton, Oakville, Etobicoke and more.",
    "Mississauga and the GTA, including Brampton, Oakville, Etobicoke and beyond, subject to availability."
  ],
  [
    "Based in <a href=\"/towing-mississauga.html\">Mississauga</a>, also covering:",
    "Serving <a href=\"/towing-mississauga.html\">Mississauga</a> and across the GTA, including:"
  ],
  [
    "Service area: Mississauga, Brampton, Oakville, Etobicoke, Milton, Toronto.",
    "Service coverage: Mississauga and the GTA, including Brampton, Oakville, Etobicoke, Milton, Toronto, with York and Durham availability confirmed by phone. For affordable towing or a tow truck near you, call for a full upfront quote."
  ],
  [
    "\"areaServed\": [\n    {\n     \"@type\": \"City\",\n     \"name\": \"Mississauga, ON\"",
    "\"areaServed\": [\n    {\n     \"@type\": \"Place\",\n     \"name\": \"Greater Toronto Area, Ontario, Canada\"\n    },\n    {\n     \"@type\": \"City\",\n     \"name\": \"Mississauga, ON\""
  ],
  [
    "Roadside Assistance Mississauga: Boost &amp; Lockout | ABR PRO Towing - Roadside Assistance",
    "Roadside Assistance Mississauga &amp; GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "Roadside Assistance Mississauga: Boost & Lockout | ABR PRO Towing - Roadside Assistance",
    "Roadside Assistance Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "Real reviews from drivers we've helped in Mississauga and nearby,",
    "Read reviews from drivers in Mississauga and across the GTA,"
  ],
  [
    "We live and work in Mississauga and the surrounding communities.",
    "We serve drivers in Mississauga and across the GTA, subject to location and dispatch availability."
  ],
  [
    "Service Areas: Mississauga, Brampton, Oakville | ABR PRO Towing - Roadside Assistance",
    "Towing Service Areas: Mississauga & Greater Toronto Area | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "24/7 towing and roadside assistance company in Mississauga, ON.",
    "24/7 towing and roadside assistance company serving Mississauga and the GTA, Ontario."
  ],
  [
    "<strong>Based in</strong>Mississauga, ON — mobile service area",
    "<strong>Service coverage</strong>Mississauga &amp; GTA — mobile service area"
  ],
  [
    "24/7 Towing &amp; Roadside Assistance in <em>Mississauga</em>",
    "24/7 Towing &amp; Roadside Assistance in <em>Mississauga &amp; the GTA</em>"
  ],
  [
    "24/7 towing and roadside assistance in Mississauga, Ontario:",
    "24/7 towing and roadside assistance in Mississauga and across the Greater Toronto Area (GTA), Ontario:"
  ],
  [
    "Accident Towing &amp; Recovery Mississauga | ABR PRO Towing - Roadside Assistance",
    "Accident Towing Mississauga &amp; GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "A local Mississauga towing and roadside assistance company,",
    "A towing and roadside assistance company serving Mississauga and the GTA,"
  ],
  [
    "24/7 Towing Mississauga | ABR PRO Towing - Roadside Assistance | (647) 892-5167",
    "24/7 Towing Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "Car Transport &amp; Long-Distance Towing | ABR PRO Towing - Roadside Assistance",
    "GTA Car Transport &amp; Long-Distance Towing | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "within authorized areas in Mississauga and nearby cities.",
    "within authorized areas in Mississauga and across the GTA."
  ],
  [
    "Contact Us | 24/7 Tow Truck Mississauga | (647) 892-5167",
    "Contact | 24/7 Tow Truck Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "Accident Towing & Recovery Mississauga | ABR PRO Towing - Roadside Assistance",
    "Accident Towing Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "About ABR PRO Towing - Roadside Assistance | Local Mississauga Towing Company",
    "About ABR PRO Towing - Roadside Assistance | Mississauga & GTA Towing"
  ],
  [
    "Car Transport & Long-Distance Towing | ABR PRO Towing - Roadside Assistance",
    "GTA Car Transport & Long-Distance Towing | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "24/7 Emergency Towing Mississauga | ABR PRO Towing - Roadside Assistance",
    "24/7 Emergency Towing Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "How fast can a tow truck get to me in Mississauga?",
    "How can I get a tow truck near me in Mississauga or the GTA?"
  ],
  [
    "Open 24/7 across Mississauga and nearby cities.",
    "Open 24/7 in Mississauga and across the GTA."
  ],
  [
    "Emergency tow truck in Mississauga, open 24/7.",
    "Emergency tow truck in Mississauga and across the GTA, open 24/7."
  ],
  [
    "Accident Towing &amp; Recovery in Mississauga",
    "Accident Towing &amp; Recovery in Mississauga and the GTA"
  ],
  [
    "Towing &amp; Roadside Services in Mississauga",
    "Towing &amp; Roadside Services in Mississauga and the GTA"
  ],
  [
    "Reviews | ABR PRO Towing - Roadside Assistance — Mississauga Towing",
    "Reviews | ABR PRO Towing - Roadside Assistance — Mississauga & GTA"
  ],
  [
    "Towing Services Mississauga | ABR PRO Towing - Roadside Assistance",
    "Towing Services Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
  ],
  [
    "Need a tow right now? Call — we answer 24/7.",
    "Need a tow in Mississauga or the GTA? Call — we answer 24/7."
  ],
  [
    "Accident Towing & Recovery in Mississauga",
    "Accident Towing & Recovery in Mississauga and the GTA"
  ],
  [
    "Towing & Roadside Services in Mississauga",
    "Towing & Roadside Services in Mississauga and the GTA"
  ],
  [
    "24/7 roadside assistance in Mississauga:",
    "24/7 roadside assistance in Mississauga and the GTA:"
  ],
  [
    "for 24/7 towing in Mississauga, or email",
    "for 24/7 towing in Mississauga and the GTA, or email"
  ],
  [
    "Local Mississauga towing company</li>",
    "Serving Mississauga and the GTA</li>"
  ],
  [
    "Accident towing in Mississauga, 24/7.",
    "Accident towing in Mississauga and the GTA, 24/7."
  ],
  [
    "in Mississauga and nearby. Open 24/7.",
    "in Mississauga and across the GTA. Open 24/7."
  ],
  [
    "<span class=\"kicker\">Home base</span>",
    "<span class=\"kicker\">Mississauga &amp; GTA</span>"
  ],
  [
    "24/7 Emergency Towing in Mississauga",
    "24/7 Emergency Towing in Mississauga and the GTA"
  ],
  [
    "Not sure if we cover your location?",
    "For York Region, Durham Region and other GTA communities, call to confirm availability for your specific pickup location. Not sure if we cover your location?"
  ],
  [
    "Roadside Assistance in Mississauga",
    "Roadside Assistance in Mississauga and the GTA"
  ],
  [
    "Read what Mississauga drivers say",
    "Read what Mississauga and GTA drivers say"
  ],
  [
    "Why Mississauga drivers call us",
    "Why Mississauga and GTA drivers call us"
  ],
  [
    "</span> in Mississauga</span>",
    "</span> in Mississauga &amp; GTA</span>"
  ],
  [
    "What Mississauga drivers say",
    "What Mississauga and GTA drivers say"
  ],
  [
    "<h1>Service Areas</h1>",
    "<h1>Service Areas: Mississauga &amp; Greater Toronto Area</h1>"
  ],
  [
    "And nearby cities:",
    "Selected GTA communities:"
  ]
])
GTA_COPY_PATTERN = re.compile("|".join(re.escape(key) for key in GTA_COPY))

def write(rel, content):
    if rel.endswith(".html") or rel == "llms.txt":
        content = GTA_COPY_PATTERN.sub(lambda match: GTA_COPY[match.group(0)], content)
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)


if RATES_RELEASED or RATES_PREVIEW:
    rates_path = towing_rates.PATH
    rates_body = towing_rates.content(
        RATES_CONFIG, RATE_GROUPS, call_btn(label="Call for an upfront quote"),
        text_btn(label="Text pickup details"), preview=RATES_PREVIEW and not RATES_RELEASED,
    )
    add(rates_path, rates_path.lstrip("/"), layout(
        rates_path, towing_rates.TITLE, towing_rates.DESCRIPTION, rates_body, noindex=not RATES_RELEASED,
    ), sitemap=RATES_RELEASED)
else:
    Path(ROOT, towing_rates.PATH.lstrip("/")).unlink(missing_ok=True)

pricing_path = commercial_offers.PATH
if CATALOGUE_RELEASE or COMMERCIAL_OFFERS:
    if not RATES_RELEASED:
        raise ValueError("Commercial pricing requires the published Ontario rates disclosure")
    offer_release = json.loads(Path(ROOT, commercial_offers.CONFIG).read_text(encoding="utf-8"))["release_on"] if COMMERCIAL_OFFERS else None
    placement_release = max(d for d in (CATALOGUE_RELEASE, offer_release) if d)
    # Changing catalogue links alone does not update offer blocks on other pages.
    PAGE_UPDATED[pricing_path] = max("2026-12-14", placement_release)
    pricing_body = commercial_offers.content(
        COMMERCIAL_OFFERS, call_btn(label="Call for an upfront quote"),
        text_btn(label="Text pickup details"), towing_rates.PATH,
    )
    add(pricing_path, pricing_path.lstrip("/"), layout(
        pricing_path, commercial_offers.TITLE, commercial_offers.DESCRIPTION, pricing_body,
        schema=[commercial_offers.catalogue_schema(DOMAIN, COMMERCIAL_OFFERS)],
    ))
else:
    Path(ROOT, pricing_path.lstrip("/")).unlink(missing_ok=True)

for path, filename, out, _, _ in PAGES:
    write(filename, out)
for f, t in REDIRECTS.items():
    write(f, redirect_stub(t))

# Release of 2026-12-22: titles, review line, payment steps, quote factors and winter advice.
PAGE_UPDATED.update(dict.fromkeys((
    "/", "/reviews.html", "/towing-mississauga.html", "/pricing.html", specialty.RECOVERY,
), "2026-12-22"))
# Release of 2026-12-23: fuel delivery and motorcycle pages, links to them, and cost questions.
PAGE_UPDATED.update(dict.fromkeys((
    specialty.FUEL, specialty.MOTORCYCLE, "/", "/services/", "/towing-mississauga.html", "/pricing.html",
    "/services/roadside-assistance.html", "/services/vehicle-transport.html",
    "/services/emergency-towing.html", "/reviews.html",
), "2026-12-23"))
# Job photos: set this to the day they go live.
if S.get("gallery"):
    PAGE_UPDATED.update(dict.fromkeys(["/", "/about.html", *(p for i in S["gallery"] for p in i.get("pages", []))], "2026-12-23"))
# City answers: set this to the day they go live.
PAGE_UPDATED.update(dict.fromkeys(
    (*(city_page_path(city) for city in GTA_CITY_PAGES), "/towing-mississauga.html", "/services/accident-recovery.html",
     "/service-areas.html", "/services/battery-boost.html"),
    "2026-12-23"))
urls = "".join(
    f"  <url><loc>{DOMAIN}{path}</loc><lastmod>{PAGE_UPDATED.get(path, S.get('reviews_updated', TODAY) if 'live-reviews' in out else TODAY)}</lastmod></url>\n"
    for path, _, out, inc, prio in PAGES if inc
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

svc_lines = "\n".join(f"- [{s['name']}]({DOMAIN}/services/{s['slug']}.html): {html.unescape(s['short'])}" for s in SERVICES)
svc_lines += "".join(f"\n- [{g['name']}]({DOMAIN}{path}): {g['short']}" for path, g in specialty.GUIDES.items())
city_lines = "\n".join(f"- [Towing in {city}]({DOMAIN}{city_page_path(city)})" for city in GTA_CITY_PAGES)
write("llms.txt", f"""# {NAME}

> {NAME} provides towing and roadside assistance in {CITY} and authorized locations across the Greater Toronto Area (GTA), Ontario, Canada. Call or text dispatch at {PHONE} 24/7, including holidays. Email: {EMAIL}. Service and equipment availability depend on pickup and vehicle. Restricted towing zones are excluded.

## Services
{svc_lines}

## Key pages
- [Towing in Mississauga]({DOMAIN}/towing-mississauga.html): neighbourhoods, local roads, FAQs
{city_lines}
- [Service areas]({DOMAIN}/service-areas.html)
- [Reviews]({DOMAIN}/reviews.html)
- [About]({DOMAIN}/about.html)
- [Contact]({DOMAIN}/contact.html)
""")

from local_seo import apply as apply_local_seo
apply_local_seo()
if CATALOGUE_RELEASE or COMMERCIAL_OFFERS:
    commercial_offers.apply(
        Path(ROOT), COMMERCIAL_OFFERS, call_btn(label="Call for a quote"),
        text_btn(cls="btn btn-outline", label="Text pickup details"), placement_release,
        {city: city_page_path(city) for city in (CITY, *GTA_CITY_PAGES)},
    )

print(f"Built {len(PAGES)} core pages + 3 roadside pages + {len(REDIRECTS)} redirects, sitemap.xml, robots.txt, llms.txt")
