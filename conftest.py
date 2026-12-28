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

Fixtures for ShopSphere, the second app (its tests create their own accounts, see docs/adr/0002):
    shop_user           account of this worker: email, password, user id and token
    shop_other_user     a second account, for tests with two users
    own_shop_user       a new account for one test only, e.g. to change its password
    anon_shop_api       API client without a login
    shop_api            API client logged in as shop_user
    empty_cart          empties the cart of shop_user before and after the test
    empty_orders        deletes the orders of shop_user before and after the test
    shop_other_api      API client logged in as shop_other_user, with clean-up
    shop_page           browser page logged in as shop_user
"""

import json
import re
import time
from datetime import datetime
from pathlib import Path

import pytest
from filelock import FileLock
from playwright.sync_api import APIRequestContext, Browser, Page, Playwright, expect

from src.api.api_client import ApiClient
from src.api.endpoints import UiRoutes
from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import ShopUser, new_shop_account
from src.utils.env import AUTH_DIR, TOKEN_FILE, USER_STATE, get_base_url, get_credentials

# The app keeps a login for 24 hours (TT.tokenMinutes = 1440 in the app config, SRS FR-AUTH-06).
TOKEN_MINUTES = 1440

# Longest time a browser action or an API call may take: 15 seconds (NFR-PERF-03).
MAX_WAIT_MS = 15_000

# Longest time expect(...) keeps checking before it fails: 10 seconds.
expect.set_options(timeout=10_000)


# ---------- Reports ----------


def keep_previous_report(report: Path) -> None:
    """Move the report of the previous run to a "history" folder, so the new run does not overwrite it."""
    if not report.exists():
        return

    history = report.parent / "history"
    history.mkdir(exist_ok=True)
    finished_at = datetime.fromtimestamp(report.stat().st_mtime)
    report.replace(history / f"{report.stem}-{finished_at:%Y-%m-%d_%H-%M-%S}.html")


@pytest.hookimpl(tryfirst=True)  # before pytest-html reads the path
def pytest_configure(config: pytest.Config) -> None:
    """Called by pytest once at the start of a run."""
    is_parallel_worker = hasattr(config, "workerinput")
    report_path = config.getoption("htmlpath", None)
    if is_parallel_worker or not report_path:
        return

    if config.option.collectonly:
        config.option.htmlpath = None  # no test runs, so there is nothing to report
    else:
        keep_previous_report(Path(report_path))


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


# ---------- ShopSphere: accounts ----------
# An account has only one cart. So every worker creates its own account and tests can run in parallel (ADR-0002).


def create_shop_user(client: ShopApiClient) -> ShopUser:
    """Register a new ShopSphere account through the API, log in and return it."""
    account = new_shop_account()

    response = client.register(account)
    if response.status != 201:
        message = f"ShopSphere registration failed with {response.status}, so its tests can't run (API-SHOP-01)."
        raise RuntimeError(message)

    response = client.login(account["userEmail"], account["userPassword"])
    if response.status != 200:
        raise RuntimeError(f"Login with a new ShopSphere account failed with {response.status} (API-SHOP-02).")

    body = response.json()
    return ShopUser(
        email=account["userEmail"],
        password=account["userPassword"],
        mobile=account["userMobile"],
        user_id=body["userId"],
        token=body["token"],
    )


@pytest.fixture(scope="session")
def shop_user(api_request: APIRequestContext, base_url: str) -> ShopUser:
    """The ShopSphere account of this worker. It is created when the first test asks for it."""
    return create_shop_user(ShopApiClient(api_request, base_url))


@pytest.fixture(scope="session")
def shop_other_user(api_request: APIRequestContext, base_url: str) -> ShopUser:
    """A second account, to check that users can't see each other's data."""
    return create_shop_user(ShopApiClient(api_request, base_url))


@pytest.fixture
def own_shop_user(anon_shop_api: ShopApiClient) -> ShopUser:
    """A new account for this test only. Accounts can't be deleted, so use it only when shop_user would break."""
    return create_shop_user(anon_shop_api)


# ---------- ShopSphere: API clients and clean-up ----------


@pytest.fixture
def anon_shop_api(api_request: APIRequestContext, base_url: str) -> ShopApiClient:
    """ShopSphere API client without a login."""
    return ShopApiClient(api_request, base_url)


@pytest.fixture
def shop_api(api_request: APIRequestContext, base_url: str, shop_user: ShopUser) -> ShopApiClient:
    """ShopSphere API client that is logged in as shop_user."""
    return ShopApiClient(api_request, base_url, shop_user.token)


def remove_all_from_cart(client: ShopApiClient) -> None:
    """Remove every product from the cart, and check that the cart is empty."""
    response = client.get_cart()
    assert response.status == 200, "read the cart"
    for product in response.json()["products"]:
        client.remove_from_cart(product["_id"])
    assert client.get_cart_count().json()["count"] == 0, "the cart is empty"


@pytest.fixture
def empty_cart(shop_api: ShopApiClient):
    """Start with an empty cart, and leave an empty cart behind."""
    remove_all_from_cart(shop_api)
    yield
    remove_all_from_cart(shop_api)


def delete_all_orders(client: ShopApiClient, user_id: str) -> None:
    """Delete every order of this user, and check that none is left."""
    response = client.list_orders(user_id)
    assert response.status == 200, "read the orders"
    for order in response.json()["data"]:
        client.delete_order(order["_id"])
    assert client.list_orders(user_id).json()["count"] == 0, "all orders are deleted"


@pytest.fixture
def empty_orders(shop_api: ShopApiClient, shop_user: ShopUser):
    """Start without orders, and leave no orders behind."""
    delete_all_orders(shop_api, shop_user.user_id)
    yield
    delete_all_orders(shop_api, shop_user.user_id)


@pytest.fixture
def shop_other_api(api_request: APIRequestContext, base_url: str, shop_other_user: ShopUser):
    """ShopSphere API client logged in as the second user. Its cart and orders are removed after the test."""
    client = ShopApiClient(api_request, base_url, shop_other_user.token)
    yield client
    remove_all_from_cart(client)
    delete_all_orders(client, shop_other_user.user_id)


@pytest.fixture
def shop_page(new_context, base_url: str, shop_user: ShopUser) -> Page:
    """ShopSphere browser page that is already logged in as shop_user, without using the login form."""
    # ShopSphere keeps its login in the browser's localStorage under these three names (confirmed 28 Dec 2026).
    local_storage = [
        {"name": "token", "value": shop_user.token},
        {"name": "userId", "value": shop_user.user_id},
        {"name": "userEmail", "value": shop_user.email},
    ]
    browser_session = {"cookies": [], "origins": [{"origin": base_url, "localStorage": local_storage}]}

    context = new_context(storage_state=browser_session)
    page = context.new_page()
    page.set_default_timeout(MAX_WAIT_MS)
    return page
