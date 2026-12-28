# AI Review Log

AI reviews return findings only. The project owner decides what to apply, and each decision is logged here (CLAUDE.md).
One section per review round.

**Columns:**
- **Status:** the reviewer's verdict.
- **Decision:** the owner's call.
- **Applied in:** where a fix landed, or "—" if nothing changed.

## DESIGN-R1 (22 Dec 2026): design compliance review

- Reviewer: Claude Code (AI design review). Owner decision: "defaults OK" (22 Dec 2026).
- Scope: `docs/tickettrail/system-design.md`, `docs/tickettrail/extra/design/data-model.md`, `docs/tickettrail/extra/design/interfaces.md` and `docs/adr/0001-playwright-python-pom.md`, checked against `docs/srs/tickettrail.md` v1.2.
- The full matrix is in `docs/tickettrail/extra/design/compliance-review.md`. This table logs every Partial, Missing and Conflict row (38).

| # | SRS ID | Status | Finding | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | FR-REG-02 | Partial | The client-side check and "no request sent" are not designed | Fix design | arch §9 |
| 2 | FR-REG-04 | Conflict | The API allows 6+ char passwords; the SRS requires 8+ with upper, digit and symbol | Accept as is: possible defect or SRS gap; tests assert the SRS | — |
| 3 | FR-AUTH-02 | Conflict | 404 "User not found" vs 400; the UI says "incorrect email" for a wrong password | Accept as is: `xfail` with an `srs-gap` annotation | — |
| 4 | FR-AUTH-03 | Partial | The client-side check and "no request sent" are not designed | Fix design | arch §9 |
| 5 | FR-AUTH-04 | Partial | Logout revocation, `tt_token` removal and browser Back are `[verify]` | Accept as is: blocked on `[verify]` | — |
| 6 | FR-AUTH-05 | Partial | How the client-side route guard works is undocumented | Accept as is: blocked on `[verify]` | — |
| 7 | FR-EVT-01 | Partial | "Upcoming only" is not in the spec; the card fields are `[verify]` | Accept as is: blocked on `[verify]` | — |
| 8 | FR-EVT-07 | Partial | The "No description provided." case is missing; the foreign-id case needs a second account | Fix design (empty description); the foreign id waits for the account decision | arch §9 |
| 9 | FR-BKG-01 | Partial | UI validation is not designed; "10-digit phone" vs "≥10 chars" | Fix design | arch §9, arch §8.1 |
| 10 | FR-BKG-04 | Partial | No idempotency key; the protection is UI-only | Accept as is: the UI test owns it | — |
| 11 | FR-TKT-01 | Partial | The page size of 5 and the card fields are not designed | Fix design | arch §8.1 |
| 12 | FR-TKT-02 | Partial | Whether a cancelled booking leaves the list or shows `cancelled` is `[verify]` | Accept as is: blocked on `[verify]` | — |
| 13 | FR-TKT-05 | Partial | Needs a second account | Accept as is: waiting for the account decision | — |
| 14 | API-01 | Conflict | The spec's 400 body has no `details[]` | Accept as is: triage item | — |
| 15 | API-02 | Partial | The wrong-password response is `[verify]`; it contradicts FR-AUTH-02 inside the SRS | Accept as is: blocked on `[verify]` | — |
| 16 | API-03 | Partial | The expired-token case can't be tested; `userId` vs `id` | Accept as is: blocked on `[verify]` | — |
| 17 | API-05 | Partial | Inverted price/date ranges and the case-insensitive `city` match are not tested | Fix design | IF-05 |
| 18 | API-06 | Partial | The foreign own-event case needs a second account | Accept as is: waiting for the account decision | — |
| 19 | API-08 | Conflict | The spec's 400 body has no `details[].field`; the phone rule is "≥10 chars" | Accept as is: triage item | — |
| 20 | API-10 | Partial | The repeat-cancel code and a double seat release are `[verify]` | Accept as is: blocked on `[verify]` | — |
| 21 | API-11 | Partial | Designed, but blocked on a second account | Accept as is: waiting for the account decision | — |
| 22 | API-14 | Partial | No shared error-body leak check; public `dbStatus` | Fix design | arch §6, IF §2 |
| 23 | API-15 | Partial | The threshold and window are `[verify]` | Accept as is: placement fixed by C5 | — |
| 24 | NFR-PERF-01 | Missing | No p95 measurement | Fix design | arch §9 |
| 25 | NFR-PERF-02 | Missing | No 3 s page-load check | Fix design | arch §9 |
| 26 | NFR-PERF-03 | Partial | No check that a busy indicator appears within 0.5 s | Fix design | arch §9 |
| 27 | NFR-SEC-02 | Partial | Blocked on a second account | Accept as is: waiting for the account decision | — |
| 28 | NFR-SEC-03 | Missing | No check of the HTTP→HTTPS redirect | Fix design | arch §9 |
| 29 | NFR-SEC-04 | Conflict | 404 "User not found" allows account enumeration | Accept as is: triage item | — |
| 30 | NFR-SEC-05 | Partial | The rate-limit threshold is `[verify]` | Accept as is: blocked on `[verify]` | — |
| 31 | NFR-SEC-06 | Partial | Can't be tested in one run | Accept as is: blocked on `[verify]` | — |
| 32 | NFR-A11Y-01 | Missing | No axe-core scan | Fix design (`axe-playwright-python` proposed, not installed) | arch §9, ADR Neutral |
| 33 | NFR-A11Y-02 | Missing | No keyboard-only flow | Fix design | arch §5 F10, arch §9 |
| 34 | NFR-A11Y-03 | Partial | Linking errors to their field is not designed | Fix design | arch §9, ADR UI layer |
| 35 | NFR-A11Y-04 | Partial | Dialog focus rules are not in the design docs | Fix design | arch §9, ADR UI layer |
| 36 | NFR-USE-01 | Missing | Error placement and focus on the first invalid field are not designed | Fix design | arch §9 |
| 37 | NFR-USE-02 | Missing | Money format is not designed | Fix design | arch §9 |
| 38 | NFR-COMP-02 | Partial | The ADR has no mobile project | Fix design | ADR Projects (`ui-mobile`) |

