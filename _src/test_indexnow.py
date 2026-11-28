"""Offline tests for strict deployment verification."""
import unittest
from indexnow import deployed_matches

URL = "https://abrprotowing.com/services/battery-boost.html"
def page(body, extra=""):
    return (f'<!doctype html><html><head><link rel="canonical" href="{URL}">{extra}</head>'
            f'<body>{body}</body></html>').encode()

class DeploymentVerification(unittest.TestCase):
    def test_exact_and_whitespace(self):
        a = page('<h1>Battery boost</h1><a href="/contact.html">Contact us</a>')
        self.assertTrue(deployed_matches(a, a, URL))
        self.assertTrue(deployed_matches(page('<h1>Battery   boost</h1>\r\n<a href="/contact.html">Contact us</a>'), a, URL))
    def test_key_removal(self):
        self.assertTrue(deployed_matches(page('<div class="live-reviews"></div>'), page('<div class="live-reviews" data-key="test"></div>'), URL))
    def test_email_protection(self):
        email = "info@example.com"
        key = 0x32
        encoded = bytes([key] + [v ^ key for v in email.encode()]).hex()
        expected = page(f'<a href="mailto:{email}">{email}</a>')
        actual = page(f'<a href="/cdn-cgi/l/email-protection#{encoded}"><span class="__cf_email__" data-cfemail="{encoded}">[email&#160;protected]</span></a><script data-cfasync="false" src="/cdn-cgi/scripts/abc123/cloudflare-static/email-decode.min.js"></script>')
        self.assertTrue(deployed_matches(actual, expected, URL))
    def test_stale_or_wrong_content(self):
        a = page('<h1>Battery boost</h1><a href="/contact.html">Contact us</a>')
        self.assertFalse(deployed_matches(page('<h1>Old towing</h1><a href="/contact.html">Contact us</a>'), a, URL))
        self.assertFalse(deployed_matches(page('<h1>Battery boost</h1><a href="/wrong.html">Contact us</a>'), a, URL))
    def test_noindex_and_wrong_canonical(self):
        a = page('<h1>Battery boost</h1>')
        with self.assertRaises(ValueError):
            deployed_matches(page('<h1>Battery boost</h1>', '<meta name="robots" content="noindex">'), a, URL)
        with self.assertRaises(ValueError):
            deployed_matches(a.replace(URL.encode(), b'https://example.com/'), a, URL)

if __name__ == "__main__":
    unittest.main()
