# TicketTrail — Test Architecture

> Written on 28 Dec 2026 from ADR-0001 (accepted), `conftest.py` and the existing tests, with the same sections as the ShopSphere
> document. It adds no new decision. Status: waiting for the owner's review. Based on `docs/srs/tickettrail.md` v1.2 and
> `docs/tickettrail/system-design.md`. Parts marked "planned" do not exist yet. Anything not confirmed is marked **[verify]**.

## 1. What the tests need

| Need | Comes from | Answer |
|---|---|---|
| UI and API tests of the same rules | FR-*, API-* | One framework for both, set up through the API (ADR-0001) |
| Few logins | API-15 | One API login per run, shared by all workers |
| Tests that don't change each other's seats | FR-SEAT-06, NFR-REL-01 | Every worker uses its own event (planned) |
| Two users in one test | API-11, FR-TKT-05 | A second account; waiting for the owner |
| Two bookings at the same moment | NFR-REL-02 | A small thread pool, with its own Playwright in each thread (planned) |
| Slow and failed replies | FR-EVT-06, FR-TKT-04, NFR-PERF-03 | `page.route` and web-first checks, no fixed waits |
| Three browsers and a small screen | NFR-COMP-01, NFR-COMP-02 | Browser options of pytest-playwright, in the nightly run (planned) |

## 2. Overview

```mermaid
flowchart TB
    subgraph tests["tests/ (one behaviour per test, SRS ID in every name)"]
        apiSpecs["api/test_*.py"]
        uiSpecs["ui/**/test_*.py"]
    end

    fixtures["conftest.py (fixtures)<br/>api, anon_api, signed_in_page<br/>auth_session: one API login per run"]

    subgraph src["src/ (framework)"]
        pages["pages/*<br/>page objects"]
        client["api/api_client.py"]
        endpoints["api/endpoints.py<br/>the only place for paths"]
        env["utils/env.py<br/>.env loader + demo-account guard"]
        data["data/factories.py"]
    end

    auth[("playwright/.auth/<br/>api-token.json, user.json<br/>(git-ignored)")]
    app["TicketTrail UI<br/>/tickets"]
    api["TicketTrail REST API<br/>/api/tickets"]

    apiSpecs --> fixtures --> client
    uiSpecs --> pages
    uiSpecs --> fixtures
    fixtures -. token + storage_state .-> auth
    apiSpecs -.-> data
    uiSpecs -.-> data
    client --> endpoints
    pages --> endpoints
    fixtures --> env
    pages --> app
    client --> api
    app --> api
```

**How to read this diagram**
- Start at the top with the tests and follow the arrows down to the app. **Solid arrow:** "uses" or "calls".
- **Dotted arrow:** supporting data, such as the saved login or generated test data.
- Example: an API test uses a fixture, the fixture gives it the API client, and the client calls the TicketTrail API.

| Layer | Responsibility | Rule |
|---|---|---|
| Tests (`tests/`) | Assertions only; one behaviour per test | Name: `test_<srs_id>_should_<result>_when_<condition>`, full title in the docstring, plus markers such as `srs("FR-AUTH-01")`, `p1`, `ui` |
| Fixtures (`conftest.py`) | Provide an authenticated `api` client, an anonymous `anon_api` client and a `signed_in_page` | Tests ask for them by argument name; no import needed |
| Page objects (`src/pages/`) | Locators and actions per screen | `get_by_role` > `get_by_label` > `get_by_placeholder` > `get_by_test_id`; no assertions |
| API client (`src/api/api_client.py`) | HTTP calls; returns the raw response | Paths only from `endpoints.py` |
| Endpoints (`src/api/endpoints.py`) | API paths and UI routes | No hard-coded paths anywhere else |
| Env (`src/utils/env.py`) | Loads `.env` and fails fast | Never prints values; **refuses the shared demo account** |

## 3. Folders

```text
conftest.py                       shared fixtures (section 4)
src/api/api_client.py             one method per API request
src/api/endpoints.py              all API paths and page addresses
src/data/factories.py             test data that is different every time
src/utils/env.py                  reads .env and stops if the shared demo account is used
src/utils/srs_gap.py              the error for known differences
src/pages/                        login_page, events_page, event_details_page, my_tickets_page
src/pages/  (planned)             register_page, booking_details_page, components/
tests/api/test_auth.py            register, login, token
tests/ui/auth/test_login.py       login and logout
tests/api/  (planned)             test_events, test_bookings
```

## 4. Fixtures

