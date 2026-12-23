"""Render approved commercial offers independently of the Ontario rate schedule."""

from datetime import date
from html import escape
import json
import re

import specialty


CONFIG = "_src/commercial_offers.json"
PATH = "/pricing.html"
TITLE = "Towing Cost in Mississauga & the GTA: What Affects Your Quote | ABR PRO Towing - Roadside Assistance"
DESCRIPTION = "How much is a tow in Mississauga? See what changes the cost, how to compare quotes and how to check Ontario maximum rates. Call or text 24/7 for an upfront quote."
HEADING = "Towing and roadside assistance costs in Mississauga and the GTA"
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
        "Safe access to manufacturer-approved jump points. "
        "Battery replacement, diagnosis and towing require separate quotes.",
    ),
    "car-lockout": (
        "Standard nondestructive entry when the keys are inside a passenger car or light SUV.",
        "Show that you are authorized to access the vehicle. Safe access is required. "
        "Excludes specialist entry, locksmith work, key cutting and programming.",
    ),
    "spare-tire": (
        "Installation of one compatible, usable spare that you supply.",
        "Safe, level ground and a wheel-lock key if needed. "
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
    ("fuel-delivery", "Emergency fuel delivery", specialty.FUEL, "Share the fuel type, quantity and pickup location. We confirm the total for delivery and fuel before dispatch."),
    ("tire-repair", "Flat tire assessment or tire repair", ROADSIDE_PAGE, "Describe the damage and tell us if you have a usable spare. Dispatch confirms the safe options."),
    ("motorcycle-towing", "Motorcycle towing", specialty.MOTORCYCLE, "Share the motorcycle model, pickup, destination and whether it rolls. Confirm suitable equipment."),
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
TAX_TREATMENTS = ("hst-extra", "no-hst", "if-applicable")
FUEL = "fuel-delivery"
TOW = "local-towing"
TOW_TERMS = {
    TOW: "Accessible car that rolls and steers. Flatbed or garage pickups have their own starting prices.",
    "emergency-towing": "Accessible breakdown car that rolls and steers. Restricted towing zones are excluded.",
    "flatbed-towing": "A rolling, steerable car with enough room for standard flatbed loading and unloading.",
    "motorcycle-towing": "An upright motorcycle that rolls and steers. Standard securement included. Confirm equipment before dispatch.",
    "underground-towing": "Rolling, steerable car with direct truck access. Confirm clearance, entrance and parking level first. Special extraction is separate.",
}
# Keep the same catalogue links when a service moves between a quote and a price.
PRICEABLE = SERVICES | {
    key: (name, path) for key, name, path, _ in QUOTE_SERVICES if key == FUEL or key in TOW_TERMS
}
ROAD_HELP = (*SERVICES, FUEL)
OFFER_CSS = '<link rel="stylesheet" href="/css/commercial-offers.css">\n'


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
    if tax["treatment"] == "if-applicable":
        if set(tax) != {"treatment", "owner_confirmed_on", "owner_authorized"}:
            raise ValueError("Conditional notice must not assert a tax rate or registration")
    else:
        status, rate = tax.get("status"), tax.get("rate_bps")
        if type(rate) is not int:
            raise ValueError("A confirmed tax rate is required")
        if tax["treatment"] == "no-hst":
            if status != "not-registered-not-required" or rate != 0 or tax.get("effective_on") is not None:
                raise ValueError("The no-HST treatment requires confirmation that registration is not required")
        elif status != "registered" or rate != 1300 or iso_date(tax.get("effective_on")) > release:
            raise ValueError("HST treatment requires verified Ontario registration, rate and effective date")
    if not isinstance(data.get("offers"), list) or not data["offers"]:
        raise ValueError("Commercial publication requires at least one approved offer")
    scope = data.get("offer_scope")
    if (not isinstance(scope, dict) or scope.get("owner_verified") is not True
            or not all(isinstance(scope.get(key), str) and scope[key].strip()
                       for key in ("area", "availability", "included_travel"))):
        raise ValueError("Starting prices require verified geography, availability and included travel")
    offers = {}
    for offer in data["offers"]:
        if not isinstance(offer, dict):
            raise ValueError("Expected a commercial offer")
        key = offer.get("service")
        fields = {"service", "price_cents"}
        if key in TOW_TERMS:
            fields.update(("included_loaded_km", "basic_tow_verified"))
            km = offer.get("included_loaded_km")
            if (offer.get("basic_tow_verified") is not True
                    or type(km) is not int or km <= 0):
                raise ValueError("Confirm basic tow eligibility and included loaded kilometres")
        elif key == FUEL:
            fields.add("fuel_at_cost")
            if offer.get("fuel_at_cost") is not True:
                raise ValueError("Fuel delivery requires confirmation of fuel charged at cost")
        if set(offer) != fields:
            raise ValueError("Unexpected commercial offer fields")
        amount = offer["price_cents"]
        if not isinstance(key, str) or key not in PRICEABLE or key in offers or type(amount) is not int or amount <= 0:
            raise ValueError("Invalid or duplicate approved offer")
        offers[key] = {**offer, "tax_treatment": tax["treatment"], "scope": scope}
    cities = scope.get("eligible_cities", [])
    if not isinstance(cities, list) or not all(isinstance(city, str) and city.strip() for city in cities):
        raise ValueError("Expected a list of eligible cities")
    return offers


def catalogue_release(root, preview):
    value = json.loads((root / CONFIG).read_text(encoding="utf-8")).get("catalogue_release_on")
    return None if preview or value is None else iso_date(value)


def quote_entries(offers):
    roadside = (
        (key, name, path, " ".join(DETAILS[key]))
        for key, (name, path) in SERVICES.items() if key not in offers
    )
    return list(roadside) + [item for item in QUOTE_SERVICES if item[0] not in offers]


def priced_name(key):
    return "Fuel delivery fee" if key == FUEL else PRICEABLE[key][0]


def catalogue_schema(domain, offers):
    entries = [(key, priced_name(key)) for key in PRICEABLE if key in offers]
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
    treatment = next(iter(offers.values()))["tax_treatment"]
    cities = next(iter(offers.values()))["scope"].get("eligible_cities", [])
    area = ("Pickup areas include " + escape(", ".join(cities)) + ".") if cities else "Check each offer for pickup areas and hours."
    notice = {"hst-extra": "Prices exclude 13% HST.", "no-hst": "No HST charged.",
              "if-applicable": "Applicable taxes are extra."}[treatment]
    return (
        '<aside class="commercial-scope" id="offer-terms" aria-label="Starting-price eligibility and quotes">'
        f'<p><strong>Dispatch is available 24/7.</strong> {area}</p>'
        f'<p class="commercial-tax"><strong>{notice}</strong> We confirm the total, including travel and equipment, '
        'and get your approval before dispatch. '
        'If the job changes, we confirm the revised total with you before doing any additional work.</p></aside>'
    )


def service_terms(key, offer):
    if key == FUEL:
        return ("Delivery to a safely accessible vehicle. Fuel is extra at the pump price.",
                "Tell us the fuel type and quantity. We confirm the combined total before dispatch.")
    if key in TOW_TERMS:
        return (f"Dispatch, standard loading and up to {offer['included_loaded_km']} km of towing from pickup to drop-off.",
                TOW_TERMS[key])
    return DETAILS[key]


def card(key, offer, *, catalogue=False):
    _, path = PRICEABLE[key]
    inclusions, eligibility = service_terms(key, offer)
    cents = offer["price_cents"]
    fuel = '<span class="commercial-extra"> + fuel at cost</span>' if key == FUEL else ""
    # Service pages prefix offer anchors so they never collide with section ids.
    anchor = key if catalogue else "offer-" + key
    href = path if catalogue else f"{PATH}#{key}"
    title = priced_name(key)
    terms = offer["scope"]
    conditions = " ".join(escape(terms[k]) for k in ("area", "availability", "included_travel"))
    if key in TOW_TERMS:
        conditions = (f'{escape(terms["area"])} 24/7 dispatch. Travel to pickup included. '
                      'Longer trips, collisions and recovery require separate quotes.')
    return (
        f'<article class="card commercial-card commercial-priced" id="{anchor}">'
        f'<h3><a href="{href}">{escape(title)}</a></h3>'
        f'<p class="commercial-amount">Starting from <strong>{cad(cents)}</strong> CAD{fuel}</p>'
        f'<p>{escape(inclusions)}</p>'
        f'<p>{escape(eligibility)}</p>'
        f'<p class="commercial-conditions"><strong>When this price applies</strong> {conditions}</p>'
        '</article>'
    )


def content(offers, call_button, text_button, rates_link):
    cards = "".join(card(key, offers[key], catalogue=True) for key in PRICEABLE if key in offers)
    title = price_heading(offers)
    offers_section = f"""
<section class="section soft" aria-labelledby="commercial-offers"><div class="wrap">
  <h2 id="commercial-offers">{title}</h2>
  {offer_scope(offers)}
  <div class="commercial-grid commercial-prices">{cards}</div>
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
<section class="section" aria-labelledby="call-to-receipt"><div class="wrap prose">
  <h2 id="call-to-receipt">What happens from call to receipt</h2>
  <ol>
    <li><strong>Tell us what happened.</strong> Call or text the pickup, the destination and the vehicle.</li>
    <li><strong>Approve the quote.</strong> You get the total for the agreed work, including applicable tax, before we dispatch. If something can only be assessed on site, you approve that price before the work begins.</li>
    <li><strong>Choose where the vehicle goes.</strong> In Ontario that’s your decision, unless police or another official directs the tow.</li>
    <li><strong>Read and sign the consent form.</strong> Before we move your vehicle for a tow, we give you our maximum rates, a list of your rights and a consent form. Never sign a blank form, whichever company you use, and keep your copy.</li>
    <li><strong>Read the itemized invoice.</strong> You see it before you’re asked to pay.</li>
    <li><strong>Pay your way.</strong> Choose credit card, debit card, contactless phone payment or cash, and keep the receipt.</li>
  </ol>
  <p>Ontario explains <a href="https://www.ontario.ca/page/know-your-rights-when-getting-tow">your rights when getting a tow</a>. Those rules don’t cover roadside help such as a battery boost or a tire change. We still confirm the total before you approve dispatch.</p>
</div></section>
<section class="section soft" aria-labelledby="commercial-faq"><div class="wrap commercial-details">
  <div>
    <h2 id="commercial-faq">Pricing questions</h2>
    <h3>How much does a tow cost in Mississauga?</h3>
    <p>The distance between your two addresses is only the start. These can also change a towing quote:</p>
    <ul>
      <li>Whether the vehicle rolls, steers and shifts into neutral</li>
      <li>Access, such as an underground garage, a gate or a tight driveway</li>
      <li>Equipment, such as a flatbed</li>
      <li>Recovery work before the tow, such as pulling a car out of snow or mud</li>
    </ul>
    <p>Send these details with the pickup and destination. Dispatch will confirm the total before you approve the tow.</p>
    <h3>Is there a minimum cost for a tow in Ontario?</h3>
    <p>Ontario’s rules limit how much a company can charge you. Each certified operator files its own maximum rates and can’t go above them. What you pay within that limit depends on the job, so ask for the total. You can look up any operator’s maximum rates and certificate status on <a href="https://www.clientinformation.mto.gov.on.ca/">Ontario’s rates portal</a>.</p>
    <h3>How much is a tow per kilometre?</h3>
    <p>Some companies quote a base fee plus a rate per kilometre. Others give one total. A low rate per kilometre can still lead to a higher bill once loading or special equipment is added. Ask how many kilometres are included and which extras could apply.</p>
    <h3>What’s the cheapest way to get a tow?</h3>
    <ul>
      <li>Check whether you need one. A <a href="/services/battery-boost.html">battery boost</a>, a <a href="/services/flat-tire-change.html">spare tire change</a> or a <a href="/services/fuel-delivery.html">fuel delivery</a> may get you moving.</li>
      <li>Look for coverage you already have through an auto club, your insurer or your vehicle’s warranty.</li>
      <li>Choose a suitable shop close to the pickup, and confirm that it can take the vehicle.</li>
      <li>Give every company the same details, then compare complete totals.</li>
    </ul>
    <h3>How do I compare quotes?</h3>
    <p>Give each provider the same route and vehicle details, then compare complete totals for the same work, including equipment, mileage and applicable tax.</p>
    <h3>What if I only need roadside help?</h3>
    <p>Tell dispatch if you need a jump-start, lockout help or a spare tire change. We can check whether roadside assistance is appropriate for your vehicle and location.</p>
    <h3>Where can I request service?</h3>
    <p>Check our <a href="/service-areas.html">Mississauga and GTA service areas</a>, then contact dispatch to confirm your pickup.</p>
    <h3>Can I claim the cost of a tow back?</h3>
    <p>That depends on your insurer or auto club. Some ask you to contact them before you arrange a tow, so check first if you can. Keep the itemized invoice and the receipt.</p>
  </div>
  <div class="commercial-disclosure">
    <h2>Ontario maximum rates</h2>
    <p>Ontario maximum rates set regulatory limits. Your confirmed quote gives the price for your job.</p>
    <p><a href="{rates_link}">Read our Ontario maximum rates, operator certificate and consent information</a></p>
  </div>
</div></section>
"""


def price_heading(keys):
    if not set(keys).intersection(TOW_TERMS):
        return "Roadside assistance starting prices"
    if len(keys) == 1:
        return "Towing starting price"
    return "Towing and roadside starting prices" if set(keys).intersection(ROAD_HELP) else "Towing starting prices"


def apply(root, offers, call_button, text_button, release, city_pages):
    placements = dict.fromkeys((
        "/", "/towing-mississauga.html", "/service-areas.html", "/services/",
        "/services/emergency-towing.html", ROADSIDE_PAGE, RECOVERY_PAGE,
        TRANSPORT_PAGE, *(path for _, path in SERVICES.values()),
    ), ())
    active = tuple(key for key in PRICEABLE if key in offers)
    # The homepage stays compact. The complete list lives on the pricing page.
    placements["/"] = (TOW, *[k for k in active if k in ROAD_HELP][:3]) if TOW in active else active[:4]
    for key in TOW_TERMS:
        if key in offers and key != TOW:
            placements[PRICEABLE[key][1].split("#")[0]] = (key,)
    if FUEL in offers:
        placements[PRICEABLE[FUEL][1]] = (FUEL,)
    placements["/service-areas.html"] = active
    placements[ROADSIDE_PAGE] = tuple(key for key in ROAD_HELP if key in offers)
    for key in SERVICES:
        if key in offers:
            placements[SERVICES[key][1]] = (key,)
    if offers:
        scope = next(iter(offers.values()))["scope"]
        for city in scope.get("eligible_cities", []):
            if city in city_pages:
                placements[city_pages[city]] = active
    changed = {}
    catalogue_date = catalogue_release(root, False) or release
    for path, keys in placements.items():
        target = root / (path.lstrip("/") + "index.html" if path.endswith("/") else path.lstrip("/"))
        page = target.read_text(encoding="utf-8")
        anchor = '<section class="section soft" id="reviews">' if path == "/" else "</main>"
        if page.count(anchor) != 1:
            raise ValueError(f"Offer placement is unavailable at {path}")
        title = "Get an upfront quote"
        cards = "".join(card(key, offers[key]) for key in keys)
        grid = f'<div class="commercial-grid commercial-prices">{cards}</div>' if cards else ""
        if cards:
            title = price_heading(keys)
        details = (
            f'{offer_scope(offers)}{grid}<div class="btn-row">{call_button}{text_button}</div>'
            if cards else (
                '<p>Call or text with your pickup location, vehicle and the help you need. '
                'For towing, include your destination. We confirm the total before you approve dispatch.</p>'
            )
        )
        if not cards and path == "/":
            details += f'<div class="btn-row">{call_button}{text_button}</div>'
        link_label = "See towing and roadside pricing" if cards else "See what affects your quote"
        section = (
            '<section class="section" aria-labelledby="commercial-pricing"><div class="wrap">'
            f'<h2 id="commercial-pricing">{title}</h2>'
            f'{details}<p><a href="{PATH}">{link_label}</a></p>'
            '</div></section>\n'
        )
        if cards:
            page = page.replace("</head>", STYLE + OFFER_CSS + "</head>", 1)
        target.write_text(page.replace(anchor, section + anchor, 1), encoding="utf-8")
        changed[path] = release if cards else catalogue_date
    sitemap = root / "sitemap.xml"
    xml = sitemap.read_text(encoding="utf-8")
    sitemap.write_text(re.sub(
        r"(<loc>https://abrprotowing\.com(/[^<]*)</loc><lastmod>)([^<]+)",
        lambda match: match[1] + max(match[3], changed[match[2]]) if match[2] in changed else match[0],
        xml,
    ), encoding="utf-8")
