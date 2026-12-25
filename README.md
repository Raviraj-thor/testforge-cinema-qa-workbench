# QA VALKARIE | CRM QA Workbench

A role-based QA portfolio for the [Valkarei CRM](https://github.com/Raviraj-thor/Valkarei), a Salesforce-inspired CRM. The production QA snapshot includes 152 designed cases: 87 live scenarios (73 passed, 4 failed, 10 blocked) and 65 additional planned cases. It also records three live findings and one regression reliability observation, with 96/96 distinct isolated regression checks passed on the final run.

**Live secure QA workbench:** [Open QA VALKARIE](https://qa-valkarie.onrender.com/)

The original [GitHub Pages entry](https://raviraj-thor.github.io/QA-VALKARIE/) redirects to this authenticated service.

## Workbench capabilities

- Separate Admin sign in and Viewer entry; Viewer requires name and valid-format email, with optional mobile. Viewer email and mobile are validated but not retained.
- Admin creates, edits and deletes test cases and defect reports, and imports test cases. Failed cases create a linked defect atomically without duplicates on subsequent saves.
- Viewer can browse, search, filter, export and open all QA record fields; writes are refused on the server and the forms explain the access restriction.
- XLSX and UTF-8 CSV imports (up to 5 MB and 500 test cases), including workbooks with header rows below a title and multiple test-case sheets. Invalid rows reject the whole batch. Imported rows receive separate workspace IDs.
- Editable workspace and immutable dated QA baseline remain distinct. The original CRM and its actual records are not changed.
- Session persistence, logout and server-side access restrictions. Public historical evidence in this repository is intentionally shareable; newly managed workspace records are stored separately in the QA database.

## Evidence

- [Original application](https://valkarei-crm.onrender.com/)
- [Tested CRM revision](https://github.com/Raviraj-thor/Valkarei/tree/e2d2771c7567c39487f2e24aa19defde66e3d29d)
- [QA execution report](testforge-e2e-test-run-report.md)
- [Functional walkthrough and portfolio guide](testforge-portfolio-guide.md)
- [Excel QA workbook](evidence/Valkarei_CRM_QA_Workbook.xlsx)
- [Original test cases CSV](evidence/test-cases.csv)
- [Original defects CSV](evidence/defects.csv)

## Run and deploy

The secure application requires a Python web server; GitHub Pages alone cannot authenticate Admin or persist shared edits. Consult [hosting instructions](HOSTING.md) for a separate Free Render service and independent Neon database. Do not point the QA workbench at any CRM database. Use private environment variables, strict TLS, and only fictional test data.

For isolated tests: install the pinned dependencies into a separate virtual environment and run `python test_qa.py`. The suite uses newly created temporary QA SQLite databases and randomized test credentials. No external database is required. For actual browser verification, install Playwright in a separate Node workspace, set QA_PYTHON to the Python executable containing the pinned dependencies and PLAYWRIGHT_MODULE to the Playwright module path, then run node tests/browser-e2e.cjs. An available Chromium installation can be selected with QA_BROWSER_PATH.

Valkarei CRM is an independent Salesforce-inspired portfolio project, not affiliated with Salesforce.