| Fixture | Lives for | What it gives |
|---|---|---|
| `auth_session` | the worker | Logs in through the API once per run; the other workers reuse the saved token |
| `user_state` | the worker | The saved browser session, after checking that it really logs in |
| `anon_api` | one test | API client without a login |
| `api` | one test | API client that is logged in |
| `page` | one test | Browser page that is not logged in, for tests about logging in |
| `signed_in_page` | one test | Browser page that is already logged in |
| `own_event` (planned) | the worker | An event of our own, deleted at the end |
| `booking_factory` (planned) | one test | Creates bookings and cancels them after the test |

**What happens in a run:**

```mermaid
sequenceDiagram
    participant R as pytest (3 workers)
    participant S as auth_session fixture
    participant API as TicketTrail API
    participant F as playwright/.auth/
    participant T as Tests
    R->>T: start the tests in parallel
    T->>S: first test that needs a session
    S->>API: POST /auth/login (once per run, guarded by a file lock)
    API-->>S: token + user
    S->>F: save api-token.json + user.json (session in localStorage)
    T->>F: other workers reuse the saved login
    T->>T: UI: open /tickets with that session, check we are signed in
    T->>API: test requests (UI tests through the browser)
```

**How to read this diagram**
- Read it from top to bottom, in order of time. Each column is one part of the system.
- **Solid arrow:** one part does something or asks another part for something. **Dotted arrow:** the answer that comes back.
- An arrow that returns to its own column is a step that part does by itself.

## 5. Login

1. `auth_session` logs in through the API with the account from `.env`. A file lock makes sure that only one worker does it.
2. It saves the token in `playwright/.auth/api-token.json`, and the browser session in `playwright/.auth/user.json`. Both are git-ignored.
3. The browser session contains `tt_token`, `tt_user` and `tt_token_expires` in `localStorage` (confirmed 22 Dec 2026).
4. Only the tests about logging in use the login form.

## 6. Rules for stable tests

| Topic | Rule |
|---|---|
| Waiting | `expect(...)`, `page.wait_for_function`, `page.expect_response`, `page.route`. At most 15 s each. Never `wait_for_timeout` or `time.sleep` |
| Seats | Check seat counts only on our own event, because featured events are shared with every user |
| Bookings | Create them through the API and cancel them after the test |
| Tests that remove other tests' data | Mark them `account_exclusive` and run them with `-n 0` |
| Known differences | Test what the SRS says, with `xfail(raises=SrsGapError, strict=True)` and an `srs-gap` note |

**Limits:**

| Limit | What happens |
|---|---|
| 10 logins per window for one email | 429 "Too many requests". Waiting about 70 s between runs worked |
| 9 bookings per account | The oldest booking is replaced without a message |
| 6 own events per account | A 7th event deletes the oldest one **and its bookings** |
| 30 days per account | The account is deleted; register again and update `.env` |

## 7. Traceability

- Names: `test_fr_auth_01_should_<result>_when_<condition>`.
- Markers: `srs("FR-AUTH-01")`, priority, `ui` or `api`.
- The list of requirements and their tests is in [extra/traceability.md](extra/traceability.md).

## 8. Runs

| Run | What | Workers |
|---|---|---|
| On a laptop | `python -m pytest --ignore=tests/api/shop`, Chromium | 3 |
| On GitHub | The workflow file exists, but it is not set up for this suite yet; see [CI](../../README.md#ci-github-actions) | 2 |
| Nightly (planned) | P1 tests in Firefox and WebKit, small screen, chaos mode | — |

## 9. Security of test data

- The account comes only from `.env`. The shared demo account is refused.
- Emails, passwords and tokens are never printed. `Credentials` hides them.
- API requests are not traced. Traces of failed UI tests can contain the token, so never attach them to a public issue.

## 10. Risks

| # | Risk | How we notice | Response |
|---|---|---|---|
| A1 | The login limit stops a run | 429 at login | Wait about 70 s; do not add a retry |
| A2 | The account has expired | Login returns 404 "User not found" | Register again and update `.env` |
| A3 | One account for all workers | Bookings or events disappear | Few workers; `account_exclusive` tests run alone |
| A4 | No second account | The isolation tests can't run | Owner decision D1 in the [test plan](test-plan.md) |
| A5 | The app changes its `localStorage` names | `user_state` lands on the login page | Log in once through the form and save the session |

## 11. Owner decisions

1. **Python with pytest and Playwright:** decided on 27 Dec 2026 (ADR-0001).
2. **Still open:** a second account, throwaway accounts, and `axe-playwright-python` for TicketTrail. See D1 to D3 in the [test plan](test-plan.md), section 7.
