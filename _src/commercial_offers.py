"""Render approved commercial offers independently of the Ontario rate schedule."""

from datetime import date
from html import escape
import json
import re

import specialty


CONFIG = "_src/commercial_offers.json"
PATH = "/pricing.html"
TITLE = "Towing & Roadside Assistance Pricing | Mississauga & GTA | ABR PRO Towing - Roadside Assistance"
DESCRIPTION = "Compare what affects towing and roadside assistance costs in Mississauga and authorized GTA areas. Call or text 24/7 for an upfront quote."
HEADING = "Towing and Roadside Assistance Pricing"
STYLESHEET = "css/roadside-pricing.css"
STYLE = f'<link rel="stylesheet" href="/{STYLESHEET}">\n'
SERVICES = {
    "battery-boost": ("Battery boost", "/services/battery-boost.html"),
    "car-lockout": ("Car lockout", "/services/car-lockout.html"),
    "spare-tire": ("Spare tire installation", "/services/flat-tire-change.html"),
}
DETAILS = {
    "battery-boost": (
        "One standard jump-start attempt for a compatible 12 V passenger car or light SUV.",
        "Safe access to manufacturer-approved jump points. Up to 20 minutes on-site. "
        "Battery replacement, diagnosis and towing require separate quotes.",
    ),
    "car-lockout": (
        "Standard nondestructive entry when the keys are inside a passenger car or light SUV.",
        "Show that you are authorized to access the vehicle. Safe access and up to 20 minutes on-site. "
        "Excludes specialist entry, locksmith work, key cutting and programming.",
    ),
    "spare-tire": (
        "Installation of one compatible, usable spare that you supply.",
        "Safe, level ground and a wheel-lock key if needed. Up to 25 minutes on-site. "
        "Excludes puncture repair, damaged wheels and seized hardware.",
    ),
}
ROADSIDE_PAGE = "/services/roadside-assistance.html"
RECOVERY_PAGE = "/services/accident-recovery.html"
TRANSPORT_PAGE = "/services/vehicle-transport.html"
CONTACT_PAGE = "/contact.html"
QUOTE_SERVICES = (
    ("local-towing", "Local car towing", "/towing-mississauga.html", "Share both addresses, vehicle type, and whether it rolls and steers. Route and loading affect the quote."),
    ("emergency-towing", "Emergency towing", "/services/emergency-towing.html", "Provide a safe pickup point, vehicle condition and destination. Dispatch confirms access and availability."),
    ("long-distance-towing", "Long-distance towing", TRANSPORT_PAGE, "Provide pickup and drop-off addresses, vehicle condition and the requested date."),
    ("flatbed-towing", "Flatbed towing", specialty.FLATBED, "Tell dispatch the vehicle type and loading needs. Equipment and availability are confirmed for the job."),
    ("fuel-delivery", "Emergency fuel delivery", ROADSIDE_PAGE + "#fuel-delivery", "Ask about availability. Confirm fuel type, quantity, safe access and whether fuel is included in the total."),
    ("tire-repair", "Flat tire assessment or tire repair", ROADSIDE_PAGE, "Describe the damage and tell us if you have a usable spare. Dispatch confirms the safe options."),
    ("motorcycle-towing", "Motorcycle towing", TRANSPORT_PAGE + "#motorcycle-towing", "Share the motorcycle model, pickup, destination and whether it rolls. Confirm suitable equipment."),
    ("underground-towing", "Underground garage towing", specialty.GARAGE, "Share the lowest posted clearance, entrance, level and stall. Dispatch checks access before accepting."),
    ("winch-out", "Winch-out and vehicle recovery", specialty.RECOVERY, "Send a pin and describe the surface, access and vehicle position. Equipment and recovery scope affect the quote."),
    ("accident-recovery", "Accident recovery", RECOVERY_PAGE, "Confirm the scene is safe and share any instructions from police or the collision reporting centre."),
    ("vehicle-transport", "Scheduled vehicle transportation", TRANSPORT_PAGE, "Share both addresses, pickup instructions, timing and whether the vehicle runs."),
    ("commercial-towing", "Commercial and specialized towing enquiries", CONTACT_PAGE, "Provide the vehicle weight, dimensions and situation so dispatch can confirm equipment and availability."),
    ("junk-removal", "Junk car removal enquiries", CONTACT_PAGE, "Share the vehicle condition and site access. Confirm collection and operator availability with dispatch."),
    ("scrap-removal", "Scrap car removal enquiries", CONTACT_PAGE, "Share the year, make, model and pickup location so dispatch can assess the request."),
)
QUOTE_POLICY = (
    "Call or text with your pickup, vehicle and the help you need. We confirm availability and the complete quote, "
    "including applicable tax, before you approve dispatch. If the scope changes, we ask for approval of the "
    "revised price before extra work begins."
)
TAX_TREATMENTS = ("hst-extra", "no-hst")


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
    if tax.get("owner_authorized") is not True:
        raise ValueError("Commercial tax publication requires explicit owner authorization")
    if iso_date(tax.get("owner_confirmed_on")) > release:
        raise ValueError("Tax confirmation must be dated on or before commercial release")
    status, rate = tax.get("status"), tax.get("rate_bps")
    if type(rate) is not int:
        raise ValueError("A confirmed tax rate is required")
    if tax["treatment"] == "no-hst":
        if status != "not-registered-not-required" or rate != 0 or tax.get("effective_on") is not None:
            raise ValueError("The no-HST treatment requires confirmation that registration is not required")
    elif status != "registered" or rate != 1300 or iso_date(tax.get("effective_on")) > release:
        raise ValueError("HST treatment requires verified Ontario registration, rate and effective date")
    if not data["offers"]:
        raise ValueError("Commercial publication requires at least one approved offer")
    scope = data.get("offer_scope")
    if (not isinstance(scope, dict) or scope.get("owner_verified") is not True
            or not all(isinstance(scope.get(key), str) and scope[key].strip()
                       for key in ("area", "availability", "included_travel"))):
        raise ValueError("Starting prices require verified geography, availability and included travel")
    offers = {}
    for offer in data["offers"]:
        if not isinstance(offer, dict) or set(offer) != {"service", "price_cents"}:
            raise ValueError("An approved offer needs exactly a service and a price")
        key = offer["service"]
        amount = offer["price_cents"]
        if key not in SERVICES or key in offers or type(amount) is not int or amount <= 0:
            raise ValueError("Invalid or duplicate approved offer")
        offers[key] = {**offer, "tax_treatment": tax["treatment"], "scope": scope}
    return offers


