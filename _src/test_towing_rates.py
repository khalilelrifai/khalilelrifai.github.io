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
            scope = {"owner_verified": True, "area": "Mississauga pickups only.",
                     "availability": "Weekdays during published offer hours.",
                     "included_travel": "No extra dispatch or mileage fee for qualifying jobs."}
            enabled = dict(pending, publication_enabled=True, offer_scope=scope)
            for treatment, label in [
                ("hst-extra", "Prices exclude 13% HST."),
                ("no-hst", "No HST charged."),
            ]:
                registered = treatment != "no-hst"
                tax = {"treatment": treatment, "owner_confirmed_on": "2026-12-04",
                       "owner_authorized": True, "status": "registered" if registered else "not-registered-not-required",
                       "rate_bps": 1300 if registered else 0, "effective_on": "2026-12-01" if registered else None}
                config.write_text(json.dumps(dict(enabled, tax=tax)))
                approved = commercial.load(root, preview=False)
                document = commercial.content(approved, "", "", rates.PATH)
                self.assertIn('Starting from <strong>$12.34</strong> CAD', document)
                self.assertIn(label, document)
                self.assertIn("One standard jump-start attempt", document)
                self.assertIn("Mississauga pickups only", document)
                self.assertIn("Dispatch is available 24/7", document)
                self.assertIn("No extra dispatch or mileage fee", document)
                self.assertIn("get your approval before dispatch", document)
                self.assertIn("before doing any additional work", document)
            config.write_text(json.dumps(dict(enabled, tax=dict(
                tax, treatment="hst-included", status="registered", rate_bps=1300, effective_on="2026-12-01"
            ))))
            with self.assertRaisesRegex(ValueError, "owner-confirmed tax treatment"):
                commercial.load(root, preview=False)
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
            config.write_text(json.dumps(dict(enabled, tax=tax, offer_scope=dict(scope, owner_verified=False))))
            with self.assertRaisesRegex(ValueError, "verified geography"):
                commercial.load(root, preview=False)

    def test_every_priced_service_is_a_starting_price_with_one_catalogue_entry(self):
        config = {
            "publication_enabled": True, "release_on": "2026-12-14",
            "tax": {"owner_confirmed_on": "2026-12-14", "owner_authorized": True,
                    "status": "registered", "treatment": "hst-extra",
                    "effective_on": "2026-12-14", "rate_bps": 1300},
            "offer_scope": {"owner_verified": True, "area": "Example area.",
                            "availability": "Test hours.", "included_travel": "Travel included."},
        }
        tow = {"service": "local-towing", "price_cents": 12345,
               "included_loaded_km": 7, "basic_tow_verified": True}
        fuel = {"service": "fuel-delivery", "price_cents": 3456, "fuel_at_cost": True}
        standard = [{"service": key, "price_cents": 1234} for key in commercial.SERVICES]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "_src").mkdir()
            path = root / commercial.CONFIG
            for invalid in [
                [dict(tow, included_loaded_km=0)], [dict(tow, included_loaded_km=True)],
                [dict(tow, basic_tow_verified=False)], [dict(fuel, fuel_at_cost=False)],
                [dict(standard[0], service="flatbed-towing")], [dict(standard[0], price_cents=0)],
                [dict(standard[0], price_cents=True)], [fuel, fuel],
            ]:
                with self.subTest(invalid=invalid):
                    path.write_text(json.dumps(dict(config, offers=invalid)))
                    with self.assertRaises(ValueError):
                        commercial.load(root, preview=False)
            towing = [dict(tow, service=key) for key in commercial.TOW_TERMS]
            for batch in ([tow], [fuel], standard[:2], [*standard, *towing, fuel]):
                path.write_text(json.dumps(dict(config, offers=batch)))
                self.assertEqual(commercial.load(root, preview=True), {})
                active = commercial.load(root, preview=False)
                body = commercial.content(active, "", "", rates.PATH)
                self.assertEqual(body.count('class="commercial-amount">Starting from <strong>$'), len(batch))
                self.assertEqual(body.split('<ul class="quotes">', 1)[1].split("</ul>", 1)[0].count("<li id="), 17 - len(batch))
                self.assertEqual(body.count("Every job is priced by quote."), 1)
                self.assertEqual(body.count("Prices exclude 13% HST."), 1)
                for key, offer in active.items():
                    for catalogue in (True, False):
                        card = commercial.card(key, offer, catalogue=catalogue)
                        self.assertIn("Starting from <strong>", card)
                        if key in commercial.TOW_TERMS:
                            self.assertIn("7 km of towing from pickup to drop-off", card)
                            self.assertIn("Travel to pickup included", card)
                            self.assertIn("Longer trips", card)
                            self.assertIn("Example area.", card)
                            continue
                        for condition in ("Example area.", "Test hours.", "Travel included."):
                            self.assertIn(condition, card)
                items = commercial.catalogue_schema("https://example.com", active)["itemListElement"]
                self.assertEqual(len(items), 17)
                self.assertEqual(len({item["url"] for item in items}), 17)
                for item in items:
                    self.assertEqual(body.count(f'id="{item["url"].split("#")[1]}"'), 1)
                if fuel in batch:
                    self.assertIn("Fuel delivery fee", body)
                    self.assertIn("+ fuel at cost", body)
                if tow in batch:
                    self.assertIn("up to 7 km of towing", body)
                conditional = {"treatment": "if-applicable", "owner_confirmed_on": "2026-12-14", "owner_authorized": True}
                path.write_text(json.dumps(dict(config, tax=conditional, offers=batch)))
                neutral = commercial.content(commercial.load(root, False), "", "", rates.PATH)
                self.assertEqual(neutral.count("Applicable taxes are extra."), 1)
                self.assertNotIn("HST", neutral)
                path.write_text(json.dumps(dict(config, tax=dict(conditional, rate_bps=1300), offers=batch)))
                with self.assertRaisesRegex(ValueError, "must not assert"):
                    commercial.load(root, False)

    def test_catalogue_can_publish_without_numeric_offers(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "_src").mkdir()
            (root / commercial.CONFIG).write_text(json.dumps({
                "catalogue_release_on": "2026-12-07", "publication_enabled": False,
                "offers": [], "release_on": None, "tax": None,
            }))
            self.assertEqual(commercial.catalogue_release(root, False), "2026-12-07")
            self.assertIsNone(commercial.catalogue_release(root, True))
            offers = commercial.load(root, False)
            body = commercial.content(offers, "", "", rates.PATH)
            self.assertFalse(offers)
            self.assertNotIn('class="commercial-amount"', body)
            self.assertIn('id="local-towing"', body)
            self.assertIn(rates.PATH, body)
            items = commercial.catalogue_schema("https://example.com", offers)["itemListElement"]
            self.assertEqual(len(items), 17)
            self.assertEqual(len({item["url"] for item in items}), 17)
            for item in items:
                self.assertIn(f'id="{item["url"].split("#")[1]}"', body)


if __name__ == "__main__":
    unittest.main()
