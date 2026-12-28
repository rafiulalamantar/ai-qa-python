# QA Strategy: TicketTrail (v1.1)

v1.1, 27 Dec 2026: v1 (22 Dec 2026) plus the accepted findings 1, 4, 5 and 6 of review round STRATEGY-R2. Based on `docs/srs/tickettrail.md` v1.2, `docs/tickettrail/system-design.md`, ADR-0001 and CLAUDE.md. Status: draft,
reviewed by AI. The previously approved v2 is kept as `docs/tickettrail/extra/qa-strategy-v2-approved.md`.

## 1. Objective
In **2 weeks with 1–2 testers**, show with SRS-traced tests that a user can register, sign in, find an event, book
1–10 tickets without overselling, and see or cancel only their own bookings. Every SRS-vs-app difference is logged
as a **possible defect or SRS gap**.

Week 1: API suite and P1 UI journeys. Week 2: P2, NFR checks, exploratory testing, stability runs and the exit report.

## 2. Scope
**In:**
- §3.1 Registration: FR-REG-01..08
- §3.2 Login and session: FR-AUTH-01..09
- §3.3 Events: FR-EVT-01..08
- §3.4 Seats: FR-SEAT-01..06. Seats are **counted, not selectable**, and there is no seat map. Seat checks cover availability, quantity limits and oversell.
- §3.5 Booking: FR-BKG-01..06
- §3.6 My Tickets and cancellation: FR-TKT-01..09
- §4 API: API-01..16
- §5 NFR: SEC-01..05, REL-01..03, A11Y-01..04, USE-01..02, COMP-01..02, PERF-02..03. PERF-01 is measured, informational only.

**Out:**
- SRS §1 exclusions: payments, email, referrals, plan upgrade, mobile apps.
- Load and stress testing on a shared public site.
- Database checks (no access; state is read through the API).
- Own-event management, used only as a test-data helper (API-13).
- Server-side token expiry (NFR-SEC-06), while its lifetime is unknown.

## 3. Test levels and types
| Level / type | Focus | Tool | Share |
|---|---|---|---|
| API functional and contract | Codes, bodies, `details[]`, filters, pagination, seat counts | Playwright `request` + `ApiClient` | 35% |
| UI end-to-end | Login → event → book → My Tickets → cancel; dialogs, toasts, slow flows | Playwright + page objects | 30% |
| Security (functional) | 401 set, isolation (404 not 403), enumeration, HTTPS | Playwright API tests | 10% |
| NFR checks | axe, keyboard flow, busy indicator ≤ 0.5 s, 3 s page budget | Playwright (+ axe, pending approval) | 10% |
| Exploratory | 45-minute charters: double submit, cancel rollback, refund, chaos | Manual + notes | 10% |
| Cross-browser, mobile, chaos | P1 on Firefox/WebKit, 375×667, `X-Chaos-Mode` (nightly) | pytest `--browser` / `--device` runs | 5% |

**Techniques for the highest risks:**
- **Data isolation** (FR-TKT-05, API-11, NFR-SEC-02): until a second account is approved for automation, a manual check with two browsers and two people's own accounts is required.
- **Double submit** (FR-BKG-04, FR-BKG-05): count bookings per own event, not per account. Check that the account has fewer than 8 live bookings first. Run serially (`account_exclusive`). Also record what a duplicate API `POST /bookings` does.
- **Oversell** (NFR-REL-02, FR-SEAT-06): send parallel `POST /bookings` requests to an own event with 2–3 seats.
- **Stale seat count** (FR-SEAT-04): open the event in two browser contexts, book in one, then try to book the old count in the other.

## 4. Risk-based priority
Priority = impact × likelihood, never lower than the SRS priority.
- P1: automated plus exploratory.
- P2: automated where cheap.
- P3: spot check.

| Feature | Impact | Likelihood | Priority | SRS IDs | Evidence |
|---|---|---|---|---|---|
| Registration | Medium | High | P1 | FR-REG-01..07, API-01 | API accepts 6-character passwords, the UI requires 8+ with rules |
| Login | High | High | P1 | FR-AUTH-01..05, API-02, API-15, NFR-SEC-04 | Unknown email → "No account found" (enumeration); 10 logins per window |
| Events and pagination | Medium | Medium | P2 (EVT-01/07 P1) | FR-EVT-01..08, API-04, API-05 | UI 9 per page vs API 10; past-event rule unknown |
| Seat map and seat checks | High | High | P1 | FR-SEAT-01..06, API-06, NFR-REL-02 | No seat resource: oversell only visible through counts |
| Booking | High | Medium | P1 | FR-BKG-01, 02, 05, 06, API-07, API-08 | 9-booking cap silently drops the oldest |
| Double submit | High | High | P1 | FR-BKG-04 | No idempotency key; the guard is UI-only |
| My Tickets | Medium | Medium | P1 | FR-TKT-01, 06, API-09 | UI 5 per page |
| Cancellation | High | Medium | P1 | FR-TKT-02..04, 07, API-10, NFR-REL-01 | Repeat-cancel code and seat release unknown |
| Data isolation | High | Medium | P1 | FR-TKT-05, API-11, NFR-SEC-02 | Automation is blocked until a second account is approved; the manual two-browser check is required |
| API auth | High | Medium | P1 | API-01..03, API-14, NFR-SEC-01 | Token required on all but 4 endpoints; `/health` exposes `dbStatus` |