**Inconsistencies and gold plating (same round)**

| # | Finding | Decision | Applied in |
|---|---|---|---|
| C1 | Design docs cite SRS v2.0; the current file is v1.2 | Fix | arch, DM, IF source lines |
| C2 | Stale "FR-SEAT-01..04 seat-map gap" claim | Fix | arch §7 R4, §8.1, §8.3 D4; DM key finding; IF-07, IF §3 #5 |
| C3 | arch R1 contradicts the ADR on workers | Fix | arch §7 R1 |
| C4 | IF-15 cleanup contradicts the ADR `own_event` fixture | Fix | IF-15 |
| C5 | The rate-limit test can lock out the next setup login | Fix | IF-02 |
| GP1 | DM VENUE, SEAT, BOOKING_SEAT, D3 | Trim: labelled speculative | DM key finding, L1 notes, source table |
| GP2 | Extra IF-15 own-event validation | Trim to API-12/13 cases | IF-15 |
| GP3 | IF-19 `/health` field contract | Trim to the exposure check | IF-19 |
| GP4 | IF-24, IF-20, IF-22, IF-04, IF-13 extras, `jsonschema` | Keep (`jsonschema` still pending) | — |

**Still open for the owner:**
1. Second account (`TT_EMAIL_2`).
2. `axe-playwright-python` dependency.
3. `jsonschema` dependency.

## STRATEGY-R2 (22 Dec 2026): QA strategy review

