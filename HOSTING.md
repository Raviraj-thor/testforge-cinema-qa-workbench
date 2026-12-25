# Secure QA VALKARIE hosting

## Isolate the QA service

- Keep the Valkarei CRM repository, Render service, Neon project, database and credentials unchanged.
- Create a separate Neon Free project (Singapore), dedicated database `qa_valkarie`, restricted login role `qa_valkarie_owner` without superuser/role creation/database creation privileges. The role needs ownership of the new QA database and its schema for creating two QA tables (workspace and sessions). Never use the original CRM connection string.
- For the dedicated QA role, initialize a password securely; enter the connection string privately in Render. Use `sslmode=verify-full` (not just require), optional `channel_binding=require`, and the exact Neon host. The server rejects other database names, roles, hosts, query parameters, or TLS modes. Certificate trust comes from the bundled certifi CA store.
- Create a separate Render Hobby workspace (no monthly fee), then a Free Web Service from QA-VALKARIE, region Singapore, Python runtime. This keeps its monthly free hours separate from the CRM workspace. No paid plan, payment card, or subscription. Render's 750 free instance hours are shared among free services in the same workspace; do not run uptime pingers. Stop if payment information is requested.

## Commands and environment

Build: `pip install -r requirements.txt`

Start: `python qa_server.py`

Health check: `/health`

Set environment variables privately:
- `APP_ORIGIN`: exact HTTPS service origin, without a trailing slash.
- `QA_ADMIN_EMAIL`: desired Admin login identifier.
- `QA_ADMIN_PASSWORD`: unique, strong Admin password, private to the owner. Never commit it or reveal it in logs or public code.
- `DATABASE_URL`: the dedicated QA database connection URI described above.
- `NEON_HOST`: exact host portion of the same URI.
- Render supplies `PORT`. Never set `QA_LOCAL_TEST` or test DB variables on the hosted service.

The app starts with the immutable QA records in the repository and initializes the workspace only once. Later starts preserve edits and sessions. Admin login uses a scrypt password hash, rate limits, an eight-hour secure HttpOnly SameSite session cookie and server-side role/origin verification. Viewer names are stored only for active sessions; email/mobile are validated and not retained. Viewer entry is convenience access, not verified identity. Public GitHub historical evidence is intentionally public; never enter real personal or confidential test data.

## Verification before publishing

Test public HTTPS, Admin login privately, Viewer validation, Viewer write refusal on UI and direct API, CRUD using dedicated test records only, CSV and XLSX import, failed-case auto linking, refresh, service restart, logout, workbook download, source/CRM links, and mobile navigation. Verify the original baseline remains at 152 cases and four findings; remove only temporary workspace records. The existing GitHub Pages entry redirects to the verified hosted URL (no secrets in the redirect). Top and sidebar external links use same-tab navigation for compatibility with embedded browsers.