## 5. Environments and test data
- **Environment:** the public site `/tickets` and API `/api/tickets`, on Chrome desktop at 1280×720.
- **Accounts:** each tester's own account in `.env`, and in GitHub Secrets for CI. The demo account is blocked by `src/utils/env.py`. A second account is pending approval.
- **Session:** one API login per run (`auth_session` fixture). The token and storage_state are kept in git-ignored `playwright/.auth/`.
- **Data:** bookings are created through the API and cancelled after each test. Each worker owns one event for seat assertions; featured events are never used for those. Limits are read from `GET /config`. Cap tests are tagged `account_exclusive` and run serially, with `-n 2` in CI.
- **Slow flows:** refund ≈ 4 s, chaos 2–7 s. Web-first waits only, each ≤ 15 s; never `wait_for_timeout`.
- **Expiry:** accounts are deleted after 30 days (the current one expires about 21 Jan 2027). Re-register each cycle.

## 6. Entry and exit criteria
**Entry:**
- SRS v1.2 is the baseline.
- `GET /health` returns 200.
- The `auth_session` fixture logs in with the tester's own account.
- `python -m pytest --collect-only -n 0` loads every test.

**Exit (all must be true):**
1. 100% of P1 IDs have ≥ 1 executed automated test, or are listed as blocked with an owner decision. **No P1 security ID may be blocked at exit:** data isolation needs at least the manual two-browser check.
2. All P1 tests pass, except known gaps marked `xfail` with a linked issue.
3. Every P1 test passes 3 consecutive full runs, spaced by at least the login rate-limit window, read from the `Retry-After` header [verify].
4. ≥ 80% of P2 IDs are covered. Covered = an executed test or a recorded manual result.
5. 0 open Critical or High defects.
6. Flaky rate < 2% over the last 5 CI runs. Flaky = passed only on retry, or gave different results on the same commit.
7. The CI suite takes < 15 minutes.
8. axe reports 0 critical or serious violations on the 5 key pages (if axe is approved).

**Suspend testing if:** the site is down for more than 30 minutes, setup login fails, or 429 persists past one window.

## 7. Defect management
| Severity | Definition | Example |
|---|---|---|
| Critical | Breach, oversell, booking impossible | User B reads user A's booking |
| High | P1 broken, no workaround | 201 without a `TKT-` reference |
| Medium | P2 broken, or P1 with a workaround | My Tickets skips a booking |
| Low | Cosmetic or P3 | ৳ without a thousands separator |

- Defects are GitHub Issues labelled `severity:*`, `srs:<ID>` and, where the SRS and the app disagree, `srs-gap`.
- Each issue includes steps, expected vs actual, and a trace or screenshot. Secrets are never included.
- The owner decides each `srs-gap` (fix the app or change the SRS). The test stays `xfail` until then.

## 8. Metrics
- P1 / P2 requirement coverage.
- Pass rate per run and per SRS area.
- Open defects by severity, and the `srs-gap` count.
- Flaky rate over 5 runs.
- CI duration.
- Blocked IDs and how long each has been blocked.

## 9. Tools
- Playwright 1.66 for Python with pytest, page objects and `ApiClient` (ADR-0001).
- GitHub Actions with `TT_EMAIL` and `TT_PASSWORD` secrets.
- `pytest-html` report and Playwright traces.
- `axe-playwright-python` (proposed).
- Claude Code skills and the `qa-strategy-reviewer` agent, with decisions logged in `docs/ai-review-log.md`.

## 10. Risks to testing
| Risk | Mitigation |
|---|---|
| Login rate limit (10 per window per email) | One login per run; logout tests reuse the session; stability runs spaced past the window |
| Account caps (9 bookings, 6 events) shared by workers and runs | Worker-owned events, cleanup after each test, serial `account_exclusive` tests, one CI run at a time |
| Slow and chaos flows cause flaky waits | Web-first assertions, `wait_for_function`, nightly chaos run |
| No second account, so isolation is untested | Escalate on day 1; do the manual two-browser check; never report it as passed without a result |
| `[verify]` behaviour and SRS gaps | Assert the SRS and log the difference; never weaken an assertion |
| Secrets in traces or reports | Git-ignored `.env` and `.auth/`, API traces off, short artifact retention |
| Only 2 weeks and 1–2 testers | P1 first; P2 only after the P1 exit criteria are met |