- Reviewer: Claude Code (`/review-qa-strategy`, senior QA lead role).
- Scope: `docs/tickettrail/qa-strategy.md` v1, checked against `docs/srs/tickettrail.md` v1.2 and `docs/tickettrail/system-design.md`.
- Owner decision (22 Dec 2026): apply findings 1, 4, 5 and 6; the others are not applied in this round. The four fixes were added to the strategy (v1.1) on 27 Dec 2026.

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | Critical | Data isolation (P1) could exit "blocked", so IDOR could ship untested | FR-TKT-05, API-11, NFR-SEC-02 | **Applied:** no P1 security ID may be blocked at exit; a manual two-browser check is required until the second account exists | strategy §3 techniques, §4 row, §6 exit 1, §10 |
| 2 | High | Expired token has no planned test; the app's JS sets `tt_token_expires` but never reads it [verify] | FR-AUTH-06, API-03, NFR-SEC-06 | Not applied in this round | — |
| 3 | High | The FR-REG-01 / API-01 success path (new account) can't run under the own-account rule | FR-REG-01, API-01 | Not applied: still waiting for the throwaway-account decision | — |
| 4 | High | Double-submit measurement breaks at the 9-booking cap and with parallel workers | FR-BKG-04, FR-BKG-05 | **Applied:** count per own event, pre-check < 8 live bookings, `account_exclusive`, record what a duplicate API POST does | strategy §3 techniques |
| 5 | Medium | No technique named for oversell or a stale availability count | NFR-REL-02, FR-SEAT-04, FR-SEAT-06 | **Applied:** parallel `POST /bookings` on a 2–3 seat own event; two-context stale-count UI test | strategy §3 techniques |
| 6 | Medium | Exit criteria not measurable: "flaky", "covered" and the rate-limit spacing were undefined | API-15 | **Applied:** flaky = passed only on retry or different results on the same commit; covered = executed test or recorded manual result; spacing ≥ window from `Retry-After` [verify] | strategy §6 exit 3, 4, 6 |
| 7 | Medium | axe is conditional, so NFR-A11Y-01 can be skipped; no exit check for A11Y-03/04; contrast not mentioned | NFR-A11Y-01..04 | Not applied in this round | — |
| 8 | Medium | 3 s and 0.5 s timing checks are flaky on a shared public site | NFR-PERF-02, NFR-PERF-03, NFR-REL-03 | Not applied in this round | — |
| 9 | Medium | Boundary and negative cases not planned explicitly; phone "10-digit" vs "≥10 chars" | FR-SEAT-02, FR-BKG-01, API-04, API-05, API-08 | Not applied in this round | — |
| 10 | Low | "availableSeats never < 0" and seat release on clear-all can't be proven without DB access; no injection charter | NFR-REL-02, API-16, — (SRS gap) | Not applied in this round | — |

## SRS-R1 (28 Dec 2026): ShopSphere SRS review, accounts and login

- Reviewer: Claude Code (`/review-srs`). The same AI wrote the draft, so this is not an independent review.
- Scope: `docs/srs/shopsphere.md` v0.1: FR-SHOP-REG-01..06, FR-SHOP-AUTH-01..07, FR-SHOP-PWD-01..03, API-SHOP-01, 02, 06, 07.
- Owner decision (28 Dec 2026): "apply all". Applied in SRS v0.2.

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | High | Password reset needs only email + phone; no attempt limit | FR-SHOP-PWD-01, API-SHOP-07 | **Accepted** for a practice app, stays a possible defect. **Applied:** attempt limit | FR-SHOP-PWD-04, §6.2 #1, #11 |
| 2 | High | Registration tests create accounts that cannot be deleted | FR-SHOP-REG-01, API-SHOP-01 | **Applied:** a few throwaway accounts are allowed | §2 Test accounts |
| 3 | High | A password reset test breaks the main account's login | FR-SHOP-PWD-01 | **Applied:** never use the main account | §2 Test accounts |
| 4 | Medium | Mismatched passwords on reset contradict FR-SHOP-REG-05 | FR-SHOP-PWD-03 | **Applied** | FR-SHOP-PWD-03, §6.2 #10 |
| 5 | Medium | Empty or short phone on reset not covered | FR-SHOP-PWD-03 | **Applied** | FR-SHOP-PWD-03 |
| 6 | Medium | Badly formed login email not covered | FR-SHOP-AUTH-03 | **Applied** | FR-SHOP-AUTH-03 |
| 7 | Medium | UI result of the login limit not described | FR-SHOP-AUTH-02, API-SHOP-20 | **Applied**, text `[verify]` | FR-SHOP-AUTH-02 |
| 8 | Medium | Empty registration password not covered | FR-SHOP-REG-04 | **Applied** | FR-SHOP-REG-04 |
| 9 | Low | Message for a wrong password not confirmed | FR-SHOP-AUTH-02 | **Applied:** `[verify]` added | FR-SHOP-AUTH-02 |
| 10 | Low | Email upper/lower case rule missing | FR-SHOP-REG-03, FR-SHOP-AUTH-01 | **Applied**, `[verify]` | §2 Assumptions, FR-SHOP-REG-03 |

**Status:** on 28 Dec 2026 the owner approved these 20 requirements as reviewed (`docs/srs-review-status.md`).

## SRS-R2 (28 Dec 2026): ShopSphere SRS review, checkout and orders

