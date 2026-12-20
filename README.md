# TestForge — Cinema Booking QA Workbench

A portfolio QA project built around FilmLane Cinemas, a fictional movie-booking demo. It includes a browser-based cinema flow and a QA workspace with test cases and reproducible sample bug reports.

## Run locally

1. Download or clone this repository.
2. Open `testforge-qa-toolkit.html` in a current browser.
3. Choose Viewer to browse and add test cases or bug reports, or Admin to edit/delete records, update execution status, and view viewer activity recorded in this browser.

Movie venues, showtimes, seats, and prices are fictional. Payment is simulated; no real payment is taken. Viewer activity does not sync across devices. The login is a front-end prototype, not secure authentication. Do not reuse its demo password for any real account.

## What the project demonstrates

- End-to-end test design for login, movie discovery, showtime selection, seat selection, checkout, and demo payment
- Positive, negative, and boundary validation scenarios
- Booking and seat persistence checks
- A live, color-coded 3D-style test execution chart for Pass, Fail, Not run, and Blocked cases, visible to both admin and viewer
- Separate Cinema product navigation and a QA Workspace module with Overview, Test cases, and Bug reports
- Reproducible bug reports with steps, expected and actual results, severity, and visible edit/delete controls with admin-only enforcement
- Viewer submissions and login activity for admins (same-browser local storage only)
- HTML, CSS, JavaScript, browser local storage, and Git version-control workflow

See `testforge-portfolio-guide.md` for the walkthrough and resume wording, and `testforge-e2e-test-run-report.md` for the tested flows, findings, and remaining Not run cases.


## Optional live preview

After publishing, enable GitHub Pages in Settings → Pages, choose Deploy from a branch, select main and /(root), then save. The index.html entry point opens the app at the Pages site root. This is still a browser-only prototype; viewer activity and booking data stay in each browser.

