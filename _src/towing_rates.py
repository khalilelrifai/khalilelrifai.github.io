"""Render the regulatory disclosure and its separate customer quote section."""

from datetime import date
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re

PATH = "/towing-rates.html"
RECORD = "https://www.clientinformation.mto.gov.on.ca/tssea/view-rates/TO/230263512"
CONSENT = "https://www.ontario.ca/page/know-your-rights-when-getting-tow"
TOWING_RULES = "https://www.ontario.ca/laws/regulation/230167"
RATE_RULES = "https://www.ontario.ca/laws/regulation/230162"
TITLE = "Towing Rates & Pricing | ABR PRO Towing - Roadside Assistance"
DESCRIPTION = "View the Ontario maximum-rate disclosure and request an upfront towing or roadside assistance quote in Mississauga and authorized GTA locations."
FOOTER_LINK = '<li><a href="/towing-rates.html">Ontario Operator Information &amp; Maximum Rates</a></li>'
QUOTE_ITEMS = (
    ("Battery boost", "Supply the vehicle year, make and model and tell us what happens when you try to start it."),
    ("Car lockout", "Share the vehicle details and have proof that you are authorized to enter it."),
    ("Spare tire installation", "Tell us if you have a usable spare, any wheel-lock key and a safe place to work."),
    ("Fuel delivery", "Give the fuel type and amount needed so dispatch can confirm availability and price."),
    ("Basic local towing", "Give both addresses, the vehicle condition and any access restrictions."),
    ("Flatbed and motorcycle transport", "Provide the vehicle type, loading requirements, pickup and destination."),
    ("Underground towing", "Tell us the posted height clearance, level, access and space available."),
    ("Winch-out and recovery", "Describe the vehicle position, access and surface. An onward tow is a separate scope to discuss."),
)
CONTACT_FIELDS = {"business_address", "telephone", "email", "certificate_asset", "certificate_sha256", "release_on"}
CERTIFICATE_PATH = r"/img/ontario-tow-operator-certificate\.(?:png|webp|jpg)"


def is_certificate_asset(path):
    return bool(re.fullmatch(CERTIFICATE_PATH, path))

def preview_requested(local):
    if os.environ.get("CF_PAGES") != "1":
        return local
    branch = os.environ.get("CF_PAGES_BRANCH")
    if local and (not branch or branch == "main"):
        raise ValueError("R1 review preview cannot be enabled in the Cloudflare production build")
    return bool(branch and branch != "main")


def load(root):
    config = json.loads((root / "_src/rates_publication.json").read_text(encoding="utf-8"))
    groups = json.loads((root / "_src/towing_maximum_rates.json").read_text(encoding="utf-8"))
    if [len(group["rows"]) for group in groups] != [9, 12, 44]:
        raise ValueError("The verified Ontario schedule must contain 9 basic, 12 intermediate and 44 advanced entries")
    for group in groups:
        if any(len(row) != 3 or not all(isinstance(cell, str) and cell for cell in row) for row in group["rows"]):
            raise ValueError("Invalid Ontario maximum-rate row")
    publication = config["publication"]
    if publication is not None:
        if not isinstance(publication, dict) or set(publication) - {"schedule_effective_on"} != CONTACT_FIELDS or not all(
            isinstance(value, str) and value.strip() for value in publication.values()
        ):
            raise ValueError("The approved R1 record requires operator contacts, a release date and the issued certificate asset")
        released_on = date.fromisoformat(publication["release_on"])
        verified_on = date.fromisoformat(config["observed_on"])
        effective_on = date.fromisoformat(publication.get("schedule_effective_on", publication["release_on"]))
        if not max(verified_on, effective_on) <= released_on <= date.fromisoformat(config["certificate_expiry"]):
            raise ValueError("R1 dates do not match the verified schedule and certificate validity window")
        if not is_certificate_asset(publication["certificate_asset"]):
            raise ValueError("Provide the approved image of the issued Ontario certificate panel")
        asset = root / publication["certificate_asset"].lstrip("/")
        if not asset.is_file():
            raise ValueError("Approved issued certificate panel is missing")
        if hashlib.sha256(asset.read_bytes()).hexdigest() != publication["certificate_sha256"]:
            raise ValueError("Issued certificate bytes differ from the approved asset")
        if not re.fullmatch(r"\+[1-9]\d{7,14}", publication["telephone"]) or not re.fullmatch(
            r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+", publication["email"]
        ):
            raise ValueError("Invalid verified operator phone or email")
    return config, groups


def schedule_tables(groups):
    sections = []
    for group in groups:
        name = escape(group["category"])
        rows = "".join(
            f'<tr><th scope="row">{escape(service)}</th><td>{escape(unit)}</td><td>{escape(amount)}</td></tr>'
            for service, unit, amount in group["rows"]
        )
        sections.append(
            f'<details class="rate-group"><summary>{name} · {len(group["rows"])} entries</summary>'
            f'<div class="rate-table"><table><caption>{name} maximums</caption>'
            '<thead><tr><th scope="col">Service</th><th scope="col">Rate unit</th>'
            f'<th scope="col">Maximum</th></tr></thead><tbody>{rows}</tbody></table></div></details>'
        )
    return "\n".join(sections)