- Reviewer: Claude Code (`/review-srs`). The same AI wrote the draft, so this is not an independent review.
- Scope: `docs/srs/shopsphere.md` v0.2: FR-SHOP-CHK-01..09, FR-SHOP-ORD-01..06, API-SHOP-13..19.
- Owner decision (28 Dec 2026): "apply all". Applied in SRS v0.3.

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | High | Cart content after an order not stated | FR-SHOP-CHK-07, FR-SHOP-CHK-02 | **Applied**, `[verify]` | FR-SHOP-CHK-02, FR-SHOP-CHK-07, §6.1 |
| 2 | High | Request with valid and unknown products not covered | API-SHOP-14 | **Applied:** all or nothing, `[verify]` | API-SHOP-14 |
| 3 | Medium | No rounding rule; order prices not tied to the Total | FR-SHOP-CHK-03, API-SHOP-15 | **Applied** | FR-SHOP-CHK-03, API-SHOP-15 |
| 4 | Medium | API rule for a repeated order request missing | FR-SHOP-CHK-08, API-SHOP-14 | **Applied**, `[verify]` | API-SHOP-14 |
| 5 | Medium | Payment fields have no requirement | FR-SHOP-CHK-07 | **Applied** | new FR-SHOP-CHK-10 |
| 6 | Medium | Order ids stay in the tab after Sign Out | FR-SHOP-CHK-07 | **Applied**, logged as a possible defect | new FR-SHOP-ORD-07, §6.2 #12 |
| 7 | Medium | Deleting an unknown order not covered | API-SHOP-18 | **Applied**, `[verify]` | API-SHOP-18 |
| 8 | Low | No sort order for the order list | FR-SHOP-ORD-01 | **Applied**, `[verify]` | FR-SHOP-ORD-01 |
| 9 | Low | Coupon case and reuse rules missing | FR-SHOP-CHK-04 | **Applied**, `[verify]` | FR-SHOP-CHK-03 |
| 10 | Low | Country name must match exactly | FR-SHOP-CHK-06 | **Applied** | FR-SHOP-CHK-06 |

**Status:** on 28 Dec 2026 the owner approved these 22 requirements as reviewed (`docs/srs-review-status.md`).

## SRS-R3 (28 Dec 2026): ShopSphere SRS review, products and cart

- Reviewer: Claude Code (`/review-srs`). The same AI wrote the draft, so this is not an independent review.
- Scope: `docs/srs/shopsphere.md` v0.3: FR-SHOP-PRD-01..08, FR-SHOP-CART-01..06, FR-SHOP-PWD-04, API-SHOP-08..12.
- Owner decision (28 Dec 2026): "apply all". Applied in SRS v0.4.

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | High | No requirement that carts are private | API-SHOP-11, API-SHOP-12 | **Applied** | new API-SHOP-22, NFR-SHOP-SEC-01 |
| 2 | High | Cart count not defined as lines or units | FR-SHOP-CART-01, API-SHOP-11 | **Applied:** units, `[verify]` | FR-SHOP-CART-01, API-SHOP-11 |
| 3 | Medium | A late reply can replace newer search results | FR-SHOP-PRD-02 | **Applied**, logged as a possible defect | FR-SHOP-PRD-02, §6.2 #13 |
| 4 | Medium | No result for Min above Max or invalid filter values | FR-SHOP-PRD-03, API-SHOP-08 | **Applied**, `[verify]` | FR-SHOP-PRD-03, API-SHOP-08 |
| 5 | Medium | No maximum quantity; no way to reduce it | FR-SHOP-CART-02 | **Applied:** no limit `[verify]`; missing control logged | FR-SHOP-CART-02, §6.2 #14 |
| 6 | Medium | Delete: whole line or one unit? | FR-SHOP-CART-04, API-SHOP-12 | **Applied:** whole line, `[verify]` | FR-SHOP-CART-04, API-SHOP-12 |
| 7 | Low | No time limit for keeping a cart | FR-SHOP-CART-06 | **Applied:** up to 7 days, `[verify]` | FR-SHOP-CART-06 |
| 8 | Low | No price format | FR-SHOP-CART-03, FR-SHOP-PRD-01 | **Applied**, logged as a possible defect | FR-SHOP-PRD-01, FR-SHOP-CART-03, §6.2 #15 |
| 9 | Low | Unknown product: text missing, page stays blank | FR-SHOP-PRD-08 | **Applied**, logged as a possible defect | FR-SHOP-PRD-08, §6.2 #16 |
| 10 | Low | No code or message for a refused reset attempt | FR-SHOP-PWD-04 | **Applied:** 429, `[verify]` | FR-SHOP-PWD-04 |

