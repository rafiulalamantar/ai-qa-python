"""API tests for the ShopSphere attempt limits. Test cases TC-S11 and TC-S12 in docs/shopsphere/test-plan.md.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response

The site accepts only 30 register, login and reset requests per minute in total, and 10 per email.
Creating the account of a worker already uses 2 of them. See "Limits" in docs/shopsphere/test-architecture.md.
"""

import pytest

from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import ShopUser, another_mobile, reset_data, shop_email, strong_password

pytestmark = pytest.mark.api

WRONG_PASSWORD = "Wrong-Password-1!"
ALLOWED_ATTEMPTS = 10  # per minute for one email (API-SHOP-20, FR-SHOP-PWD-04)
ATTEMPTS_TO_CREATE_ACCOUNT = 2  # register and login count for the same limit


# ---------- TC-S11 and TC-S12: limits ----------


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-20")
def test_api_shop_20_should_return_429_when_eleventh_login_is_sent_in_one_minute(anon_shop_api: ShopApiClient):
    """API-SHOP-20 should return 429 with Retry-After when the 11th login for one email is sent in one minute"""
    # Arrange: use up the allowed attempts. A made-up email, so no real account is blocked.
    email = shop_email()
    for _ in range(ALLOWED_ATTEMPTS):
        response = anon_shop_api.login(email, WRONG_PASSWORD)
        assert response.status == 401, "an allowed attempt"

    # Act
    response = anon_shop_api.login(email, WRONG_PASSWORD)

    # Assert
    assert response.status == 429
    assert response.json()["message"] == "Too Many Attempts."
    seconds_to_wait = int(response.headers["retry-after"])
    assert 0 < seconds_to_wait <= 60


@pytest.mark.p2
@pytest.mark.srs("FR-SHOP-PWD-04")
def test_fr_shop_pwd_04_should_return_429_when_eleventh_wrong_reset_is_sent_in_one_minute(
    anon_shop_api: ShopApiClient, own_shop_user: ShopUser
):
    """FR-SHOP-PWD-04 should return 429 when the 11th wrong password reset for one email is sent in one minute"""
    # Arrange: use up the allowed attempts with a wrong phone number
    wrong_mobile = another_mobile(own_shop_user.mobile)
    body = reset_data(own_shop_user.email, wrong_mobile, strong_password())
    statuses = []
    for _ in range(ALLOWED_ATTEMPTS):
        response = anon_shop_api.reset_password(body)
        statuses.append(response.status)

    # The last 2 may already be refused, because creating the account used 2 attempts of this email.
    attempts_left = ALLOWED_ATTEMPTS - ATTEMPTS_TO_CREATE_ACCOUNT
    assert statuses[:attempts_left] == [404] * attempts_left, "the allowed attempts"
    assert set(statuses) <= {404, 429}, "a wrong attempt is never accepted"

    # Act
    response = anon_shop_api.reset_password(body)

    # Assert
    assert response.status == 429
    assert response.json()["message"] == "Too Many Attempts."

    # Assert: another email is not refused, so this was the limit for one email and not the limit of the whole site
    other_body = reset_data(shop_email(), wrong_mobile, strong_password())
    assert anon_shop_api.reset_password(other_body).status == 404, "another email can still try"
