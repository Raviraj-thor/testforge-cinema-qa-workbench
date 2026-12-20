# TestForge / FilmLane QA test run

**Run date:** 20 Dec 2026  
**Build:** Local TestForge HTML prototype, served locally in an isolated browser profile  
**Scope:** Fictional FilmLane cinema product and embedded QA Workspace. No production service was contacted.

## Execution summary

The critical booking journey and the core QA Workspace flows were exercised end to end. Card format, expiry, checksum, required-field whitespace, ID search, list ordering, role access, booking persistence, seat availability, and empty search feedback were checked. The portal now contains **116 test cases**. Seeded execution status is **24 Pass, 4 Fail, and 88 Not run**; the remaining Not run cases are still available for later detailed execution and must not be read as passed.

## Flows checked

| Area | Result | Notes |
|---|---|---|
| Viewer sign-in | Updated | Name and valid-format email are required; mobile is optional and validated when supplied. TC-112/113 cover these rules and remain Not run. No OTP is sent by this local prototype. Viewer login events are recorded locally in the same browser. |
| Admin sign-in | Pass | Wrong password is rejected; configured demo login opens admin mode. Export is visible to admin and hidden to viewer. |
| Navigation and overview | Pass | Cinema product is separate from the collapsible QA Workspace. Overview chart shows live case counts; slice hover/focus lifts the selected slice. |
| Movie/show discovery | Pass | All three films show three fictional Noida show rows each with cinema, time, format, and price. Today/Tomorrow selection appears downstream. |
| Seat selection and totals | Pass | Multi-seat subtotal and one fee calculate correctly. Occupied/booked seats cannot be selected and now expose disabled semantics. |
| UPI/card checkout | Pass after fixes | Invalid UPI blocks payment; valid demo UPI succeeds. Expired card, unsupported card characters, and Luhn-invalid number now block payment. Valid demo card still succeeds. |
| Booking history/persistence | Pass | Confirmed ticket details remain after reload; same-show seats remain unavailable. The checkout/payment flow is simulated only. |
| QA Workspace | Pass after fixes | Case list is ascending by ID, case/bug ID search works, whitespace-only required fields are blocked, and no-match searches explain that no records matched. Nine role, activity, and traceability scenarios (TC-108–116) cover viewer add/edit/delete access, login fields, repro switch gating, activity identity, and linked case traceability; these are Not run. |
| Contact name / Indian mobile prefix | Fail, intentionally open | Numeric/symbol/mixed-digit names and 10-digit numbers starting outside 6–9 still pass the current name/mobile rules as previously requested; BUG-004/005 remain open. |

## Practice simulations and linked cases

- **BUG-001** → TC-025: stale seat total after deselecting a seat.
- **BUG-002** → TC-026: duplicate convenience fee after returning to seats.
- **BUG-003** → TC-027: missing booking reference after approved payment.

These three QA repro lab items are simulated portfolio examples, not confirmed production defects. Their reproduction details are gated by the corresponding checkbox.

## Defects reproduced and disposition

### Still open by request

- **BUG-004 — Full name accepts numbers and symbol-only values.** Reproduced with `3242343`, `###`, and `Ravi123`. Linked cases: TC-093, TC-104, TC-105. Left unfixed per user instruction.
- **BUG-005 — Mobile number accepts a 10-digit number starting outside 6–9.** Reproduced with a number starting in `3`. Linked case: TC-094. Left unfixed per user instruction.

### Fixed and regression checked

- **BUG-006:** Test case list displayed newest first; now ascending by ID. TC-103.
- **BUG-007:** Case/bug search ignored IDs; IDs now match. TC-101.
- **BUG-008:** Whitespace-only required fields saved blank QA records; inline nonblank validation added. TC-102.
- **BUG-009:** Expired card date was accepted; expiry must be current or future. TC-097.
- **BUG-010:** Card field stripped letters and accepted the remaining digits; only digits with spaces/hyphens are accepted. TC-098.
- **BUG-011:** 16-digit card numbers skipped checksum validation; Luhn check added. TC-099.
- **BUG-012:** Occupied/booked seat buttons announced enabled; native disabled and `aria-disabled` states added. TC-100.
- **BUG-013:** Empty search said the workspace had no records; list now distinguishes no matches from an empty workspace. TC-106.

## Limits of this run

This is a browser-only portfolio demo. Email ownership/OTP, real payment gateway behavior, server-side authorization, cross-device booking locks, and real inventory were not tested because no backend or live cinema service exists. The 88 Not run cases remain unexecuted scenarios, not claims of product correctness. Viewer activity is stored only in the current browser profile; cross-device visibility requires a shared backend.
