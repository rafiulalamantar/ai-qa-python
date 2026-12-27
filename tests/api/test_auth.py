"""API tests for register (API-01), login (API-02) and "you must be logged in" (API-03).

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response

`anon_api` and `api` are fixtures from conftest.py: an API client without a login, and one that is logged in.
"""

import pytest

from src.api.api_client import ApiClient
from src.data.factories import unknown_email
from src.utils.env import get_credentials

# These markers apply to every test in this file.
pytestmark = [pytest.mark.api, pytest.mark.p1]

WRONG_PASSWORD = "Wrong-Password-1!"
WRONG_TOKEN = "garbage"

# What the API answers when the token is missing or wrong.
UNAUTHORIZED = {"success": False, "error": "Unauthorized"}


# ---------- Helpers ----------


def is_number(value) -> bool:
    """True for 5 or 5.0, False for "5" or True."""
    return type(value) in (int, float)


def check_email_and_password_are_rejected(response) -> None:
    """Check for 400 "Validation failed", with a detail for the email and one for the password."""
    assert response.status == 400

    body = response.json()
    # Checked as True/False, so a failure does not print a token.
    has_token = "token" in body
    assert not has_token, "no token in the body"
    assert body["success"] is False
    assert body["error"] == "Validation failed"

    fields = []
    for detail in body.get("details") or []:
        fields.append(detail["field"])
    assert sorted(fields) == ["email", "password"]


# ---------- API-01: register ----------


@pytest.mark.srs("API-01")
def test_api_01_should_return_400_email_already_registered_when_email_is_registered(anon_api: ApiClient):
    """API-01 should return 400 "Email already registered" when the email is already registered"""
    # Arrange: an email that already has an account
    email = get_credentials().email
    account = {"email": email, "password": "Abcdef1!"}

    # Act
    response = anon_api.register(account)

    # Assert
    assert response.status == 400
    assert response.json() == {"success": False, "error": "Email already registered"}


@pytest.mark.srs("API-01")
def test_api_01_should_return_400_with_details_when_body_is_invalid(anon_api: ApiClient):
    """API-01 should return 400 with details for email and password when the body is invalid"""
    # Arrange: an email without "@" and a password that is too short
    account = {"email": "plainaddress", "password": "1"}

    # Act
    response = anon_api.register(account)

    # Assert
    check_email_and_password_are_rejected(response)


@pytest.mark.srs("API-01")
@pytest.mark.annotation(
    "blocked",
    "Creates a new account on the public site each run. Needs the owner's approval (CLAUDE.md: own account only).",
)
@pytest.mark.skip(reason="Waiting for approval to create throwaway accounts.")
def test_api_01_should_return_201_with_token_and_user_when_email_is_new():
    """API-01 should return 201 with a token and the user when the email is new"""


# ---------- API-02: login ----------


@pytest.mark.srs("API-02")
def test_api_02_should_return_200_with_token_and_user_when_credentials_are_valid(anon_api: ApiClient):
    """API-02 should return 200 with a token and the user when the credentials are valid"""
    # Arrange
    email, password = get_credentials()

    # Act
    response = anon_api.login({"email": email, "password": password})

    # Assert
    assert response.status == 200
    body = response.json()

    # pytest prints the values of a failed check. Checking True/False keeps the token and email out of the report.
    succeeded = body["success"] is True
    has_token = isinstance(body["token"], str) and len(body["token"]) > 0
    has_numeric_id = is_number(body["user"]["id"])
    email_matches = body["user"]["email"] == email

    assert succeeded, "success is true"
    assert has_token, "token is a non-empty string"
    assert has_numeric_id, "user.id is a number"
    assert email_matches, "user.email equals the login email"


@pytest.mark.srs("API-02")
def test_api_02_should_return_400_invalid_credentials_when_password_is_wrong(anon_api: ApiClient):
    """API-02 should return 400 "Invalid credentials" and no token when the password is wrong"""
    # Arrange: a real account with a wrong password
    email = get_credentials().email

    # Act
    response = anon_api.login({"email": email, "password": WRONG_PASSWORD})

    # Assert
    assert response.status == 400
    assert response.json() == {"success": False, "error": "Invalid credentials"}


@pytest.mark.srs("API-02")
@pytest.mark.annotation(
    "srs-gap",
    "API-02 expects this 404, but it conflicts with FR-AUTH-02 / NFR-SEC-04 (account enumeration). SRS §6.3 #3.",
)
def test_api_02_should_return_404_user_not_found_when_email_is_unknown(anon_api: ApiClient):
    """API-02 should return 404 "User not found" and no token when the email is unknown"""
    # Arrange: an email that has no account
    email = unknown_email()

    # Act
    response = anon_api.login({"email": email, "password": WRONG_PASSWORD})

    # Assert
    assert response.status == 404
    assert response.json() == {"success": False, "error": "User not found"}


@pytest.mark.srs("API-02")
def test_api_02_should_return_400_with_details_when_body_is_empty(anon_api: ApiClient):
    """API-02 should return 400 "Validation failed" with details for email and password when the body is empty"""
    # Act: log in without an email or a password
    response = anon_api.login({})

    # Assert
    check_email_and_password_are_rejected(response)


# ---------- API-03: a valid token is required ----------


@pytest.mark.srs("API-03")
def test_api_03_should_return_401_when_auth_me_is_sent_without_token(anon_api: ApiClient):
    """API-03 should return 401 Unauthorized when GET /auth/me is sent without a token"""
    # Act
    response = anon_api.me()

    # Assert
    assert response.status == 401
    assert response.json() == UNAUTHORIZED


@pytest.mark.srs("API-03")
def test_api_03_should_return_401_when_auth_me_is_sent_with_malformed_token(anon_api: ApiClient):
    """API-03 should return 401 Unauthorized when GET /auth/me is sent with a malformed token"""
    # Arrange
    api_with_wrong_token = anon_api.with_token(WRONG_TOKEN)

    # Act
    response = api_with_wrong_token.me()

    # Assert
    assert response.status == 401
    assert response.json() == UNAUTHORIZED


@pytest.mark.srs("API-03")
def test_api_03_should_return_401_when_events_is_sent_without_token(anon_api: ApiClient):
    """API-03 should return 401 Unauthorized when GET /events is sent without a token"""
    # Act
    response = anon_api.list_events({"limit": 1})

    # Assert
    assert response.status == 401
    assert response.json() == UNAUTHORIZED


@pytest.mark.srs("API-03")
def test_api_03_should_return_401_when_events_is_sent_with_malformed_token(anon_api: ApiClient):
    """API-03 should return 401 Unauthorized when GET /events is sent with a malformed token"""
    # Arrange
    api_with_wrong_token = anon_api.with_token(WRONG_TOKEN)

    # Act
    response = api_with_wrong_token.list_events({"limit": 1})

    # Assert
    assert response.status == 401
    assert response.json() == UNAUTHORIZED


@pytest.mark.srs("API-03")
def test_api_03_should_return_200_with_user_id_and_email_when_token_is_valid(api: ApiClient):
    """API-03 should return 200 with userId and email when GET /auth/me is sent with a valid token"""
    # Arrange: `api` is already logged in with this account
    email = get_credentials().email

    # Act
    response = api.me()

    # Assert
    assert response.status == 200
    user = response.json()["user"]

    has_numeric_id = is_number(user["userId"])
    email_matches = user["email"] == email
    assert has_numeric_id, "user.userId is a number"
    assert email_matches, "user.email equals the account email"
