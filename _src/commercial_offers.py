"""Render approved commercial offers independently of the Ontario rate schedule."""

from datetime import date
from html import escape
import json
import re


CONFIG = "_src/commercial_offers.json"
PATH = "/pricing.html"
TITLE = "Towing & Roadside Assistance Pricing | Mississauga & GTA | ABR Pro Towing"
DESCRIPTION = "See fixed prices for eligible weekday roadside assistance in Mississauga. Call or text 24/7 for a quote in Mississauga and authorized GTA locations."
HEADING = "Affordable Towing & Roadside Assistance Pricing — Mississauga & GTA"
STYLESHEET = "css/roadside-pricing.css"
STYLE = f'<link rel="stylesheet" href="/{STYLESHEET}">\n'
SERVICES = {
    "battery-boost": ("Battery boost", "/services/battery-boost.html"),
    "car-lockout": ("Car lockout", "/services/car-lockout.html"),
    "spare-tire": ("Spare tire installation", "/services/flat-tire-change.html"),
}
OFFER_SCOPE = (
    '<aside class="commercial-scope" aria-label="Fixed-price eligibility">'
    '<p><strong>Fixed-price offers are for Mississauga pickups only.</strong> '
    'Monday–Friday, 9 a.m.–4 p.m. Eastern, excluding Ontario public holidays. '
    'The pickup must be safe and within 5 road kilometres of an available ABR unit.</p>'
    '<p><strong>Dispatch is available 24/7.</strong> '
    'Request an upfront quote outside offer hours, outside these pickup conditions '
    'or elsewhere in our authorized GTA service area.</p></aside>'
)
TAX_TREATMENTS = {"hst-extra", "hst-included", "no-hst"}


