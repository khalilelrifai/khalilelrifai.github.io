import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import towing_rates as rates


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
                "schedule_effective_on": "2026-11-01",
                "release_on": "2026-12-05",
            }
            record.write_text(json.dumps(config))
            with self.assertRaisesRegex(ValueError, "panel is missing"):
                rates.load(root)
            (root / "img").mkdir()
            (root / "img/ontario-tow-operator-certificate.png").touch()
            loaded, rate_groups = rates.load(root)
            document = rates.content(loaded, rate_groups, "", "", preview=False)
            self.assertIn("Synthetic test address", document)
            self.assertIn("fixture@example.invalid", document)
            self.assertNotIn("Review preview", document)


if __name__ == "__main__":
    unittest.main()
