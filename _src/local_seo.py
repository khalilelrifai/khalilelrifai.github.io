"""Battery boost, car lockout and flat tire pages, written in local_seo.json."""
import html
import json
from pathlib import Path

DATA = json.loads((Path(__file__).with_name("local_seo.json")).read_text(encoding="utf-8"))
e = html.escape


def path(d):
    return "/services/" + d["slug"] + ".html"


def linked(text, phrase=None, href=None):
    """Turn one phrase of a section into a link to a related page."""
    if not phrase:
        return text
    if text.count(phrase) != 1:
        raise ValueError(f"Expected this phrase once: {phrase}")
    return text.replace(phrase, f'<a href="{href}">{phrase}</a>')


def body(d, tel, phone):
    sections = "\n".join(f"<h2>{e(title)}</h2>\n<p>{linked(e(text), *link)}</p>" for title, text, *link in d["sections"])
    return f"""<p>{e(d["intro"])}</p>
{sections}
<h2>Service area and quotes</h2>
<p>ABR PRO Towing - Roadside Assistance serves Mississauga and the GTA in authorized locations. Restricted towing zones are excluded. Call <a href="{tel}">{phone}</a> for a quote and an estimated arrival time. See our <a href="/service-areas.html">service areas</a> and <a href="/reviews.html">Google reviews</a>.</p>
<p>If towing is needed, read <a href="https://www.ontario.ca/page/know-your-rights-when-getting-tow">Ontario's towing consumer rights</a> before authorizing the tow.</p>
"""


def guides(tel, phone):
    """Page data in the same shape as specialty.GUIDES."""
    return {path(d): {**d, "body": body(d, tel, phone), "faq": [(q, e(a)) for q, a in d["faq"]]} for d in DATA}
