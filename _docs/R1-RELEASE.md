# R1 towing disclosure release

The approved production build omits R1 while `publication` in `_src/rates_publication.json` is null. Cloudflare automatically builds the dated noindex review page on non-main branches. For local review run `python _src/cloudflare_build.py --rates-preview`. Normal production builds keep all current sitemapped and generated pages unchanged.

For a separately approved release, reconfirm the certificate and all 65 MTO rows and verify the official operator address, contacts, invoice identity and schedule effective date. Add only the approved image of the issued detachable certificate panel. Populate the verified publication fields and release date. Regenerate to add the canonical disclosure URL and footer link to the public website. The operator business name registration and correspondence do not belong in the repository.

The quote cards provide conditional intake guidance. Internal price models and unapproved promotional amounts belong outside the repository build. When billed, applicable rates, permitted extras and customer consent depend on the actual regulated work.

Test with `python _src/test_towing_rates.py`, `python _src/validate.py`, `python _src/cloudflare_build.py`, `node _src/cloudflare-test.mjs` and `python _src/test_indexnow.py`. Review the generated diff and IndexNow selection before any later production release. Roll back a future release with a reviewed revert that restores the previous generated outputs and sitemap.