def catalogue_release(root, preview):
    value = json.loads((root / CONFIG).read_text(encoding="utf-8")).get("catalogue_release_on")
    return None if preview or value is None else iso_date(value)


def quote_entries(offers):
    roadside = (
        (key, name, path, " ".join(DETAILS[key]))
        for key, (name, path) in SERVICES.items() if key not in offers
    )
    return [*roadside, *QUOTE_SERVICES]


def catalogue_schema(domain, offers):
    entries = [(key, SERVICES[key][0]) for key in SERVICES if key in offers]
    entries.extend((key, name) for key, name, _, _ in quote_entries(offers))
    return {
        "@type": "ItemList", "@id": domain + PATH + "#service-catalogue",
        "name": "Towing and roadside quote catalogue",
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": name, "url": domain + PATH + "#" + key}
            for position, (key, name) in enumerate(entries, 1)
        ],
    }


def cad(cents):
    dollars, remainder = divmod(cents, 100)
    return f"${dollars:,}" + (f".{remainder:02d}" if remainder else "")


def offer_scope(offers):
    terms = next(iter(offers.values()))["scope"]
    return (
        '<aside class="commercial-scope" aria-label="Starting-price eligibility and quotes">'
        f'<p><strong>Eligible pickups.</strong> {escape(terms["area"])} {escape(terms["included_travel"])}</p>'
        f'<p><strong>Dispatch is available 24/7.</strong> {escape(terms["availability"])}</p>'
        '<p><strong>Know your total before dispatch.</strong> A qualifying job can be booked at the starting price. '
        'Any equipment or additional work needed will be included in the complete quote. '
        'We confirm the complete price, including applicable tax, and get your approval before dispatch. '
        'If the job changes, we get your approval for the revised total before doing any additional work.</p></aside>'
    )


def card(key, offer):
    name, path = SERVICES[key]
    inclusions, eligibility = DETAILS[key]
    cents = offer["price_cents"]
    treatment = offer["tax_treatment"]
    tax_label = {
        "hst-extra": f"Before HST. Starting total with 13% Ontario HST: {cad(cents + (cents * 13 + 50) // 100)} CAD.",
        "no-hst": "No HST charged.",
    }[treatment]
    return (
        f'<article class="card commercial-card" id="{key}"><h3><a href="{path}">{escape(name)}</a></h3>'
        f'<p class="commercial-amount">From <strong>{cad(cents)}</strong> CAD</p>'
        f'<p class="commercial-tax">{tax_label}</p>'
        f'<p>{escape(inclusions)}</p>'
        f'<p><strong>To qualify</strong> {escape(eligibility)}</p></article>'
    )


