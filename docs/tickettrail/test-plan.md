# Test Plan: TicketTrail

v1, 27 Dec 2026. Status: draft, waiting for the owner's review.
Based on [the SRS](../srs/tickettrail.md) v1.2, [qa-strategy.md](qa-strategy.md) and round STRATEGY-R2 in [ai-review-log.md](../ai-review-log.md).

**Goal:** in 2 weeks, test every P1 requirement, plus the P2 requirements that are quick to add.
**Assumption:** 1 tester, 10 working days, 6 focused hours a day (60 hours). Day 1 is the day the owner approves this plan.

## 1. Scope and where we are now

| Requirements | Total | Tested now | Added by this plan | Blocked | Later (section 6) |
|---|---|---|---|---|---|
| P1 | 32 | 7 (2 of them partly) | 24 | 1 | 0 |
| P2 | 22 | 0 | 8 | 0 | 14 |
| P3 | 8 | 0 | 0 | 0 | 8 |
| NFR (no priority in the SRS) | 20 | 1 | 10 | 0 | 9 |

Out of scope: see `qa-strategy.md` section 2 (payments, email, load testing, database checks and others).

## 2. Test cases

**Status:** Done = automated and run. To do = planned here. Blocked = needs an owner decision (section 7).
**Risk** comes from the strategy, section 4. New file names are suggestions.

### Login and registration: `tests/ui/auth/`, `tests/api/test_auth.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-01 | FR-AUTH-01 | Valid login opens `/tickets` and shows the account email | UI | High | Done |
| TC-02 | FR-AUTH-02, NFR-SEC-04 | Wrong password and unknown email show the same message | UI | High | Done (`xfail`: possible defect or SRS gap) |
| TC-03 | FR-AUTH-03 | Invalid email or empty password shows an error; no request is sent | UI | High | Done |
| TC-04 | FR-AUTH-04 | Logout removes the token; Back ends on login | UI | High | Done |
| TC-05 | FR-AUTH-05 | Each of the 3 protected pages without a token redirects to login | UI | High | To do |
| TC-06 | API-01 | Duplicate email and invalid body return 400 | API | High | Done |
| TC-07 | API-01, FR-REG-01 | A new email creates an account and signs the user in | API, UI | High | **Blocked** (D2) |
| TC-08 | API-02 | Valid, wrong, unknown and empty login data return the right codes | API | High | Done |
| TC-09 | API-03 | Missing or malformed token returns 401 | API | High | Done |
| TC-10 | API-03 | Expired token returns 401 | API | High | **Blocked** (D4) |
| TC-11 | FR-REG-02 | `user@` and `plainaddress` show "Enter a valid email"; no request | UI | High | To do |
| TC-12 | FR-REG-03 | An already registered email shows "Email already registered" | UI | High | To do |
| TC-13 | FR-REG-04 | The 4 weak passwords from the SRS are each refused; no request | UI | High | To do |
| TC-14 | FR-REG-06, FR-REG-07, NFR-USE-01 | Mismatch and empty form show errors next to the fields; focus moves to the first one | UI | Medium | To do |
| TC-15 | FR-AUTH-06 | A `tt_token_expires` in the past sends the user to login | UI | Medium | To do (may fail: the app may never read this value [verify]) |

### Events and seats: `tests/ui/events/`, `tests/api/test_events.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-16 | API-04 | Default limit 10, sorted by date; `limit=100` works, `limit=101` and `page=0` return 400 | API | Medium | To do |
| TC-17 | API-06 | Seat counts are returned; an unknown id returns 404 | API | High | To do |
| TC-18 | FR-EVT-01, NFR-USE-02 | Cards are in date order and show the fields; prices use ৳ and thousands separators | UI | Medium | To do |
| TC-19 | FR-EVT-07 | Details page shows the event; empty description text; unknown id shows not found | UI | Medium | To do |
| TC-20 | FR-SEAT-01 | Seat text is right for 11 seats, 10 seats and 1 seat, and equals the API | UI | High | To do |
| TC-21 | FR-SEAT-02 | Minus stops at 1; Plus stops at 10, or at the seats left if fewer | UI | High | To do |
| TC-22 | FR-SEAT-03 | Sold-out event (1-seat own event, booked) has no booking form | UI | High | To do |
| TC-23 | FR-SEAT-04 | Seats are taken through the API after the page opens: booking fails with "Only N seat(s) available" | UI | High | To do |
| TC-24 | FR-SEAT-06 | Booking Q tickets lowers the seats by exactly Q in the UI and the API | UI | High | To do |
| TC-25 | FR-SEAT-05 | Total = price × quantity after each click | UI | Medium | To do |
| TC-26 | NFR-REL-02 | Parallel bookings on a 2-seat own event never sell more than 2 | API | High | To do |

