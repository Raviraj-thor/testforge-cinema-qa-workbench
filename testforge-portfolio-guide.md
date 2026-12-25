# Valkarei CRM workflow and QA portfolio guide

## Product flow

1. Authenticate as the provisioned Admin or Viewer. The hosted demo intentionally requires passwords for both; Editor is local-only.
2. Workspace Home shows counts and grouped pipeline metrics. Search and filters query real persisted fictional records.
3. Admin creates a lead, qualifies it, then converts it. Conversion creates or links an account and contact, optionally an opportunity, and reflects links on the lead and related-record lists.
4. Opportunity amount and probability calculate expected revenue. Home metrics recalculate after records change.
5. Object Manager supports custom object and field definitions. Relationships link parent and child records. Page Layouts affect rendered forms and details.
6. Lightning App Builder publishes versioned pages. Flow Builder configures record/manual/scheduled/screen workflows. Reports and dashboards query, group and aggregate visible records subject to permissions and audience.
7. Viewer can read allowed records and reports, without CRM writes or administrative routes. Audit Logs record approved events.

The production baseline contained seeded Demo Engagements but no saved reports/dashboards, published custom builder pages or active flows during QA. Some live metadata persistence or activation tests were intentionally blocked; isolated regression covered broader behavior. Calendar, Campaigns, Cases and Form Builder remain planned.

## QA VALKARIE walkthrough

1. Open the Overview and compare live and designed scope. Pass rate uses only executed cases.
2. Open Test cases, choose Viewer or Admin, and apply status or module filters. Search for a case ID.
3. Open a case for preconditions, test steps, expected result, actual result, status and linked defect.
4. Open Bug reports to review severity, priority, reproduction, impact and recommended remediation.
5. Compare isolated regression initial and final results. Confirm cleanup in Data integrity.
6. Download the Excel report or a filtered CSV. Optional local retest mode records new outcomes separately from the immutable baseline.
7. Open the separate live CRM link to explore its interface; sign in privately with an authorized assigned role. Do not share passwords or other sensitive data.

## Portfolio scope

The workbench is a companion QA artifact for Valkarei CRM, rather than a second CRM implementation. It does not send automated requests to the live application, synchronize retests across devices, or enforce authenticated access. Its static browser-only mode makes the evidence available without a subscription. Historical results are explicitly distinguished from future test designs.

Source: [Valkarei CRM repository](https://github.com/Raviraj-thor/Valkarei), tested revision e2d2771. See `README.md`, `testforge-e2e-test-run-report.md` and the evidence workbook.
