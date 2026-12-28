# ADR-0001: Use Playwright with Python (pytest) and the Page Object Model for UI and API tests

## Status
Accepted (22 Dec 2026). Amended 22 Dec 2026 by review round DESIGN-R1 (additive only: `ui-mobile` project,
accessibility rules for the UI layer, proposed axe dependency; see `docs/ai-review-log.md`).
Amended 27 Dec 2026 by the project owner: the language is Python, and the suite was converted to pytest.

## Context
TicketTrail needs automated UI and API tests that trace to `docs/srs/tickettrail.md` (`FR-*`, `API-*`, `NFR-*`). It runs on a
public practice site: https://www.qapracticelabs.com/tickets for the UI and `/api/tickets` for the REST API
(`docs/tickettrail/system-design.md` §1). Tests have **no database access**, so every state check goes through the API or the UI.

The SRS asks the tool to support:
- REST API tests with bearer auth (API-01..16) and UI tests of the same flows (FR-*), ideally sharing one auth and data layer.
- Three browsers at 1280×720 (NFR-COMP-01) and a 375×667 viewport (NFR-COMP-02).
- Parallel booking requests to prove no overselling (NFR-REL-02).
- Forced API failures and delays for error and rollback states (FR-EVT-06, FR-TKT-04, NFR-PERF-03).
- A request header for chaos mode, `X-Chaos-Mode: 1` (NFR-REL-03).
- Two isolated user contexts in one test for data isolation (API-11, FR-TKT-05).
- Slow flows (refund check ≈4 s, chaos latency) handled without hard waits (CLAUDE.md).

Constraints:
- CLAUDE.md sets the stack: Python with pytest and Playwright, page objects in `src/pages/`, the API client in
  `src/api/api_client.py`, and endpoint paths only in `src/api/endpoints.py`.
- There is one personal account from `.env` (`BASE_URL`, `TT_EMAIL`, `TT_PASSWORD`), never the shared demo account.
  Secrets are never logged or committed.
- Sandbox caps: 9 bookings per account, where the oldest is silently replaced. 6 own events, where a 7th deletes the
  oldest **and its bookings**. Featured events are shared by all users (`docs/tickettrail/system-design.md` §7 R1–R3).
- The UI keeps its session client-side in `localStorage` (`tt_token`, `tt_token_expires`) **[verify key names and
  expiry format]**. Login is rate-limited (429, API-15). Accounts are deleted 30 days after registration.
- The team is learning, so a single tool and no build step keep the cost low.

## Decision
Use **pytest with Playwright for Python (`pytest-playwright`, sync API)** as the single runner for UI and API tests, with the **Page Object
Model**.

- **UI layer:** one page object per screen in `src/pages/` (`LoginPage`, `RegisterPage`, `EventsPage`,
  `EventDetailsPage`, `MyTicketsPage`, `BookingDetailsPage`). Shared widgets live in `src/pages/components/`
  (`ConfirmDialog`, `Toast`, `Pagination`, `FilterBar`). Locator priority is `get_by_role` > `get_by_label` >
  `get_by_placeholder` > `get_by_test_id`. Page objects expose actions and locators. Assertions stay in the tests.
  Accessibility rules (NFR-A11Y-03/04): every input must be reachable with `get_by_label`, and validation errors are
  checked for a link to their field (`aria-describedby` or `aria-live`) **[verify which]**. `ConfirmDialog` checks
  that focus moves into the dialog, that Esc closes it, and that focus returns to the trigger.
- **API layer:** `src/api/api_client.py` wraps Playwright's `APIRequestContext`. It takes every path from
  `src/api/endpoints.py`.
- **Fixtures:** `conftest.py` provides `api` (authenticated with the stored token), `anon_api` (no token) and
  `signed_in_page` (saved session). Planned with the booking tests:
  - `own_event`: session-scoped (one per worker), an own event created through the API and deleted at worker teardown, so workers never
    share seats.
  - `booking_factory`: function-scoped, records each booking and cancels it through the API after each test.
- **Auth:** the session fixture `auth_session` logs in through the API **once per run**; a file lock shares the login
  between parallel workers. It writes `playwright/.auth/api-token.json`
  for API tests and a storage_state `playwright/.auth/user.json` with the token in localStorage for UI tests. Both
  files are git-ignored. Login and register tests are the only ones that log in through the UI. Fallback: if injecting
  the token doesn't authenticate the UI **[verify]**, the fixture does one UI login and saves its storage_state.
- **Runs:**
  - Every run: `tests/api` and `tests/ui` on Chromium. UI tests about logging in use a fresh `page`; the others use
    `signed_in_page`.
  - Nightly: `--browser firefox` and `--browser webkit` for `p1` tests, a mobile run (Chromium at 375×667, the `p1`
    booking flow through the mobile Book button, NFR-COMP-02), plus a chaos run.
