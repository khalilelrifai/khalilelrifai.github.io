"""Render approved commercial offers independently of the Ontario rate schedule."""

from datetime import date
from html import escape
import json
import re


CONFIG = "_src/commercial_offers.json"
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
    if preview or not data["offers"]:
        return {}
    date.fromisoformat(data["release_on"])
    offers = {}
    for offer in data["offers"]:
        key = offer["service"]
        amount = offer["price_cents"]
        if key not in SERVICES or key in offers or type(amount) is not int or amount <= 0:
            raise ValueError("Invalid or duplicate approved offer")
        for name in ("inclusions", "availability", "charges"):
            if not isinstance(offer[name], str) or not offer[name].strip():
                raise ValueError(f"Approved offer requires {name}")
        offers[key] = offer
    return offers


def card(key, offer):
    name, path = SERVICES[key]
    dollars, cents = divmod(offer["price_cents"], 100)
    amount = f"${dollars:,}" + (f".{cents:02d}" if cents else "")
    return (
        f'<article class="card commercial-card"><h3><a href="{path}">{escape(name)}</a></h3>'
        f'<p class="commercial-amount"><strong>{amount}</strong> CAD</p>'
        f'<p>{escape(offer["inclusions"])}</p>'
        f'<p><strong>Availability</strong> {escape(offer["availability"])}</p>'
        f'<p><strong>Tax and charges</strong> {escape(offer["charges"])}</p></article>'
    )


def apply(root, offers, call_button, text_button):
    if not offers:
        return
    placements = {"/": [key for key in SERVICES if key in offers and key != "fuel-delivery"]}
    for key in offers:
        placements[SERVICES[key][1]] = [key]
    changed = set()
    for path, keys in placements.items():
        if not keys:
            continue
        target = root / ("index.html" if path == "/" else path.lstrip("/"))
        page = target.read_text(encoding="utf-8")
        anchor = '<section class="section soft" id="reviews">' if path == "/" else "</main>"
        if page.count(anchor) != 1:
            raise ValueError(f"Offer placement is unavailable at {path}")
        title = "Affordable Towing &amp; Roadside Assistance Pricing — Mississauga &amp; GTA" if path == "/" else "Pricing for eligible jobs"
        cards = "".join(card(key, offers[key]) for key in keys)
        section = (
            '<section class="section" aria-labelledby="commercial-pricing"><div class="wrap">'
            f'<h2 id="commercial-pricing">{title}</h2>'
            '<p>Dispatch answers 24/7. The prices below apply when the offer conditions are met. '
            'Call or text with your pickup so we can confirm your total before work starts.</p>'
            f'<div class="commercial-grid">{cards}</div><div class="btn-row">{call_button}{text_button}</div>'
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
