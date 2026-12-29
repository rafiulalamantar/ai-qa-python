---
name: playwright-python
description: Write, fix or review UI and API tests of any app in this repository in Python with pytest, pytest-playwright and page objects. Use when adding a test, page object, ApiClient method or fixture, or when a test in this repo is failing or flaky.
---

# Playwright with Python in this repository

`CLAUDE.md` holds the rules and `docs/adr/0001-playwright-python-pom.md` the reasons. This skill shows how to apply them.

The examples below use a made-up app "Bank" for a login and "Tickets" for bookings. Their classes and fixtures do not exist here: create the ones
that your app needs. Accounts, limits and status codes of the app are in `docs/<app>/test-architecture.md`.

## Before writing a test
1. Find the requirement in the SRS of the app. No SRS ID, no test: report an SRS gap instead.
2. Check `src/pages/`, the API client of the app and `conftest.py` for something to reuse.
3. Confirm locators on the real page. Mark what you could not confirm with `[verify]`.

## After a change request
Run `python scripts/regression.py plan <key>` and show the list of automated tests to the owner. **Change or delete a test only after the owner decided.**

| Old requirement | Its test |
|---|---|
| Replaced | Change it to the new rule: new ID in the name, docstring and `srs` marker. If nothing of it fits, delete it and write a new one |
| Removed | Delete it. Remove page object methods and fixtures that nothing uses any more |
| Extended, or another one depends on it | Keep it and run it. Add a new test for the new part |

- Change the existing page object and API client. Never make a second copy for a new version.
- An unchanged requirement whose test fails now is a possible defect of the change. Never adapt the test to make it pass.
- At the end, run the command that the script printed, then `python -m pytest -m p1`. `python scripts/regression.py current` must report no old tests.

## Which fixture

| Need | Fixture |
|---|---|
| Any UI test that is not logged in | `page` (exists) |
| Sending API requests | `api_request` (exists); the API client of the app uses it |
| API call without a token | `<app>_anon_api` |
| API call as the test account | `<app>_api` |
| UI test that starts logged in | `<app>_page` |

Add the fixtures of an app to its own section in `conftest.py`. Never log in through the UI only to reach another page.

## Test

```python
import pytest
from playwright.sync_api import Page, expect

from src.data.factories import unique_email
from src.pages.bank.login_page import LoginPage

pytestmark = [pytest.mark.ui, pytest.mark.p1]


@pytest.mark.srs("FR-AUTH-03")
def test_fr_auth_03_should_show_error_when_password_is_empty(page: Page):
    """FR-AUTH-03 should show "Password is required" when the password is empty"""
    # Arrange
    login_page = LoginPage(page)
    login_page.goto()

    # Act: log in without a password
    login_page.login(unique_email(), "")

    # Assert
    expect(login_page.password_error).to_be_visible()
```

- Write for a junior QA: one step per line, plain names, small helpers, comments that say why. No nested functions or
  dense one-line expressions in tests.
- Label the steps `# Arrange`, `# Act`, `# Assert`. Leave out a step that has nothing to do.
- Write tests as plain functions, not classes.

- One behaviour per test, with the full title in the docstring.
- Import from `playwright.sync_api`. Do not mix in the async API.
- New markers must be registered in `pytest.ini` (`--strict-markers`).

## Page object
- One class per screen in `src/pages/<app>/`. Locators are set in `__init__`, actions are methods, assertions stay in tests.
- Paths come from `src/api/endpoints.py`, never from a string in the page object.
- Locator order: `get_by_role`, `get_by_label`, `get_by_placeholder`, `get_by_test_id`. No CSS or XPath locators.
- Find a card in a list by its content, not its position:
  `self.cards.filter(has=page.get_by_role("link", name=title, exact=True))`

## API test
- One API client per app, `src/api/<app>_api_client.py`. It returns the raw response. `response.status` and `response.ok` are properties; `response.json()` is a method.
- Assert the status first, then the body. Another user's resource must return exactly the status in the SRS.
- Send invalid bodies through the API client too; do not build URLs in a test.

## Waiting

| Instead of | Use |
|---|---|
| `page.wait_for_timeout`, `time.sleep` | `expect(locator).to_be_visible()` |
| `assert locator.is_visible()` | `expect(locator).to_be_visible()` (retries) |
| `assert locator.text_content() == "x"` | `expect(locator).to_have_text("x")` |
| Polling a browser value | `page.wait_for_function("() => ...", timeout=10_000)` |
| Hoping a request has finished | `with page.expect_response(...) as info:` around the click |

No single wait may be longer than 15 s.

## Test data and cleanup
Create data through the API and clean it up after `yield`, which also runs when the test fails:

```python
@pytest.fixture
def booking_factory(api):
    """Books through the API and cancels every booking after the test."""
    booking_ids = []

    def create(**booking):
        response = api.create_booking(booking)
        assert response.status == 201, "booking created"
        data = response.json()["data"]
        booking_ids.append(data["id"])
        return data

    yield create

    failed = [i for i in booking_ids if api.cancel_booking(i).status not in (200, 404)]
    assert not failed, f"bookings not cancelled: {failed}"
```

- Check numbers such as free seats only on data that the test created. Shared data can change at any time.
- Mark tests that fill a cap or clear all bookings `account_exclusive` and run them with `-n 0`.

## Forced errors and slow responses
Register the route before the action that triggers the request:

```python
page.route("**/api/events?*", lambda route: route.fulfill(status=500, json={"success": False, "error": "x"}))
```

Use `route.abort()` for a network failure. Do not call `time.sleep` in a handler: it blocks the sync API.

## Parallel requests
The sync API sends one request at a time, and its objects cannot be shared between threads. Give each thread its own
Playwright instance:

```python
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright


def book_once(base_url, token, booking):
    with sync_playwright() as p:
        request = p.request.new_context()
        try:
            return ApiClient(request, base_url, token).create_booking(booking).status
        finally:
            request.dispose()


with ThreadPoolExecutor(max_workers=2) as pool:
    statuses = list(pool.map(lambda _: book_once(base_url, token, booking), range(2)))
```

## The app differs from the SRS
Never weaken the assertion and never pick a side. Report a "possible defect or SRS gap", then mark the test:

```python
@pytest.mark.annotation("srs-gap", "Possible defect or SRS gap: what differs, where it is logged.")
@pytest.mark.xfail(raises=SrsGapError, strict=True, reason="Known difference: ...")
```

Raise `SrsGapError` (`src/utils/srs_gap.py`) only for the known difference. Setup problems and rate limits then still
fail, and the test also fails once the app matches the SRS, so the mark gets removed.

## Secrets
- Read credentials only through `get_credentials("<CODE>")`.
- pytest prints both sides of a failed `assert`. Compare an email or token into a boolean first:
  `email_matches = body["user"]["email"] == email`, then `assert email_matches, "user.email equals the login email"`.
- `expect(...)` also prints the expected text, so do not pass it an email or token.
- Traces can contain the token. Do not attach them to public issues.

## Debugging
1. Read the error and open `reports/report.html`.
2. `python -m playwright show-trace test-results/<test>/trace.zip` for a failed UI test.
3. `python -m pytest -n 0 --headed -k <srs_id>` to watch it, or set `PWDEBUG=1` to step through.
4. "Too many requests" means a limit of the app: wait until it is over. Do not add a retry.
5. Check the real app before changing an assertion.

## Done when
- `python -m pytest --count=3 <file>` passes. Not for tests that send register, login or reset requests themselves: run their file 3 times, one minute apart.
- No hard waits, data is cleaned up, and the SRS ID is in the name, docstring and `srs` marker.
- You ran the suite and reported the real result.