**Status:** on 28 Dec 2026 the owner approved these 20 requirements as reviewed (`docs/srs-review-status.md`).

## SRS-R4 (28 Dec 2026): ShopSphere SRS review, security, limits and quality

- Reviewer: Claude Code (`/review-srs`). The same AI wrote the draft, so this is not an independent review.
- Scope: `docs/srs/shopsphere.md` v0.4: API-SHOP-03, 04, 05, 20, 21, 22, all 11 NFR-SHOP requirements, FR-SHOP-CHK-10, FR-SHOP-ORD-07.
- Owner decision (28 Dec 2026): "apply all". Applied in SRS v1.0.

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | High | Testing the login limit could block the main account | API-SHOP-20 | **Applied:** made-up email only | API-SHOP-20 |
| 2 | Medium | An expired token cannot be tested in one run | NFR-SHOP-SEC-04, API-SHOP-03 | **Applied:** manual check | NFR-SHOP-SEC-04, API-SHOP-03 |
| 3 | Medium | Repeated runs can hit the login and request limits | NFR-SHOP-REL-02, NFR-SHOP-COMP-01 | **Applied** | both |
| 4 | Medium | NFRs have no priority | all NFR-SHOP | **Applied:** SEC-01 to SEC-03 P1, COMP P3, the rest P2 | §5 |
| 5 | Medium | Accessibility check leaves out four pages | NFR-SHOP-A11Y-01 | **Applied** | NFR-SHOP-A11Y-01 |
| 6 | Medium | Labels and lasting error messages not covered | NFR-SHOP-A11Y-01 | **Applied**, logged as a possible defect | new NFR-SHOP-A11Y-03, §6.2 #18 |
| 7 | Medium | Harmful input not covered | NFR-SHOP-SEC-02 | **Applied** | new NFR-SHOP-SEC-05 |
| 8 | Low | Page speed has no number of runs | NFR-SHOP-PERF-01 | **Applied:** middle value of 5 loads | NFR-SHOP-PERF-01 |
| 9 | Low | Headers reveal the server version | API-SHOP-21 | **Applied**, logged as a possible defect | API-SHOP-21, §6.2 #17 |
| 10 | Low | No small-screen requirement | NFR-SHOP-COMP-01 | **Applied** | new NFR-SHOP-COMP-02 |

**Status:** on 28 Dec 2026 the owner approved these 19 requirements, and the 3 new ones, as reviewed.

## SRS-R5 (28 Dec 2026): ShopSphere SRS, results of the trial

- Source: a trial by Claude Code with one throwaway account (28 Dec 2026), not a new review of the requirements.
- Scope: the 26 requirements whose text changed in SRS v1.1: FR-SHOP-REG-03, FR-SHOP-REG-06, FR-SHOP-AUTH-02, FR-SHOP-AUTH-06, FR-SHOP-PWD-01, FR-SHOP-PRD-02, FR-SHOP-PRD-03, FR-SHOP-PRD-04, FR-SHOP-PRD-08, FR-SHOP-CART-01, FR-SHOP-CART-02, FR-SHOP-CART-04, FR-SHOP-CHK-03, FR-SHOP-CHK-07, FR-SHOP-CHK-08, FR-SHOP-ORD-01, FR-SHOP-ORD-06, API-SHOP-06, API-SHOP-08, API-SHOP-10, API-SHOP-11, API-SHOP-12, API-SHOP-14, API-SHOP-15, API-SHOP-18, API-SHOP-20.
- Change: the trial's results replaced `[verify]` marks and added confirmed messages and status codes.
- Owner decision (28 Dec 2026): "approve, mark SRS-R5". All 26 are marked as reviewed (`docs/srs-review-status.md`).

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | Low | Unknown product or deleted order shows internal class names | API-SHOP-21, FR-SHOP-PRD-08, API-SHOP-18 | Logged as a possible defect | §6.2 #19 |
| 2 | Low | Some error messages use internal field names | API-SHOP-14 | Logged as a possible defect | §6.2 #20 |
| 3 | Low | A double click sent only one request, although the button is not disabled | FR-SHOP-CHK-08 | Logged; needs a proper test | §6.2 #3 |

