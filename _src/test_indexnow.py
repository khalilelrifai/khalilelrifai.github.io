"""Offline tests for strict deployment verification."""
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from indexnow import deployed_matches, verify_removed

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
    def test_cloudflare_analytics_beacon(self):
        body = '<h1>Battery boost</h1>'
        beacon = ('<script crossorigin="anonymous" data-cf-beacon="{}" '
                  'integrity="sha512-ZXhhbXBsZQ==" src="https://static.cloudflareinsights.com/'
                  'beacon.min.js/v123" type="module"></script>')
        self.assertTrue(deployed_matches(page(body + beacon), page(body), URL))
        self.assertFalse(deployed_matches(page(body + beacon.replace('static.cloudflareinsights.com',
                                                                     'example.com')), page(body), URL))

    def test_removed_url_requires_retirement(self):
        with patch('indexnow.urlopen', side_effect=HTTPError(URL, 410, 'Gone', None, None)):
            verify_removed(URL, set())
        with patch('indexnow.urlopen') as open_url:
            open_url.return_value.__enter__.return_value.geturl.return_value = URL
            with self.assertRaises(RuntimeError):
                verify_removed(URL, set())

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
