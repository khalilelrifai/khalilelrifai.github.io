# Contact and dispatch measurement

Cloudflare Web Analytics stays in place for traffic. The contact collector is first-party and sends only a random per-click UUID, the action, the canonical path and the button placement. It sends no credentials and limits the browser referrer to the site origin. Actual call and SMS links keep their normal behavior when the collector is unavailable. Preview deployments do not collect events.

The production Worker uses dedicated `abr_contact_interactions` and `abr_contact_budget` tables in the existing D1 binding. The review table and review API are independent. The collector retains the UTC day and accepted payload only. Replayed IDs are ignored, and the daily cap is 300 interactions. Outdated data is pruned on collection days after the 120-day cutoff.

Run this from the authorized D1 dashboard to export aggregates. Treat any date reaching 300 as capped. Convert comparisons to equivalent reporting days and allow for Toronto and Google reporting timezone boundaries.

```sql
SELECT day, action, path, placement, COUNT(*) AS interactions
FROM abr_contact_interactions
WHERE day >= '2026-12-06'
GROUP BY day, action, path, placement
ORDER BY day, action, path, placement;
```

Website clicks indicate contact intent. FormSubmit's redirect and the thank-you page cannot confirm inbox delivery. Count `form_success` once when the dispatch inbox confirms receipt. Count one `qualified_enquiry` for a genuine request in an eligible service area. Count `completed_job` once after dispatch closes the job as completed. Record daily totals by broad market and, when known, by source. Keep values blank while they are unavailable.

Suggested reporting columns: `date, market, source, service, form_success, qualified_enquiry, completed_job`. Use one row per combination. Use `unknown` for missing attribution and avoid customer identities, phone numbers, addresses and notes. Never sum website clicks and dispatch enquiries into one number.

Before publishing changes, run the Cloudflare and browser tests. On production, HTTP HEAD to `/api/contact-interaction` checks the binding and schema without creating a conversion. Cloudflare development builds omit collection behavior on preview hosts. Roll back the code if a regression occurs and retain authorized historic reporting separately from the release.