### Booking: `tests/ui/booking/`, `tests/api/test_bookings.py`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-27 | API-07 | Valid booking returns 201, a `TKT-` reference and the right total | API | High | To do |
| TC-28 | API-08 | Quantity 1 and 10 work; 0 and 11 return 400; bad name, email or phone return `details[].field`; unknown event returns 404 | API | High | To do |
| TC-29 | FR-BKG-01, NFR-A11Y-03 | Invalid name, email or phone shows an error; no request; fields are found by their label | UI | High | To do |
| TC-30 | FR-BKG-02 | Valid form shows the reference, name, quantity and total; the booking is in My Tickets | UI | High | To do |
| TC-31 | FR-BKG-04 | Two quick clicks on Book create exactly 1 booking (serial, `account_exclusive`) | UI | High | To do |
| TC-32 | FR-BKG-06 | The booking is still there after a reload | UI | Medium | To do |

### My Tickets, cancellation and security: `tests/ui/bookings/`, `tests/api/`

| ID | SRS ID | Check | Type | Risk | Status |
|---|---|---|---|---|---|
| TC-33 | API-09 | Only own bookings, newest first; filters and search by reference work | API | High | To do |
| TC-34 | API-10, NFR-REL-01 | Cancel gives the seats back; a second cancel is never 200 | API | High | To do |
| TC-35 | FR-TKT-01 | 5 bookings per page, newest first, with all card fields | UI | Medium | To do |
| TC-36 | FR-TKT-02, NFR-A11Y-04 | Cancel asks first, then cancels and frees the seats; focus moves into the dialog | UI | High | To do |
| TC-37 | FR-TKT-03 | "Keep it" and Esc change nothing | UI | Medium | To do |
| TC-38 | FR-TKT-05, API-11, NFR-SEC-02 | User B can't read or cancel user A's booking | Manual, two browsers | High | To do; needs a second person's account (D1) |
| TC-39 | API-12 | Changing a featured event returns 403 | API | Medium | To do |
| TC-40 | API-14 | Error bodies have the standard format and no internal details | API | Medium | To do |
| TC-41 | NFR-SEC-01, NFR-SEC-03 | The password is never in a response, URL or storage; `http` redirects to `https` | API, UI | High | To do |
| TC-42 | NFR-A11Y-02 | Login, book and cancel using only the keyboard | Manual | Medium | To do |

## 3. Effort

Hours are first estimates. Write down the real hours and correct the estimates after week 1.

| Work | Hours |
|---|---|
| Setup: fixtures for own events and bookings (with cleanup), new `ApiClient` methods, register page object | 5 |
| API: events, bookings, cancel, oversell (TC-16, 17, 26, 27, 28, 33, 34) | 9 |
| UI: registration and protected pages (TC-05, 11 to 14) | 5 |
| UI: events and seats, P1 (TC-18 to 24) | 7.5 |
| UI: booking, P1 (TC-29 to 31) | 5 |
| UI: My Tickets, P1 (TC-35, 36) | 3.5 |
| Data isolation, manual (TC-38) | 1.5 |
| Security and keyboard checks (TC-41, 42) | 3.5 |
| Quick P2 tests (TC-15, 25, 32, 37, 39, 40) | 3 |
| Stability runs and final report | 3 |
| **Planned** | **46 (77%)** |
| **Buffer** for defects, retests and surprises | **14 (23%)** |
| **Available** | **60** |

