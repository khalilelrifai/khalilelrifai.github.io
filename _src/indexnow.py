"""Notify IndexNow of deployed public page changes; no third-party dependencies."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
import re
from pathlib import Path
import subprocess
import time
from urllib.parse import urlsplit
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

HOST = "abrprotowing.com"
BASE = "https://" + HOST
KEY = "82198492edc9c3570c179da012ce3713"
KEY_PATH = KEY + ".txt"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

def git(*args):
    return subprocess.check_output(["git", *args], text=True)

def pages(xml):
    urls = [el.text for el in ET.fromstring(xml).findall("s:url/s:loc", NS)]
    result = {}
    for url in urls:
        p = urlsplit(url)
        if p.scheme != "https" or p.netloc != HOST or p.query or p.fragment or not p.path.startswith("/"):
            raise ValueError("Unexpected sitemap URL: " + url)
        path = p.path.lstrip("/")
        if not path or path.endswith("/"):
            path += "index.html"
        if not path.endswith(".html") or ".." in Path(path).parts:
            raise ValueError("Unexpected sitemap page: " + path)
        result[path] = url
    return result

def get(url, *, page=False):
    req = Request(url, headers={"User-Agent": "ABR-Pro-Towing-IndexNow/1.0", "Cache-Control": "no-cache", "Accept-Encoding": "identity"})
    with urlopen(req, timeout=20) as response:
        if response.status != 200 or response.geturl() != url:
            raise RuntimeError(f"{url}: expected HTTP 200 at the original URL; got {response.status} at {response.geturl()}")
        if page:
            if response.headers.get_content_type() != "text/html":
                raise RuntimeError(f"{url}: unexpected content type")
            if re.search(r"\b(?:noindex|none)\b", response.headers.get("X-Robots-Tag", ""), re.I):
                raise RuntimeError(f"{url}: X-Robots-Tag blocks indexing")
        return response.read()

def decode_cf_email(encoded):
    b = bytes.fromhex(encoded)
    if len(b) < 2:
        raise ValueError("Invalid Cloudflare email encoding")
    return bytes(v ^ b[0] for v in b[1:]).decode("utf-8")

class Content(HTMLParser):
    """Compare semantic HTML, preserving metadata, text, links and scripts."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.events = []
        self.hidden = []
        self.raw = None
        self.canonical = []
        self.robots = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.hidden:
            if tag not in VOID:
                self.hidden.append(tag)
            return
        # Cloudflare's email protection is a reversible representation of the
        # same address, not permission to ignore arbitrary links or page text.
        if tag == "script" and re.fullmatch(r"/cdn-cgi/scripts/[a-zA-Z0-9]+/cloudflare-static/email-decode\.min\.js", a.get("src", "")):
            self.hidden.append(tag)
            return
        # Cloudflare Web Analytics injects an integrity-pinned beacon at the edge.
        # Keep arbitrary scripts, or near-matches without the beacon metadata.
        if (tag == "script" and "data-cf-beacon" in a
                and re.fullmatch(r"sha512-[A-Za-z0-9+/]+={0,2}", a.get("integrity") or "")
                and re.fullmatch(r"https://static\.cloudflareinsights\.com/beacon\.min\.js(?:/[A-Za-z0-9]+)?", a.get("src") or "")):
            self.hidden.append(tag)
            return
        if tag == "span" and a.get("class") == "__cf_email__" and a.get("data-cfemail"):
            self.events.append(("text", decode_cf_email(a["data-cfemail"])))
            self.hidden.append(tag)
            return
        if tag == "a":
            m = re.fullmatch(r"/cdn-cgi/l/email-protection#([0-9a-fA-F]+)", a.get("href", ""))
            if m:
                a["href"] = "mailto:" + decode_cf_email(m.group(1))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag == "meta" and (a.get("name") or "").lower() in ("robots", "bingbot", "googlebot"):
            self.robots.append(a.get("content", ""))
        # Only remove the known legacy browser credential from the review panel.
        if "live-reviews" in (a.get("class") or "").split():
            a.pop("data-key", None)
        self.events.append(("start", tag, tuple(sorted(a.items()))))
        if tag in ("script", "style", "pre", "textarea"):
            self.raw = tag
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)
    def handle_endtag(self, tag):
        if self.hidden:
            if self.hidden[-1] == tag:
                self.hidden.pop()
            return
        if tag not in VOID:
            self.events.append(("end", tag))
        if self.raw == tag:
            self.raw = None
    def handle_data(self, data):
        if self.hidden:
            return
        if self.raw:
            value = data.strip()
        else:
            value = " ".join(data.split())
        if value:
            self.events.append(("text", value))

VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())

def content_signature(content, url):
    p = Content()
    p.feed(content.decode("utf-8-sig"))
    p.close()
    if p.hidden or p.canonical != [url]:
        raise ValueError("Missing or incorrect canonical URL")
    if any(re.search(r"\b(?:noindex|none)\b", value, re.I) for value in p.robots):
        raise ValueError("Page contains noindex")
    return p.events

def deployed_matches(actual, expected, url):
    # A correct canonical, indexable HTML document is mandatory even for an exact match.
    a, b = content_signature(actual, url), content_signature(expected, url)
    if a == b:
        return True
    # Report only the location/type of the mismatch, never HTML or secrets.
    first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    print(f"{url}: content differs at event {first}; received {len(a)} events, expected {len(b)}; "
          f"received sha256={hashlib.sha256(actual).hexdigest()[:16]}, expected sha256={hashlib.sha256(expected).hexdigest()[:16]}", flush=True)
    return False

def verify_removed(url, current_urls):
    """A delisted URL must be gone or redirect to a live replacement."""
    try:
        with urlopen(Request(url, headers={"User-Agent": "ABR-Pro-Towing-IndexNow/1.0"}), timeout=20) as response:
            destination = response.geturl()
    except HTTPError as error:
        if error.code in (404, 410) and error.geturl() == url:
            return
        raise
    if destination != url and destination in current_urls:
        content_signature(get(destination, page=True), destination)
        return
    raise RuntimeError(f"{url}: removed URL still resolves without a canonical replacement")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--before", default="")
    args = parser.parse_args()
    current = pages(Path("sitemap.xml").read_text())
    previous = {}
    if args.all or not args.before or set(args.before) == {"0"}:
        selected = dict(current)
    else:
        previous = pages(git("show", args.before + ":sitemap.xml"))
        changed = set(git("diff", "--name-only", args.before, "HEAD").splitlines())
        selected = {p: u for p, u in current.items() if p in changed or previous.get(p) != u}
        if KEY_PATH in changed:
            selected.update(current)
    current_urls = set(current.values())
    removed = set(previous.values()) - current_urls
    urls = sorted(set(selected.values()) | removed)
    print("IndexNow URL selection:", json.dumps(urls))
    if args.dry_run or not urls:
        return
    if Path(KEY_PATH).read_text().strip() != KEY:
        raise RuntimeError("Local IndexNow key mismatch")
    # Wait for Pages to publish this version, rather than notifying on an old deployment.
    expected = {u: Path(p).read_bytes() for p,u in selected.items() if p in current}
    for attempt in range(30):
        try:
            if get(BASE + "/" + KEY_PATH).decode().strip() != KEY:
                raise RuntimeError("Public key does not match")
            mismatches = []
            for u, content in expected.items():
                try:
                    if not deployed_matches(get(u, page=True), content, u):
                        mismatches.append(u)
                except Exception as error:
                    print(f"{u}: verification failed: {type(error).__name__}: {error}", flush=True)
                    mismatches.append(u)
            for u in sorted(removed):
                try:
                    verify_removed(u, current_urls)
                except Exception as error:
                    print(f"{u}: retirement verification failed: {type(error).__name__}: {error}", flush=True)
                    mismatches.append(u)
            if mismatches:
                raise RuntimeError("Public content not verified: " + ", ".join(mismatches))
            print(f"Verified {len(expected)} live, canonical, indexable pages", flush=True)
            break
        except Exception as error:
            print("Waiting for deployment:", str(error), flush=True)
            if attempt == 29:
                raise
            time.sleep(20)
    payload = {"host": HOST, "key": KEY, "keyLocation": BASE + "/" + KEY_PATH, "urlList": urls}
    req = Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    with urlopen(req, timeout=30) as response:
        if response.status not in (200, 202):
            raise RuntimeError("Unexpected IndexNow response " + str(response.status))
        print("IndexNow HTTP", response.status, "for", len(urls), "URLs; indexing is not guaranteed.")

if __name__ == "__main__":
    main()