def content(config, rates, call_button, text_button, preview, offers=None):
    operator = escape(config["legal_name"])
    business = escape(config["operating_name"])
    certificate = escape(config["certificate"])
    expiry = escape(config["certificate_expiry"])
    observed_on = escape(config["observed_on"])
    release = config["publication"]
    if preview:
        status = ('<p class="rates-status"><strong>Review preview.</strong> The dated rate snapshot is shown below. '
                  'The operator contact disclosure and certificate copy are held for the approved release.</p>')
        contacts = ""
        certificate_image = ""
    else:
        status = ""
        address, email, phone, asset = (
            escape(release[k]) for k in ("business_address", "email", "telephone", "certificate_asset")
        )
        phone_display = f"({phone[2:5]}) {phone[5:8]}-{phone[8:]}" if re.fullmatch(r"\+1\d{10}", phone) else phone
        contacts = (
            f'<dt>Business address</dt><dd>{address}</dd><dt>Operator telephone</dt><dd><a href="tel:{phone}">{phone_display}</a></dd>'
            f'<dt>Operator email</dt><dd><a href="mailto:{email}">{email}</a></dd>'
        )
        certificate_image = (
            f'<figure class="rates-certificate"><a href="{asset}"><img src="{asset}" loading="lazy" '
            f'alt="Issued Ontario Tow Operator Certificate {certificate} for {operator}"></a>'
            '<figcaption><a href="' + asset + '">Open the issued certificate at full size</a></figcaption></figure>'
        )
    verified = f'Ontario record checked <time datetime="{observed_on}">{observed_on}</time>.'
    if not preview and "schedule_effective_on" in release:
        effective_on = escape(release["schedule_effective_on"])
        verified += f' Schedule effective <time datetime="{effective_on}">{effective_on}</time>.'
    offers = offers or {}
    cards = "".join(
        offers.get(service) or f'<article class="card"><h3>{escape(service)}</h3><p><strong>Request a quote</strong></p>'
        f'<p>{escape(copy)}</p></article>' for service, copy in QUOTE_ITEMS
    )
    return f"""
<section class="hero rates-hero">
  <div class="wrap rates-copy">
    <p class="kicker">Mississauga and authorized GTA locations</p>
    <h1>Towing Rates &amp; Pricing</h1>
    <p>Dispatch is available 24/7. Share the pickup, vehicle details and destination. We'll explain your quote, the items it includes and any work that needs an on-site assessment.</p>
    <div class="btn-row">{call_button}{text_button}</div>
    <p><a href="#ontario-maximums">Ontario operator information and maximum rates</a></p>
  </div>
</section>
<section class="section wrap" aria-labelledby="commercial-quotes">
  <h2 id="commercial-quotes">Affordable Towing &amp; Roadside Assistance Prices</h2>
  <p>Get an upfront quote for your pickup. Dispatch confirms the available equipment, any applicable tax and the amount you need to approve.</p>
  <div class="rates-grid">{cards}</div>
</section>
<section class="section wrap" aria-labelledby="ontario-maximums">
  <h2 id="ontario-maximums">Ontario maximum-rate disclosure</h2>
  {status}
  <p>These figures are the operator's Ontario-published maximums for applicable regulated work. Your quote depends on the agreed work. A zero-value entry gives no basis for charging a substitute amount. Ask dispatch to confirm the work and your quote.</p>
  <dl class="rates-identity">
    <dt>Legal operator</dt><dd>{operator}</dd>
    <dt>Operating name</dt><dd>{business}</dd>
    <dt>Tow operator certificate</dt><dd>{certificate}</dd>
    <dt>Certificate expiry</dt><dd><time datetime="{expiry}">{expiry}</time></dd>
    {contacts}
  </dl>
  {certificate_image}
  <p>{verified} <a href="{RECORD}">View the official Ontario operator record</a>.</p>
  {schedule_tables(rates)}
</section>
<section class="section wrap rates-copy" aria-labelledby="towing-rights">
  <h2 id="towing-rights">Consent, charges and itemized invoices</h2>
  <p>When Ontario requires consent, the operator must supply the applicable maximum-rate schedule at the time consent is requested. Check the proposed work, destination, applicable charges and taxes before agreeing. Ontario law provides exceptions, for example certain police- or inspector-directed tows.</p>
  <p>Before paying, get an itemized invoice showing the operator and certificate details, trip details, charges, applicable taxes and total. Keep the invoice and your receipt. <a href="{CONSENT}">Ontario towing rights and complaints</a>.</p>
  <p><a href="{TOWING_RULES}">Ontario Regulation 167/23</a> · <a href="{RATE_RULES}">Ontario Regulation 162/23</a></p>
</section>"""