def iso_date(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Expected a YYYY-MM-DD date for commercial publication")
    return value


def load(root, preview):
    data = json.loads((root / CONFIG).read_text(encoding="utf-8"))
    if preview or data.get("publication_enabled") is not True:
        return {}
    release = iso_date(data["release_on"])
    tax = data.get("tax")
    if not isinstance(tax, dict) or tax.get("treatment") not in TAX_TREATMENTS:
        raise ValueError("Commercial publication requires owner-confirmed tax treatment")
    if iso_date(tax.get("owner_confirmed_on")) > release:
        raise ValueError("Tax confirmation must be dated on or before commercial release")
    if not data["offers"]:
        raise ValueError("Commercial publication requires at least one approved offer")
    offers = {}
    for offer in data["offers"]:
        key = offer["service"]
        amount = offer["price_cents"]
        if key not in SERVICES or key in offers or type(amount) is not int or amount <= 0:
            raise ValueError("Invalid or duplicate approved offer")
        for name in ("inclusions", "eligibility"):
            if not isinstance(offer[name], str) or not offer[name].strip():
                raise ValueError(f"Approved offer requires {name}")
        offers[key] = {**offer, "tax_treatment": tax["treatment"]}
    return offers


def cad(cents):
    dollars, remainder = divmod(cents, 100)
    return f"${dollars:,}" + (f".{remainder:02d}" if remainder else "")


def card(key, offer):
    name, path = SERVICES[key]
    cents = offer["price_cents"]
    treatment = offer["tax_treatment"]
    tax_label = {
        "hst-extra": f"With 13% Ontario HST: {cad(cents + (cents * 13 + 50) // 100)} CAD.",
        "hst-included": "Price includes Ontario HST.",
        "no-hst": "No HST charged.",
    }[treatment]
    return (
        f'<article class="card commercial-card"><h3><a href="{path}">{escape(name)}</a></h3>'
        f'<p class="commercial-amount"><strong>{cad(cents)}</strong> CAD</p>'
        f'<p class="commercial-tax">{tax_label} No additional dispatch or mileage fee for a qualifying job.</p>'
        f'<p>{escape(offer["inclusions"])}</p>'
        f'<p><strong>Eligibility</strong> {escape(offer["eligibility"])}</p></article>'
    )


def content(offers, call_button, text_button, rates_link):
    cards = "".join(card(key, offers[key]) for key in SERVICES if key in offers)
    quote_options = [(name, path) for key, (name, path) in SERVICES.items() if key not in offers]
    quote_options.extend([
        ("Basic local towing", "/towing-mississauga.html"),
        ("Fuel delivery enquiries", "/services/roadside-assistance.html"),
        ("Emergency towing", "/services/emergency-towing.html"),
        ("Accident recovery", "/services/accident-recovery.html"),
    ])
    quote_links = "".join(f'<li><a href="{path}">{escape(name)}</a></li>' for name, path in quote_options)
    return f"""
<section class="section commercial-hero"><div class="wrap">
  <p class="commercial-kicker">Mississauga and authorized GTA locations</p>
  <h1>{escape(HEADING)}</h1>
  <p>Get an upfront quote for your pickup, vehicle and destination. For listed offers, dispatch checks eligibility and confirms your total before you agree.</p>
  <div class="btn-row">{call_button}{text_button}</div>
</div></section>
<section class="section soft" aria-labelledby="commercial-offers"><div class="wrap">
  <h2 id="commercial-offers">Prices for eligible roadside assistance services</h2>
  {OFFER_SCOPE}
  <div class="commercial-grid">{cards}</div>
</div></section>
<section class="section" aria-labelledby="commercial-quotes"><div class="wrap commercial-details">
  <div>
    <h2 id="commercial-quotes">Services priced by quote</h2>
    <p>Ask for an upfront quote for flatbed, motorcycle and underground towing, winch-out or longer-distance transport. Share any clearance, wheel or access issues up front.</p>
    <ul>{quote_links}</ul>
  </div>
  <div class="commercial-disclosure">
    <h2>Ontario maximum rates</h2>
    <p>Ontario's published maximum rates are regulatory limits. The listed offers and the quote for your job describe what you'd pay.</p>
    <p><a href="{rates_link}">Read our Ontario maximum rates, operator certificate and consent information</a></p>
  </div>
</div></section>
"""


def apply(root, offers, call_button, text_button):
    if not offers:
        return
    placements = {"/": [key for key in SERVICES if key in offers],
                  "/towing-mississauga.html": []}
    for key in offers:
        placements[SERVICES[key][1]] = [key]
    changed = set()
    for path, keys in placements.items():
        target = root / ("index.html" if path == "/" else path.lstrip("/"))
        page = target.read_text(encoding="utf-8")
        anchor = '<section class="section soft" id="reviews">' if path == "/" else "</main>"
        if page.count(anchor) != 1:
            raise ValueError(f"Offer placement is unavailable at {path}")
        title = escape(HEADING) if path == "/" else "Pricing for eligible jobs"
        cards = "".join(card(key, offers[key]) for key in keys)
        grid = f'<div class="commercial-grid">{cards}</div>' if cards else ""
        section = (
            '<section class="section" aria-labelledby="commercial-pricing"><div class="wrap">'
            f'<h2 id="commercial-pricing">{title}</h2>'
            f'{OFFER_SCOPE}'
            f'{grid}<p><a href="{PATH}">View service prices and eligibility</a></p>'
            f'<div class="btn-row">{call_button}{text_button}</div>'
            '</div></section>\n'
        )
        target.write_text(page.replace("</head>", STYLE + "</head>", 1).replace(anchor, section + anchor, 1), encoding="utf-8")
        changed.add(path)
    sitemap = root / "sitemap.xml"
    release = json.loads((root / CONFIG).read_text(encoding="utf-8"))["release_on"]
    xml = sitemap.read_text(encoding="utf-8")
    sitemap.write_text(re.sub(
        r"(<loc>https://abrprotowing\.com(/[^<]*)</loc><lastmod>)([^<]+)",
        lambda match: match[1] + max(match[3], release) if match[2] in changed else match[0],
        xml,
    ), encoding="utf-8")
