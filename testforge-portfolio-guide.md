# TestForge — Cinema Booking QA Workbench

TestForge is a lightweight browser based QA planning and defect tracking tool, preloaded with a demo cinema ticket booking scenario. It runs locally as a single HTML file and saves workspace edits in browser local storage.

## Run it

Open `testforge-qa-toolkit.html` in a current browser. No install or server is needed. Choose Admin or Viewer at the login screen. The **Cinema product** page is FilmLane Cinemas, a fictional movie booking mockup with sample Noida cinemas, showtimes, seat selection, contact details, and simulated UPI/card payment outcomes. It gives context for the end-to-end QA cases in the same portal. No real payment is taken.

Admin demo login: `ravirajakky@testforge.com` / `forge@tesr123`. Viewer mode requires a name and valid-format email; mobile is optional and, if entered, must be a 10-digit Indian mobile beginning 6–9. Viewers can add new test cases and bug reports. Edit, delete, and execution-status changes remain admin-only and show an admin-only message to viewers. Admins can open Viewer activity to review viewer logins and submissions recorded in that same browser profile; this local HTML file does not sync activity across devices or verify email ownership with OTP.

The app opens on the Cinema product after login. The sidebar separates the cinema mockup from a collapsible QA Workspace containing Overview, Test cases, and Bug reports. Overview shows a live color-coded extruded pie chart for Pass, Fail, Not run, and Blocked; it responds to slice hover/focus and is available to Admin and Viewer. The suite contains 116 cases covering the viewer/login-to-booking journey, validation boundaries, seat availability, payment, accessibility, and QA workspace workflows. Seeded statuses are 24 Pass, 4 Fail, and 88 Not run. BUG-004 (name accepts numeric, symbol-only, or mixed digit values) and BUG-005 (mobile accepts a number starting outside 6–9) remain open intentionally per request; see TC-093/094 and TC-104/105. The user asked that these two validations not be fixed. BUG-006 through BUG-013 were reproduced, fixed, and regression checked; their linked cases are TC-097 through TC-103 and TC-106. The three QA repro lab checkboxes simulate practice bugs BUG-001 through BUG-003. These are fictional FilmLane examples, not real BookMyShow or District findings.

The broad booking journey (movie, cinema and showtime, seat selection, checkout) follows common public booking flow descriptions. Movie poster references were supplied by you. FilmLane venues, Noida showtimes, prices, and seat states are fictional examples, not copied live inventory from BookMyShow or District.

Viewers can add records; admins can edit, delete, and update execution status. **Viewer activity** is admin-only and records viewer logins and submissions within the current browser. **Export JSON** downloads a portable copy of the workspace.

## What it demonstrates

- Translating cinema booking requirements into repeatable tests with preconditions, data, steps, expected result, and priority
- Capturing reproducible defect reports with environment, severity, expected and actual results, and evidence notes
- Tracking test execution and issue resolution
- Filtering records, viewing workspace metrics, saving locally, and exporting structured JSON
- Building a responsive single page interface with plain HTML, CSS, and JavaScript

## Resume wording

**TestForge — Cinema Booking QA Workbench** | Personal project

- Built a browser based QA workbench around a fictional cinema product, covering viewer entry, movie discovery, showtime selection, seat selection, contact details, and simulated payment.
- Added structured test case and defect forms, execution status workflows, severity and priority labels, searchable tables, and dashboard metrics.
- Added three repeatable demo defect switches with matching bug reports so a viewer can reproduce the reported behavior.
- Implemented local browser persistence and JSON export using vanilla JavaScript, HTML, and CSS.

The login and role gate are a front-end demonstration only. Credentials are included in the page source, and browser-side controls can be bypassed. Do not use this prototype to protect real data or describe its login as secure authentication. Real authentication and email OTP require a backend and email delivery provider.

Describe the sample scenarios as portfolio test design examples. Only describe a defect as a real finding if you reproduced it in a real system and recorded that evidence yourself.

## Current scope

This is a local portfolio tool, not a multi user service. Workspace data stays in that browser profile; clearing browser site data can remove it, so export backups when needed. The JSON export is the supported backup format.