- **Data cleanup:** tests that would evict other workers' data are marked `account_exclusive` and run with
  `-n 0`. This covers the cap tests (FR-BKG-05, the 7th event in API-13) and clear all (FR-TKT-09).
- **Waiting:** web-first assertions, `page.wait_for_function`, `page.expect_response` and `page.route`, each at most 15 s.
  `wait_for_timeout` and `time.sleep` are never used.
- **Traceability:** each test is named `test_<srs_id>_should_<result>_when_<condition>`, with the readable title
  `"<SRS-ID> should <result> when <condition>"` as its docstring. Tests also carry markers (`srs("FR-BKG-02")`, `p1`,
  `ui` or `api`). For a known gap, the test asserts the SRS and is
  marked `xfail(raises=SrsGapError, strict=True)` with an `srs-gap` annotation, so any other error is a real failure. It is reported as a "possible defect or SRS gap", and neither
  side is picked silently.
- **CI:** GitHub Actions with `TT_EMAIL` and `TT_PASSWORD` as repository secrets and `BASE_URL` as a repository
  variable. A `concurrency` group allows one run at a time on the shared account. Fork pull requests don't run the
  end-to-end jobs.

## Consequences

### Positive
- One tool and one language for UI and API. The token, data factories and cleanup are shared, so UI tests set up and
  verify state through the API quickly.
- pytest fixtures (with teardown after `yield`) and storage_state map directly to the auth and data strategy.
- Auto-waiting, `wait_for_function` and `page.route` cover slow flows and forced failures without hard waits.
- Chromium, Firefox and WebKit run from one suite with `--browser` (NFR-COMP-01). Separate browser contexts make two-user isolation
  tests possible.
- No build step. The setup matches CLAUDE.md and the course material.

### Negative
- Type hints aren't enforced: a typo in a page-object method or an API payload field only shows up at runtime unless a
  type checker runs. Mitigations are type hints and a small, focused API per page object.
- pytest needs plugins for parallel runs, retries, repeats and the HTML report (`pytest-xdist`, `pytest-rerunfailures`,
  `pytest-repeat`, `pytest-html`). Their versions are pinned.
- The sync API sends one request at a time, so the parallel booking tests (NFR-REL-02) need a small thread pool in
  which every thread has its own Playwright instance (see the `playwright-python` skill).
- Without discipline, POM classes can grow into "god pages". Shared widgets go into `components/` to prevent this.
- A single account plus the sandbox caps limit parallel runs (`-n 2` on CI, plus a separate serial step).
  This makes the suite slower than full parallelism.
- Traces and HTML reports can contain the bearer token. Report artifacts need short retention and a private repo,
  and direct API calls are not traced.

### Neutral
- Settings live in `pytest.ini` and `conftest.py`; `BASE_URL` comes from `.env` through `python-dotenv`.
- Moving to another language would mean rewriting the suite, although the Playwright concepts are the same. It would need
  a new ADR that supersedes this one.
- Isolation tests (API-11, FR-TKT-05) need a second account. They stay skipped until the project owner approves
  extra credentials, which would change the CLAUDE.md credentials rule.
- Accessibility scans (NFR-A11Y-01) would use `axe-playwright-python`. It is **proposed, not installed**, until the
  project owner approves the new dev dependency (`docs/tickettrail/system-design.md` §9).

## Alternatives Considered

**Playwright Test + JavaScript or TypeScript + POM**
- Considered: Playwright's own runner, with built-in parallel workers, projects, retries, `expect.poll` and HTML report.
- Rejected: the project owner chose Python for the suite, and CLAUDE.md requires it. pytest plus plugins covers the same needs.

**Cypress (`cy.request` for the API)**
- Considered: a strong interactive runner, time-travel debugging and a large community.
- Rejected:
  - Tests can only be written in JavaScript or TypeScript.
  - Multi-context support is weaker, and the isolation tests need two users.
  - WebKit support is experimental.
  - Parallel runs need Cypress Cloud or a third-party tool.

**Selenium + pytest, with Requests for the API**
- Considered: standards-based WebDriver in Python, with a path to real devices through Appium.
- Rejected:
  - It needs two tools, with separate auth and data handling for UI and API.
  - Waits are explicit and less reliable than Playwright's auto-waiting.
  - Network stubbing for FR-EVT-06 and FR-TKT-04 is less direct than `page.route`.

## References
- `docs/srs/tickettrail.md`: FR-*, API-*, NFR-COMP-01, NFR-REL-02/03, NFR-PERF-03, §2 constraints
- `docs/tickettrail/system-design.md`: §4 Authentication, §6 Test seams, §7 Testability risks
- `CLAUDE.md`: tech stack, coding rules, definition of done
- Playwright docs: Python: Pytest plugin reference, Authentication (storage_state), API testing (`APIRequestContext`)
- pytest docs: fixtures, markers, `xfail`
