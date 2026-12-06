"""Render approved commercial offers independently of the Ontario rate schedule."""

from datetime import date
from html import escape
import json
import re


CONFIG = "_src/commercial_offers.json"
PATH = "/pricing.html"
TITLE = "Towing & Roadside Assistance Pricing | Mississauga & GTA | ABR Pro Towing"
DESCRIPTION = "Compare eligible roadside service offers in Mississauga and the GTA. See what's included and call or text for an upfront towing quote."
HEADING = "Affordable Towing & Roadside Assistance Pricing — Mississauga & GTA"
STYLE = '<link rel="stylesheet" href="/css/commercial-offers.css">\n'
SERVICES = {
    "battery-boost": ("Battery boost", "/services/battery-boost.html"),
    "car-lockout": ("Car lockout", "/services/car-lockout.html"),
    "spare-tire": ("Spare tire installation", "/services/flat-tire-change.html"),
    "basic-tow": ("Basic local towing", "/towing-mississauga.html"),
    "fuel-delivery": ("Fuel delivery", "/services/roadside-assistance.html"),
}


def load(root, preview):
    data = json.loads((root / CONFIG).read_text(encoding="utf-8"))
    if preview or data.get("publication_enabled") is not True:
        return {}
    date.fromisoformat(data["release_on"])
    if not data["offers"]:
        raise ValueError("Commercial publication requires at least one approved offer")
    offers = {}
    for offer in data["offers"]:
        key = offer["service"]
        amount = offer["price_cents"]
        if key not in SERVICES or key in offers or type(amount) is not int or amount <= 0:
            raise ValueError("Invalid or duplicate approved offer")
        for name in ("inclusions", "eligibility", "availability", "charges"):
            if not isinstance(offer[name], str) or not offer[name].strip():
                raise ValueError(f"Approved offer requires {name}")
        offers[key] = offer
    return offers


def card(key, offer):
    name, path = SERVICES[key]
    dollars, cents = divmod(offer["price_cents"], 100)
    amount = f"${dollars:,}" + (f".{cents:02d}" if cents else "")
    suffix = " + actual fuel" if key == "fuel-delivery" else ""
    return (
        f'<article class="card commercial-card"><h3><a href="{path}">{escape(name)}</a></h3>'
        f'<p class="commercial-amount"><strong>{amount}</strong> CAD{suffix}</p>'
        f'<p>{escape(offer["inclusions"])}</p>'
        f'<p><strong>Eligibility</strong> {escape(offer["eligibility"])}</p>'
        f'<p><strong>Availability</strong> {escape(offer["availability"])}</p>'
        f'<p><strong>Tax and charges</strong> {escape(offer["charges"])}</p></article>'
    )


def content(offers, call_button, text_button, rates_link):
    cards = "".join(card(key, offers[key]) for key in SERVICES if key in offers)
    quote_options = [(name, path) for key, (name, path) in SERVICES.items() if key not in offers]
    quote_options.extend([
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
  <h2 id="commercial-offers">Prices for eligible roadside and towing jobs</h2>
  <p>Dispatch answers 24/7. Offer hours and conditions are shown on each card.</p>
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
    placements = {"/": [key for key in SERVICES if key in offers and key != "fuel-delivery"][:3],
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
            '<p>Dispatch answers 24/7. Call or text with your pickup so we can check offer eligibility and confirm your total before work starts.</p>'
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
