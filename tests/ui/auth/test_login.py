"""UI tests for login (FR-AUTH-01 to 03) and logout (FR-AUTH-04).

Every test has the same three steps:
    Arrange  open the page and prepare the data
    Act      do what the user does
    Assert   check what the user sees

`page` and `signed_in_page` are fixtures from conftest.py: a browser page that is not logged in, and one that is.

Login limit: the API allows 10 logins per window for one email (22 Dec 2026). So only tests about logging in use the
login form. The logout tests start from `signed_in_page`.
"""

import re

import pytest
from playwright.sync_api import Page, expect

from src.api.endpoints import API_BASE, Auth, UiRoutes
from src.data.factories import unknown_email
from src.pages.login_page import LoginPage
from src.utils.env import get_credentials
from src.utils.srs_gap import SrsGapError

# These markers apply to every test in this file.
pytestmark = [pytest.mark.ui, pytest.mark.p1]

WRONG_PASSWORD = "Wrong-Password-1!"
RATE_LIMITED = "Too many requests"

# The end of the page address. "/?$" means: an optional "/" and then nothing more.
HOME_URL = re.compile(r"/tickets/?$")
LOGIN_URL = re.compile(r"/tickets/login/?$")


# ---------- Helpers ----------


def record_requests(page: Page) -> list:
    """Return a list that collects every request the page sends from now on."""
    requests = []
    page.on("request", requests.append)
    return requests


def count_login_requests(requests: list) -> int:
    """Count how many of these requests are POST /auth/login."""
    count = 0
    for request in requests:
        if request.method == "POST" and request.url.endswith(API_BASE + Auth.LOGIN):
            count = count + 1
    return count


def get_login_error(login_page: LoginPage, email: str) -> str:
    """Log in with a wrong password and return the error message on the page."""
    login_page.goto()
    login_page.login(email, WRONG_PASSWORD)
    expect(login_page.login_error).to_be_visible()
    return login_page.login_error.text_content().strip()


def wait_until_menu_shows_email(page: Page, email: str) -> None:
    """Wait until the menu shows this email.

    The browser compares the text itself. With expect(...), a failure would print the email in the report.
    """
    page.wait_for_function(
        "email => document.querySelector('[data-testid=\"user-email-display\"]')?.textContent.trim() === email",
        arg=email,
        timeout=10_000,
    )


def wait_until_token_is_removed(page: Page) -> None:
    """Wait until the browser no longer stores the login token. The token itself is never read or printed."""
    page.wait_for_function("() => localStorage.getItem('tt_token') === null", timeout=10_000)


# ---------- FR-AUTH-01: login ----------


@pytest.mark.srs("FR-AUTH-01")
def test_fr_auth_01_should_land_on_tickets_and_show_account_email_when_credentials_are_valid(page: Page):
    """FR-AUTH-01 should land on /tickets with "Welcome back!" and show the account email when credentials are valid"""
    # Arrange
    email, password = get_credentials()
    login_page = LoginPage(page)
    login_page.goto()

    # Act
    login_page.login(email, password)

    # Assert
    expect(page).to_have_url(HOME_URL)
    expect(login_page.toast("Welcome back!")).to_be_visible()
    wait_until_menu_shows_email(page, email)


# ---------- FR-AUTH-02: error message ----------


@pytest.mark.srs("FR-AUTH-02")
@pytest.mark.annotation(
    "srs-gap",
    "Possible defect or SRS gap (SRS §6.3 #1–3, arch §8.3 D1–D3). Live API 22 Dec 2026: wrong password → 400 "
    '"Invalid credentials"; unknown email → 404 "User not found", and the UI turns the 404 into '
    '"No account found for this email…".',
)
@pytest.mark.xfail(
    raises=SrsGapError,
    strict=True,
    reason="Known difference: wrong password and unknown email show different messages (possible defect or SRS gap).",
)
def test_fr_auth_02_should_show_same_message_when_password_is_wrong_or_email_is_unknown(page: Page):
    """FR-AUTH-02 should show the same generic message when the password is wrong or the email is unknown"""
    # Arrange
    known_email = get_credentials().email
    login_page = LoginPage(page)

    # Act: try to log in twice and remember both messages
    wrong_password_message = get_login_error(login_page, known_email)
    unknown_email_message = get_login_error(login_page, unknown_email())

    # Assert: first make sure that we did not reach the login limit. That would be a real failure.
    assert wrong_password_message != RATE_LIMITED, "wrong-password attempt was not rate-limited (API-15)"
    assert unknown_email_message != RATE_LIMITED, "unknown-email attempt was not rate-limited (API-15)"

    # Assert: the SRS wants the same message. We know that the app differs, so this is the expected failure (xfail).
    if unknown_email_message != wrong_password_message:
        raise SrsGapError("unknown email shows a different message from a wrong password")


