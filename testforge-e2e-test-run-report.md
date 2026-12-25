# Valkarei CRM production QA execution report

**Date:** 25 December 2026, IST
**Revision:** e2d2771
**Scope:** actual production browser QA and independent isolated automated verification. No source fixes or redeployment followed the QA run.

## Live execution results

| Test area | Pass | Fail | Blocked | Total |
| --- | ---: | ---: | ---: | ---: |
| Authentication | 12 | 1 | 0 | 13 |
| Core CRM | 21 | 0 | 3 | 24 |
| Data integrity | 4 | 0 | 0 | 4 |
| Advanced modules | 11 | 1 | 6 | 18 |
| Permissions | 16 | 1 | 1 | 18 |
| UI/UX and live regression | 9 | 1 | 0 | 10 |
| **Total** | **73** | **4** | **10** | **87** |

77 scenarios executed, 10 blocked. 65 additional test designs are not executed. The [test-case CSV](evidence/test-cases.csv) and [workbook](evidence/Valkarei_CRM_QA_Workbook.xlsx) contain the case IDs, scenarios, preconditions, steps, expected and actual results, statuses, priorities and defects.

## Findings

- **VK-001 – Major / P1:** intermittent login and linked-record request timeouts after an idle interval; later warm retry recovered. Cause not conclusively established.
- **VK-002 – Minor / P2:** unnamed report preview shows raw technical schema validation. Named preview succeeded.
- **VK-003 – Minor / P2:** hosted password-based Viewer account shows misleading promotion/deactivation controls; source guard rejects non-DEMO mutation, no permission change attempted.
- **VK-R01 – Major / P1 regression reliability:** initial two browser setup timeouts on dashboard readiness, both passed on the unchanged rerun. No feature-body failure demonstrated.

See [Defect log](evidence/defects.csv) for detailed reproduction and remediation recommendations. All findings are historical; no fix is claimed.

## Isolated regression

Backend 76/76; browser first run 18/20, unchanged rerun 20/20. Unique final result 96/96. 116 executions across backend and both browser runs: 114 passed, 2 failed. Prisma validation, TypeScript, ESLint, production build, builder restart, flow restart, analytics restart, release rehearsal and hosted-mode checks passed in isolated clusters.

## Data integrity and safety

Original counts 25 leads, 10 accounts, 20 contacts, 12 opportunities and 3 custom Demo Engagements (70 total). During QA counts increased to 74, then returned to 70 after four specifically approved QA records were deleted. Pipeline open value returned to USD 198,750 and closed won value stayed USD 18,750. No existing records or local/hosted database configuration were changed.

Screenshots were captured during testing but separately exportable image files were not available. Exact browser observations and reproduction steps are retained. Do not infer screenshots or evidence that is not present.

## Release verdict

Conditional portfolio readiness: review the P1 intermittent request timeout before broader recruiter use; prioritize user-friendly validation and clear hosted role controls. Retest after any approved changes. Preserve secure authentication, strict database TLS, and isolated regression practices.
