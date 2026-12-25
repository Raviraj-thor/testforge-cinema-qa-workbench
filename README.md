# QA VALKARIE — Valkarei CRM QA Workbench

A QA portfolio for [Valkarei CRM](https://github.com/Raviraj-thor/Valkarei), a full-stack Salesforce-inspired CRM. QA VALKARIE organizes the production QA snapshot, test design, defect reports, regression results, and data-integrity evidence in a searchable browser-based workbench.

**Application under test:** [Live Valkarei CRM](https://valkarei-crm.onrender.com/)
**Tested revision:** [e2d2771](https://github.com/Raviraj-thor/Valkarei/tree/e2d2771c7567c39487f2e24aa19defde66e3d29d)
**Baseline date:** 25 December 2026 (IST)

## Features

- Overview with a dynamic execution breakdown and module coverage.
- 152 test cases: 87 live QA scenarios and 65 additional designed cases.
- Role, module, test type, status, and scope filters; search, pagination, and detailed test steps.
- Four defect records: three live findings and one intermittent isolated regression finding.
- Regression evidence (76/76 backend; 18/20 initial browser run; 20/20 unchanged rerun).
- Data-integrity verification: 70 original fictional records restored after approved QA cleanup.
- Export filtered cases as CSV or download the complete Excel workbook.
- Optional local retest mode stores separate results and notes in the current browser. The published baseline is not modified.

## Recorded QA summary

| Scope | Pass | Fail | Blocked | Not run | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live browser QA | 73 | 4 | 10 | 0 | 87 |
| Additional designed cases | 0 | 0 | 0 | 65 | 65 |
| **Total** | **73** | **4** | **10** | **65** | **152** |

Executed pass rate: 73 / (73 + 4) = **94.8%**. Blocked and not-run cases are excluded from the pass rate. Final isolated regression passed 96 distinct cases after an unchanged rerun; initial timeouts are recorded rather than hidden.

## Run locally

Open `index.html` in a current browser, or serve the directory with a static HTTP server. The legacy `testforge-qa-toolkit.html` entry point opens the same workbench. No account, installation, payment, database or API key is required. GitHub Pages can serve the site from `main` and the repository root.

## Evidence and downloads

- [Excel QA workbook](evidence/Valkarei_CRM_QA_Workbook.xlsx)
- [Test-case CSV](evidence/test-cases.csv)
- [Defects CSV](evidence/defects.csv)
- [QA execution report](testforge-e2e-test-run-report.md)
- [Functional walkthrough and portfolio guide](testforge-portfolio-guide.md)
- [Machine-readable dataset](data/qa-data.json)

## Safe usage

This is a **static QA evidence workbench**, not a credential-protected test management server or automatic execution engine. The linked live CRM has separate Admin and Viewer authentication. Do not enter real credentials or personal records into QA VALKARIE. Local retest mode is not server authentication and does not update the CRM, repository, or other browsers. All test data is fictional. Destructive and automated test scenarios belong in a dedicated isolated environment. The baseline is a dated QA snapshot, not a claim of current uptime or defect closure.

Valkarei CRM is an independent Salesforce-inspired portfolio project, not affiliated with Salesforce.