def content(offers, call_button, text_button, rates_link):
    cards = "".join(card(key, offers[key]) for key in SERVICES if key in offers)
    offers_section = f"""
<section class="section soft" aria-labelledby="commercial-offers"><div class="wrap">
  <h2 id="commercial-offers">Prices for eligible roadside assistance services</h2>
  {offer_scope(offers)}
  <div class="commercial-grid">{cards}</div>
</div></section>""" if cards else ""
    quote_cards = "".join(
        f'<article class="card commercial-card" id="{key}"><h3><a href="{path}">{escape(name)}</a></h3>'
        f'<p><strong>By quote</strong> · {escape(detail)}</p></article>'
        for key, name, path, detail in quote_entries(offers)
    )
    return f"""
<section class="section commercial-hero"><div class="wrap">
  <p class="commercial-kicker">Mississauga and authorized GTA locations</p>
  <h1>{escape(HEADING)}</h1>
  <p><strong>Dispatch is available 24/7, including holidays.</strong> {QUOTE_POLICY}</p>
  <div class="btn-row">{call_button}{text_button}</div>
</div></section>
{offers_section}
<section class="section soft" aria-labelledby="commercial-quotes"><div class="wrap">
  <h2 id="commercial-quotes">Compare services by quote</h2>
  <p>Start with what happened. The distance, vehicle, access and equipment determine the complete quote.</p>
  <div class="commercial-grid">{quote_cards}</div>
</div></section>
<section class="section" aria-labelledby="commercial-faq"><div class="wrap commercial-details">
  <div>
    <h2 id="commercial-faq">Pricing questions</h2>
    <h3>How much does a tow cost in Mississauga?</h3>
    <p>Send the pickup and destination along with the vehicle type and condition. Dispatch will confirm the total before you approve the tow.</p>
    <h3>How do I compare quotes?</h3>
    <p>Give each provider the same route and vehicle details, then compare complete totals for the same work, including equipment, mileage and applicable tax.</p>
    <h3>What if I only need roadside help?</h3>
    <p>Tell dispatch if you need a jump-start, lockout help or a spare tire change. We can check whether roadside assistance is appropriate for your vehicle and location.</p>
    <h3>Where can I request service?</h3>
    <p>Check our <a href="/service-areas.html">Mississauga and GTA service areas</a>, then contact dispatch to confirm your pickup.</p>
  </div>
  <div class="commercial-disclosure">
    <h2>Ontario maximum rates</h2>
    <p>Ontario maximum rates set regulatory limits. Your confirmed quote gives the price for your job.</p>
    <p><a href="{rates_link}">Read our Ontario maximum rates, operator certificate and consent information</a></p>
  </div>
</div></section>
"""


def apply(root, offers, call_button, text_button, release):
    placements = dict.fromkeys((
        "/", "/towing-mississauga.html", "/service-areas.html", "/services/",
        "/services/emergency-towing.html", ROADSIDE_PAGE, RECOVERY_PAGE,
        TRANSPORT_PAGE, *(path for _, path in SERVICES.values()),
    ), ())
    placements["/"] = tuple(key for key in SERVICES if key in offers)
    for key in offers:
        placements[SERVICES[key][1]] = [key]
    changed = set()
    for path, keys in placements.items():
        target = root / (path.lstrip("/") + "index.html" if path.endswith("/") else path.lstrip("/"))
        page = target.read_text(encoding="utf-8")
        anchor = '<section class="section soft" id="reviews">' if path == "/" else "</main>"
        if page.count(anchor) != 1:
            raise ValueError(f"Offer placement is unavailable at {path}")
        title = "Towing and roadside pricing" if path == "/" else "Upfront pricing and quotes"
        cards = "".join(card(key, offers[key]) for key in keys)
        grid = f'<div class="commercial-grid">{cards}</div>' if cards else ""
        details = (
            f'{offer_scope(offers)}{grid}<div class="btn-row">{call_button}{text_button}</div>'
            if cards else '<p>Compare what affects the price. Dispatch confirms the complete quote before you approve the job.</p>'
        )
        section = (
            '<section class="section" aria-labelledby="commercial-pricing"><div class="wrap">'
            f'<h2 id="commercial-pricing">{title}</h2>'
            f'{details}<p><a href="{PATH}">See towing and roadside pricing</a></p>'
            '</div></section>\n'
        )
        if cards:
            page = page.replace("</head>", STYLE + "</head>", 1)
        target.write_text(page.replace(anchor, section + anchor, 1), encoding="utf-8")
        changed.add(path)
    sitemap = root / "sitemap.xml"
    xml = sitemap.read_text(encoding="utf-8")
    sitemap.write_text(re.sub(
        r"(<loc>https://abrprotowing\.com(/[^<]*)</loc><lastmod>)([^<]+)",
        lambda match: match[1] + max(match[3], release) if match[2] in changed else match[0],
        xml,
    ), encoding="utf-8")
