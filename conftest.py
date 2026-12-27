"""Shared fixtures for all tests.

A fixture prepares something a test needs, such as an API client or a signed-in page.
pytest finds this file automatically. To use a fixture, add its name to the test's arguments:

    def test_something(api):        # pytest passes in the `api` fixture below
        response = api.me()

Fixtures for tests:
    anon_api        API client without a login
    api             API client that is logged in
    page            browser page that is not logged in
    signed_in_page  browser page that is already logged in
"""

import json
import re
import time

import pytest
from filelock import FileLock
from playwright.sync_api import APIRequestContext, Browser, Page, Playwright, expect

from src.api.api_client import ApiClient
from src.api.endpoints import UiRoutes
from src.utils.env import AUTH_DIR, TOKEN_FILE, USER_STATE, get_base_url, get_credentials

# The app keeps a login for 24 hours (TT.tokenMinutes = 1440 in the app config, SRS FR-AUTH-06).
TOKEN_MINUTES = 1440

# Longest time a browser action or an API call may take: 15 seconds (NFR-PERF-03).
MAX_WAIT_MS = 15_000

# Longest time expect(...) keeps checking before it fails: 10 seconds.
expect.set_options(timeout=10_000)


# ---------- Settings ----------


@pytest.fixture(scope="session")
def base_url() -> str:
    """Address of the site, from .env. It lets tests write page.goto("/tickets") instead of the full URL."""
    return get_base_url()


# ---------- Login: done once per test run ----------
# The API allows only about 10 logins per window for one email (API-15).
# So we log in once, save the session in playwright/.auth/ (git-ignored) and reuse it in every test.


def read_saved_token(run_id: str):
    """Return the token saved earlier in this test run, or None if there is none yet."""
    if not TOKEN_FILE.exists():
        return None

    saved = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
    if saved.get("run") != run_id:
        return None  # the file is from an older test run

    return saved["token"]


def log_in_through_api(api_request: APIRequestContext, base_url: str) -> dict:
    """Log in with the account from .env and return the response body (token and user)."""
    email, password = get_credentials()
    client = ApiClient(api_request, base_url)
    response = client.login({"email": email, "password": password})

    if response.status == 404:
        raise RuntimeError(
            'Login returned 404 "User not found": the account may have expired (accounts are deleted after '
            "30 days). Register again and update .env."
        )
    assert response.status == 200, "login status"

    body = response.json()
    token = body.get("token")
    # Checked as True/False, so a failure does not print the token.
    has_token = isinstance(token, str) and len(token) > 0
    assert has_token, "login returned a token"
    return body


def save_browser_session(base_url: str, login_body: dict) -> None:
    """Save the login in the format a browser can load, so UI tests start signed in."""
    now_ms = int(time.time() * 1000)
    expires_ms = now_ms + TOKEN_MINUTES * 60 * 1000

    # The website keeps its login in the browser's localStorage under these three names (confirmed 22 Dec 2026).
    local_storage = [
        {"name": "tt_token", "value": login_body["token"]},
        {"name": "tt_user", "value": json.dumps(login_body["user"])},
        {"name": "tt_token_expires", "value": str(expires_ms)},
    ]
    browser_session = {
        "cookies": [],
        "origins": [{"origin": base_url, "localStorage": local_storage}],
    }
    USER_STATE.write_text(json.dumps(browser_session), encoding="utf-8")


def save_token(run_id: str, token: str) -> None:
    """Save the token together with the id of this test run."""
    TOKEN_FILE.write_text(json.dumps({"run": run_id, "token": token}), encoding="utf-8")


@pytest.fixture(scope="session")
def api_request(playwright: Playwright):
    """Playwright's tool for sending API requests. Not traced, because a trace would contain the token (ADR-0001)."""
    context = playwright.request.new_context(timeout=MAX_WAIT_MS)
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def auth_session(api_request: APIRequestContext, base_url: str, testrun_uid: str) -> str:
    """Log in once per test run and return the token.

    Tests run in 3 parallel workers. The lock lets one worker log in while the others wait and then reuse its token.
    testrun_uid is the id of this test run; it comes from pytest-xdist and is the same in all workers.
    """
    AUTH_DIR.mkdir(parents=True, exist_ok=True)

    with FileLock(AUTH_DIR / "login.lock"):
        saved_token = read_saved_token(testrun_uid)
        if saved_token is not None:
            return saved_token

        login_body = log_in_through_api(api_request, base_url)
        save_browser_session(base_url, login_body)
        # Save the token last: it tells the other workers that the login is complete.
        save_token(testrun_uid, login_body["token"])
        return login_body["token"]


@pytest.fixture(scope="session")
def user_state(auth_session: str, browser: Browser, base_url: str):
    """Path of the saved browser session, after checking that it really signs us in."""
    context = browser.new_context(base_url=base_url, storage_state=USER_STATE)
    try:
        page = context.new_page()
        page.set_default_timeout(MAX_WAIT_MS)
        page.goto(UiRoutes.HOME)
        expect(page, "the saved session keeps us off the login page").to_have_url(re.compile(r"/tickets/?$"))
        expect(page.get_by_role("button", name="Logout")).to_be_visible()
    finally:
        context.close()
    return USER_STATE


# ---------- Fixtures for API tests ----------


@pytest.fixture
def anon_api(api_request: APIRequestContext, base_url: str) -> ApiClient:
    """API client without a login. Use it for public endpoints and to check that a login is required (401)."""
    return ApiClient(api_request, base_url)


@pytest.fixture
def api(api_request: APIRequestContext, base_url: str, auth_session: str) -> ApiClient:
    """API client that is logged in with your account."""
    return ApiClient(api_request, base_url, auth_session)


# ---------- Fixtures for UI tests ----------


@pytest.fixture
def page(page: Page) -> Page:
    """Browser page that is not logged in. It is pytest-playwright's own page with our time limit."""
    page.set_default_timeout(MAX_WAIT_MS)
    return page


@pytest.fixture
def signed_in_page(new_context, user_state) -> Page:
    """Browser page that is already logged in, without using the login form."""
    context = new_context(storage_state=user_state)
    page = context.new_page()
    page.set_default_timeout(MAX_WAIT_MS)
    return page