## SHOP-STRATEGY-R1 (28 Dec 2026): ShopSphere QA strategy review

- Reviewer: the `qa-strategy-reviewer` agent. It did not write the strategy, but it is also an AI.
- Scope: `docs/shopsphere/qa-strategy.md` v1, checked against SRS v1.1, the system design, the test architecture and ADR-0002/0003.
- Owner decision (28 Dec 2026): "apply all, update the SRS". Applied in strategy v1.1 and SRS v1.2.

| # | Severity | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|---|
| 1 | Low | The Total and the order prices use two rounding rules (reviewer: High; lowered to Low, not reachable with current prices) | FR-SHOP-CHK-03, API-SHOP-15 | **Applied** | SRS FR-SHOP-CHK-03, §6.2 #22 |
| 2 | High | A lost order reply can lead to a second order | FR-SHOP-CHK-08, API-SHOP-14 | **Applied** | new FR-SHOP-CHK-11; strategy §3 |
| 3 | High | CSV privacy could be skipped | NFR-SHOP-SEC-01, API-SHOP-19 | **Applied** | strategy §3, §4, §6 exit 4 |
| 4 | High | One test per P1 requirement is too weak | API-SHOP-14, API-SHOP-03 | **Applied** | strategy §6 exit 1, §9 |
| 5 | High | No check for exposed passwords; two P1 IDs missing from the risk table | NFR-SHOP-SEC-02, NFR-SHOP-SEC-03 | **Applied** | strategy §3, §4 |
| 6 | Medium | Reset limit could be skipped | FR-SHOP-PWD-04 | **Applied** | strategy §3, §4, §6 exit 4 and 5 |
| 7 | Medium | Account target conflicts with the stability runs | FR-SHOP-REG-01, FR-SHOP-PWD-01 | **Applied** | strategy §5, §9; ADR-0002 |
| 8 | Medium | Other browsers, small screen, challenge mode and P3 do not affect the release | NFR-SHOP-COMP-01, NFR-SHOP-COMP-02, NFR-SHOP-REL-02 | **Applied** | strategy §6 exit 10 and 11 |
| 9 | Medium | Some expected results come only from the trial | API-SHOP-15, FR-SHOP-CHK-07 | **Applied** | strategy §10; test plan §7 |
| 10 | Medium | Buy Now with a quantity above 1 has no rule and no test | FR-SHOP-CHK-02 | **Applied** | SRS FR-SHOP-CHK-02; strategy §3, §4 |

**Status:** on 28 Dec 2026 the owner approved the test plan, confirmed the five business rules in its section 7, and approved
FR-SHOP-CHK-02, FR-SHOP-CHK-03 and FR-SHOP-CHK-11 (P1) as reviewed.

## SHOP-DESIGN-R1 (28 Dec 2026): ShopSphere design compliance review

- Reviewer: Claude Code. It also wrote the design, so this is not an independent review.
- Scope: the system design, the test architecture, ADR-0002 and ADR-0003, against 64 requirements of SRS v1.2.
- Result before the changes: 41 Compliant, 18 Partial, 1 Missing, 4 Conflict. All rows: [compliance-review.md](shopsphere/extra/design/compliance-review.md).
- Owner decision (28 Dec 2026): "apply all". The SRS was not changed.

| # | Finding | SRS ID | Decision | Applied in |
|---|---|---|---|---|
| 1 | No test case checks that harmful text never runs in the browser | NFR-SHOP-SEC-05 | **Applied** | new case TC-S75 (to do); system design §7; test architecture §6 |
| 2 | The lost order reply is missing in the design | FR-SHOP-CHK-11 | **Applied** | system design §6, §7; test architecture §6 |
| 3 | No design for switching on challenge mode | NFR-SHOP-REL-02 | **Applied** (designed, not built) | test architecture §8 |
| 4 | HTTPS was checked for a page, not for the API | NFR-SHOP-SEC-03 | **Applied** | new test in `test_shop_security.py` |
| 5 | The sub category filter had no test | API-SHOP-08, FR-SHOP-PRD-04 | **Applied** | new test in `test_shop_products.py` |
| 6 | Error codes missing in the endpoint table | API-SHOP-08, API-SHOP-10, API-SHOP-14, API-SHOP-18 | **Applied** | system design §3 |
| 7 | Password check names only the browser storage | NFR-SHOP-SEC-02 | **Applied** | system design §7 |
| 8 | Shared request limits missing | API-SHOP-20 | **Applied** | system design R3; strategy §5 |
| 9 | Old version, numbers, fields and file names (C1 to C4, C6, C7) | — | **Applied** | system design; test plan |
| 10 | Rounding and the demo account reset can't be tested | FR-SHOP-CHK-03, API-SHOP-15, API-SHOP-07 | **Accepted** | — |

