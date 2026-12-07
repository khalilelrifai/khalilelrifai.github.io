import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import towing_rates as rates
import commercial_offers as commercial


ROOT = Path(__file__).resolve().parents[1]


class RatesReleaseTests(unittest.TestCase):
    def test_preview_keeps_regulatory_table_separate_from_quotes(self):
        config, groups = rates.load(ROOT)
        document = rates.content(config, groups, "", "", preview=True)
        pricing = document.split('id="commercial-quotes"', 1)[1].split('id="ontario-maximums"', 1)[0]
        self.assertEqual(document.count("<tr><th scope=\"row\">"), 65)
        self.assertEqual(pricing.count("Request a quote"), 8)
        self.assertNotIn("$", pricing)
        self.assertIn("Review preview", document)
        self.assertNotIn("ontario-tow-operator-certificate.png", document)
        self.assertIn("30.00%", document)
        self.assertIn("0.00%", document)

    def test_cloudflare_main_and_ambiguous_branch_cannot_enable_preview(self):
        for environment in ({"CF_PAGES": "1"}, {"CF_PAGES": "1", "CF_PAGES_BRANCH": "main"}):
            with patch.dict(os.environ, environment, clear=True):
                self.assertFalse(rates.preview_requested(False))
                with self.assertRaises(ValueError):
                    rates.preview_requested(True)
        with patch.dict(os.environ, {"CF_PAGES": "1", "CF_PAGES_BRANCH": "feature"}, clear=True):
            self.assertTrue(rates.preview_requested(False))

    def test_release_requires_verified_fields_and_a_certificate_asset(self):
        config, groups = rates.load(ROOT)
        config = copy.deepcopy(config)
        config["observed_on"] = "2026-12-05"
        config["certificate_expiry"] = "2027-09-29"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "_src").mkdir()
            (root / "_src/towing_maximum_rates.json").write_text(json.dumps(groups))
            record = root / "_src/rates_publication.json"
            config["publication"] = {}
            record.write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, "approved R1"):
                rates.load(root)
            config["publication"] = {
                "business_address": "Synthetic test address",
                "telephone": "+12025550123",
                "email": "fixture@example.invalid",
                "certificate_asset": "/img/ontario-tow-operator-certificate.png",
                "certificate_sha256": hashlib.sha256(b"fixture").hexdigest(),
                "release_on": "2026-12-05",
            }
            record.write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, "panel is missing"):
                rates.load(root)
            (root / "img").mkdir()
            asset = root / "img/ontario-tow-operator-certificate.png"
            asset.write_bytes(b"wrong attachment")
            with self.assertRaisesRegex(ValueError, "differ from the approved asset"):
                rates.load(root)
            asset.write_bytes(b"fixture")
            loaded, rate_groups = rates.load(root)
            document = rates.content(loaded, rate_groups, "", "", preview=False)
            self.assertIn("Synthetic test address", document)
            self.assertIn("fixture@example.invalid", document)
            self.assertNotIn("Review preview", document)
            self.assertIn("Ontario record checked", document)
            self.assertNotIn("Schedule effective", document)
            preview = rates.content(loaded, rate_groups, "", "", preview=True)
            self.assertNotIn("fixture@example.invalid", preview)
            self.assertNotIn("ontario-tow-operator-certificate.png", preview)
            config["publication"]["schedule_effective_on"] = "2026-11-01"
            record.write_text(json.dumps(config))
            document = rates.content(*rates.load(root), "", "", preview=False)
            self.assertIn('Schedule effective <time datetime="2026-11-01">', document)

    def test_empty_offers_and_hosted_preview_do_not_render_prices(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "_src").mkdir()
            config = root / commercial.CONFIG
            config.write_text(json.dumps({"release_on": None, "offers": []}))
            self.assertEqual(commercial.load(root, preview=False), {})
            offer = {"service": "battery-boost", "price_cents": 1234}
            pending = {"publication_enabled": False, "release_on": "2026-12-05", "offers": [offer]}
            config.write_text(json.dumps(pending))
            self.assertEqual(commercial.load(root, preview=False), {})
            config.write_text(json.dumps(dict(pending, publication_enabled=True)))
            self.assertEqual(commercial.load(root, preview=True), {})
            with self.assertRaisesRegex(ValueError, "owner-confirmed tax treatment"):
                commercial.load(root, preview=False)
            enabled = dict(pending, publication_enabled=True)
            for treatment, label in [
                ("hst-extra", "With 13% Ontario HST: $13.94 CAD."),
                ("hst-included", "Price includes Ontario HST."),
                ("no-hst", "No HST charged."),
            ]:
                registered = treatment != "no-hst"
                tax = {"treatment": treatment, "owner_confirmed_on": "2026-12-04",
                       "owner_authorized": True, "status": "registered" if registered else "not-registered-not-required",
                       "rate_bps": 1300 if registered else 0, "effective_on": "2026-12-01" if registered else None}
                config.write_text(json.dumps(dict(enabled, tax=tax)))
                approved = commercial.load(root, preview=False)
                document = commercial.content(approved, "", "", rates.PATH)
                self.assertIn("$12.34", document)
                self.assertIn(label, document)
                self.assertIn("One standard jump-start attempt", document)
                self.assertIn("Mississauga pickups only", document)
                self.assertIn("Dispatch is available 24/7", document)
            config.write_text(json.dumps(dict(enabled, tax=dict(tax, owner_authorized=False))))
            with self.assertRaisesRegex(ValueError, "explicit owner authorization"):
                commercial.load(root, preview=False)
            config.write_text(json.dumps(dict(enabled, tax=dict(tax, rate_bps="0"))))
            with self.assertRaisesRegex(ValueError, "confirmed tax rate"):
                commercial.load(root, preview=False)
            config.write_text(json.dumps(dict(enabled, tax=dict(tax, owner_confirmed_on=None))))
            with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
                commercial.load(root, preview=False)
            config.write_text(json.dumps(dict(enabled, tax=dict(tax, owner_confirmed_on="2026-12-06"))))
            with self.assertRaisesRegex(ValueError, "on or before"):
                commercial.load(root, preview=False)
            config.write_text(json.dumps(dict(enabled, tax=dict(
                tax, treatment="hst-extra", status="registered", rate_bps=1300, effective_on="2026-12-06"
            ))))
            with self.assertRaisesRegex(ValueError, "effective date"):
                commercial.load(root, preview=False)
            config.write_text(json.dumps(dict(enabled, tax=tax, offers=[dict(offer, service="basic-tow")])))
            with self.assertRaisesRegex(ValueError, "Invalid or duplicate"):
                commercial.load(root, preview=False)


if __name__ == "__main__":
    unittest.main()
