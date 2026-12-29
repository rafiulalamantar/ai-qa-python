# ADR-0001: Use Playwright with Python (pytest) and the Page Object Model for UI and API tests

## Status
Accepted (22 Dec 2026). Amended 27 Dec 2026: the language is Python. Amended 29 Dec 2026: the parts about the first example app were removed; the
decision is the same. The first version is in Git, in commit `1a1571e`.

## Context
- Every app needs UI and API tests that trace to its SRS (`docs/srs/SRS_<jira>_<number>.md`).
- We have no database access, so every check goes through the UI or the public API.
- The team is learning. One tool, one language and no build step keep the cost low.
- Test sites are often shared, slow, and limit the number of logins.

## Decision
Use **pytest with Playwright for Python (`pytest-playwright`, sync API)** for UI and API tests, with the **Page Object Model**.

- **UI:** one page object per screen in `src/pages/<app>/`. It has locators and actions; assertions stay in the tests.
- **API:** one client per app in `src/api/<app>_api_client.py`, built on Playwright's `APIRequestContext`. Clients don't inherit from each other,
  because every API has its own error format and login. All paths are in `src/api/endpoints.py`.
- **Fixtures:** in `conftest.py`, one section per app. A fixture that creates data removes it after `yield`.
- **Login:** through the API once per run or worker, then reused. Only login tests use the login form.
- **Accounts:** decided for each app, in its test architecture.
- **Waiting:** web-first assertions, `page.expect_response` and `page.wait_for_function`, at most 15 s. Never `wait_for_timeout` or `time.sleep`.
- **Known differences** between app and SRS: the test asserts the SRS and is marked `xfail(raises=SrsGapError, strict=True)`.

## Consequences

### Positive
- One tool for UI and API, so a UI test can prepare and check its data through the API.
- Chromium, Firefox and WebKit run from the same tests.
- A change for one app does not break another app.

### Negative
- Type hints are not enforced, so a typo shows up only when the test runs.
- Parallel runs, retries, repeats and the report need pytest plugins. Their versions are pinned.
- The sync API sends one request at a time. Tests with parallel requests need threads (see the `playwright-python` skill).
- Traces and reports can contain a token. Direct API calls are not traced, and reports are not shared publicly.

## Alternatives considered

| Option | Why not |
|---|---|
| Playwright with JavaScript or TypeScript | The project owner chose Python |
| Cypress | No Python, weaker support for two users in one test and for WebKit |
| Selenium with Requests | Two tools with separate login and data handling, and more manual waiting |