**Still open for the owner:** a maximum quantity (FR-SHOP-CART-02), the cart after a refused order (API-SHOP-14), the SRS text about
the limits (D1, D2), and who does the manual check TC-S73.

## FRAMEWORK-R1 (28 Dec 2026): review of the whole repository

- Reviewer: Claude Code. It also wrote most of the repository, so this is not an independent review.
- Scope: code, tests, settings, documents, skills and the GitHub run history (all 16 runs had failed).
- Owner decisions (28 Dec 2026): the pipeline is not part of this work; the SRS is usually given to the framework, not written by it.
- **Open** means: not decided yet. **Later** means: the owner wants it, but not now.

| # | Severity | Finding | Decision | Applied in |
|---|---|---|---|---|
| 1 | Critical | The GitHub workflow has never passed: no settings, and both apps run together | **Postponed**: no pipeline work now | — |
| 2 | Critical | TicketTrail events, seats, booking and cancelling have no tests | **Later** | — |
| 3 | High | `test_auth.py` registers the owner's email with a fixed password. After the account expires (about 21 Jan 2027) this could create it again | **Postponed**: "no need to fix now" | — |
| 4 | High | ShopSphere has no UI tests | **Later** | — |
| 5 | High | The limit of 30 account requests per minute is handled by hand (test plan S4) | **Open** | — |
| 6 | High | Every run overwrites `reports/report.html` | **Applied** | `conftest.py` |
| 7 | High | The repository is public, but ADR-0001 asks for a private one if reports are uploaded | **Postponed** with the pipeline | — |
| 8 | Medium | The reset limit test could pass because of the site-wide limit | **Applied** | `test_shop_limits.py` |
| 9 | Medium | `--reruns 1` on GitHub hides flaky tests | **Postponed** with the pipeline | — |
| 10 | Medium | The traceability table and test counts are typed by hand and get out of date | **Open** | — |
| 11 | Medium | The TicketTrail requirements are not reviewed; its strategy and test plan are drafts | **Open** | — |
| 12 | Medium | Nothing checks the coding rules automatically | **Open** | — |
| 13 | Medium | The quality of the AI reviews is not measured | **Open** | — |
| 14 | Medium | API replies are not checked against the OpenAPI file | **Open** | — |
| 15 | Low | Old file paths in both SRS files | **Open**: needs permission to edit the SRS | — |
| 16 | Low | The test with a harmful country has no clean-up | **Applied** | `test_shop_security.py` |
| 17 | Low | Three page objects are not used by any test | **Later**, with the booking UI tests | — |
| 18 | High | An SRS written by the AI from the app can repeat the app's mistakes | **Applied with a change**: a given SRS is the usual case | prompt 01, `/review-srs`, `README.md` |
| 19 | High | No review step for the test plan and the test code | **Later** | — |
| 20 | High | No step for a release decision or for later SRS changes | **Later** (the CI part is postponed) | — |
| 21 | Medium | The trial run is missing in the steps | **Later** | — |
| 22 | Medium | "Done" is defined only for a test, not for a step or batch | **Later** | — |
| 23 | Medium | Prompt 04 forbids editing the SRS, so it can't apply SRS findings | **Applied** | prompt 04 |
| 24 | Medium | Three skills read a context file that does not exist | **Applied** | `test-strategy`, `test-planning`, `risk-based-testing` |
| 25 | Medium | `CLAUDE.md` and the Playwright skill had different stability rules | **Applied** | `CLAUDE.md`, `README.md`, `playwright-python` |
| 26 | Medium | Expected failures have no GitHub issue; TD1 to TD7 have no severity | **Open** | — |
| 27 | Medium | Both strategies have targets that need a working pipeline | **Postponed** with the pipeline | — |
| 28 | Low | The main README is long, and the installation is near the end | **Open** | — |