@pytest.mark.srs("FR-AUTH-02")
@pytest.mark.annotation("check", 'arch §8.3 D1: a manual check reported "incorrect email" for a wrong password.')
def test_fr_auth_02_should_not_name_email_or_password_field_when_password_is_wrong(page: Page):
    """FR-AUTH-02 should not name the email or password field when the password is wrong"""
    # Arrange
    email = get_credentials().email
    login_page = LoginPage(page)
    login_page.goto()

    # Act
    login_page.login(email, WRONG_PASSWORD)

    # Assert: the message contains neither "email" nor "password", in capital or small letters
    expect(login_page.login_error).to_be_visible()
    expect(login_page.login_error).not_to_have_text(re.compile(r"email|password", re.IGNORECASE))


# ---------- FR-AUTH-03: checks before anything is sent ----------


@pytest.mark.srs("FR-AUTH-03")
def test_fr_auth_03_should_show_error_and_send_no_request_when_email_is_invalid(page: Page):
    """FR-AUTH-03 should show "Enter a valid email" and send no login request when the email is invalid"""
    # Arrange
    login_page = LoginPage(page)
    requests = record_requests(page)
    login_page.goto()

    # Act: log in with an incomplete email
    login_page.login("user@", "Some-Password-1!")

    # Assert: the page checks the form before it sends anything, so once the error shows we can count the requests
    expect(login_page.email_error).to_be_visible()
    assert count_login_requests(requests) == 0, "POST /auth/login requests"


@pytest.mark.srs("FR-AUTH-03")
def test_fr_auth_03_should_show_error_and_send_no_request_when_password_is_empty(page: Page):
    """FR-AUTH-03 should show "Password is required" and send no login request when the password is empty"""
    # Arrange
    login_page = LoginPage(page)
    requests = record_requests(page)
    login_page.goto()

    # Act: log in without a password
    login_page.login(unknown_email(), "")

    # Assert
    expect(login_page.password_error).to_be_visible()
    assert count_login_requests(requests) == 0, "POST /auth/login requests"


# ---------- FR-AUTH-04: logout ----------
# Logging out only clears the login in this browser; no request is sent to the API.
# So these tests can't break the login that the other tests share.


@pytest.mark.srs("FR-AUTH-04")
def test_fr_auth_04_should_return_to_login_and_remove_token_when_user_logs_out(signed_in_page: Page):
    """FR-AUTH-04 should return to the login page with "You have been logged out" and remove tt_token when the user logs out"""
    # Arrange: open the home page while signed in
    page = signed_in_page
    login_page = LoginPage(page)
    page.goto(UiRoutes.HOME)
    expect(page).to_have_url(HOME_URL)

    # Act
    page.get_by_role("button", name="Logout").click()

    # Assert
    expect(page).to_have_url(LOGIN_URL)
    expect(login_page.toast("You have been logged out")).to_be_visible()
    wait_until_token_is_removed(page)


@pytest.mark.srs("FR-AUTH-04")
@pytest.mark.annotation("verify", "SRS marks the Back behaviour [verify].")
def test_fr_auth_04_should_end_on_login_page_when_user_presses_back_after_logout(signed_in_page: Page):
    """FR-AUTH-04 should end on the login page when the user presses Back after logging out"""
    # Arrange: open the home page while signed in, then log out
    page = signed_in_page
    login_page = LoginPage(page)
    page.goto(UiRoutes.HOME)
    expect(page).to_have_url(HOME_URL)
    page.get_by_role("button", name="Logout").click()
    expect(page).to_have_url(LOGIN_URL)

    # Act: press the browser's Back button
    page.go_back()

    # Assert
    expect(page).to_have_url(LOGIN_URL)
    expect(login_page.sign_in_button).to_be_visible()
