# ABR dispatch pilot
The dashboard runs on the dispatch computer and listens only on 127.0.0.1.
Use an approved OS account and restrict its private state directory to that account.
Run Python 3.11 or later with IANA time-zone data available. On Windows, install the
standard Python tzdata package if America/Toronto is unavailable. Use a private
Windows user folder with access restricted to that operator. On POSIX the app
checks directory mode 700 and database mode 600.

Extract the starter ZIP into a dedicated folder. Open a terminal in that
folder and run `python server.py --config pilot-settings.json` (or use the
Windows `py` launcher in place of `python`). Open
`http://127.0.0.1:8765/`, enter user `dispatch` and the unique password
entered privately at startup. A strong password is required for every request.
Terminate the process and close the browser session after use on shared systems.
Keep the database, model settings and backups outside the Git checkout.
For a backup, stop the local app first and copy the SQLite file into
owner-approved encrypted storage. Do not expose this service by forwarding a
port or proxying it. It is not a public website route.

The settings JSON has `models` entries for all three service slugs. Each entry
contains integer cents for `ceiling`, `expected` and `high`. Populate actual prior
jobs through the dashboard, leaving the Pilot checkbox clear. The supplied
private settings start with `periods: []`. After owner approval, configure
non-overlapping windows using `{"id":"P1","start":"YYYY-MM-DD","end":"YYYY-MM-DD",
"excluded_dates":[]}` entries and restart. Confirm all Ontario holiday and
operational exclusions before the window opens. Each window is at most 14
inclusive calendar days. Preserve historical periods in configuration.

Record verified enquiries once, update the same opaque reference through quote
acceptance and completion, and record costs from receipts or approved allocations.
The quote and collection fields are customer CAD totals. Receipt tax is the
documented tax collected, not an assumption based on a rate. Unknown receipt tax
leaves contribution pending. Enter vehicle allocation excluding fuel, and use
Other for directly attributable dispatch/admin costs not already included in labour.

Website counts are separate UTC calendar-day aggregates. Transfer pricing
pageviews from Cloudflare Web Analytics and click totals from the existing
contact interaction store only if observed. Save the full daily snapshot once.
The dashboard does not send tracking or job requests to Cloudflare. It never
maps an IP, telephone click or SMS click to a customer or a job.

An Owner review flag prompts dispatch to pause the affected offer and inform the
owner. The dashboard never changes the website or customer pricing. Review flags
before each offer dispatch. If a remote dashboard is needed later, require a
separately approved identity-protected deployment and storage location.