**If time runs out,** drop the quick P2 tests first. Never drop a High-risk test, and never plan work into the buffer.

## 4. Schedule

| Day | Work | Hours |
|---|---|---|
| 1 | Setup; ask for decisions D1 to D4 | 5 |
| 2 | API events; start API bookings | 4.5 |
| 3 | Finish API bookings and cancel; oversell | 4.5 |
| 4 | Registration and protected pages | 5 |
| 5 | Events UI; data isolation check | 4 |
| 6 | Seats UI | 5 |
| 7 | Booking UI and double submit | 5 |
| 8 | My Tickets UI; security checks | 5 |
| 9 | Keyboard check; quick P2 tests | 5 |
| 10 | 3 stability runs; report. No new tests | 3 |

Retest fixed defects every day, not at the end.

## 5. Environment and test data

- **Site:** `BASE_URL` from `.env`, Chrome desktop, 1280×720.
- **Account:** the tester's own, never the demo account. The current one expires about **21 Jan 2027**; register again before then if the plan runs later.
- **Seat tests:** use events we create ourselves, never shared featured events.
- **Limits:** 9 bookings and 6 own events per account. The oldest is replaced silently, so each test cleans up after itself.
- **Double-submit test:** check that there are fewer than 8 bookings before it starts, and count bookings only for its own event.
- **Logins:** 10 per window, so there is one login per run and a pause between stability runs.

## 6. Not in this plan

| Requirements | Reason |
|---|---|
| FR-EVT-02 to 06, FR-EVT-08, FR-BKG-03, FR-BKG-05, FR-TKT-04, FR-TKT-06 to 08, API-05, API-13 | P2: they don't fit in 60 hours. API-13 is still used as a data helper |
| NFR-PERF-01 to 03, NFR-COMP-01, NFR-COMP-02, NFR-REL-03 | Need the P1 tests to exist first |
| NFR-A11Y-01 | Needs decision D3 |
| NFR-SEC-05, NFR-SEC-06 | Rate limit could lock the account; the token lifetime is unknown |
| FR-REG-05, FR-REG-08, FR-AUTH-07 to 09, FR-TKT-09, API-15, API-16 | P3 |

**Conflict with the strategy:** it asks for at least 80% of P2 (18 of 22). This plan covers 8 of 22 (36%). See decision D5.

## 7. Decisions needed from the owner

| # | Question | If there is no answer |
|---|---|---|
| D1 | Who can lend a second own account for the isolation check? | TC-38 can't run and testing **can't be finished** |
| D2 | May tests create throwaway accounts? | TC-07 stays blocked |
| D3 | May we install `axe-playwright-python`? | No automatic accessibility scan |
| D4 | How can we get an expired token? | TC-10 stays blocked; report it as not tested |
| D5 | Add a second tester, or accept 36% of P2 in this round? | The strategy's P2 exit rule is not met |

## 8. Start and finish

**Start when:**
- [ ] `GET /health` returns 200
- [ ] `python -m pytest` gives 17 passed, 1 skipped, 1 expected failure
- [ ] The owner has reviewed this plan

**Finish when:**
- [ ] Every P1 requirement has a test that was run, or an owner decision that it is blocked
- [ ] The data isolation check (TC-38) was run. It may not be left blocked
- [ ] All P1 tests pass, except known differences marked `xfail` with a linked issue
- [ ] 3 full runs in a row give the same result
- [ ] No open Critical or High defects
- [ ] The P2 result is reported against the 80% target, with decision D5

## 9. Risks to this plan

| Risk | What we do |
|---|---|
| No second account | Ask on day 1 |
| Login limit (429) stops a run | One login per run; wait before the next run |
| Site is down or slow | Stop after 30 minutes; use the buffer |
| The app behaves differently from the SRS | Log "possible defect or SRS gap"; never weaken the test |
| Only one tester | Clear test names and SRS IDs, so someone else can take over |
