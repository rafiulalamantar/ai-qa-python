"""API tests for the ShopSphere password reset (API-SHOP-07). Test cases TC-S09 and TC-S10 in the test plan.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response

The site accepts only 30 register, login and reset requests per minute in total, and 10 per email.
Creating the account of a worker already uses 2 of them. See "Limits" in docs/shopsphere/test-architecture.md.
"""

import pytest

from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import ShopUser, another_mobile, random_mobile, reset_data, shop_email, strong_password
from src.utils.shop_helpers import can_log_in

pytestmark = pytest.mark.api

WRONG_PASSWORD = "Wrong-Password-1!"


# ---------- TC-S09 and TC-S10: password reset ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-07")
@pytest.mark.srs("FR-SHOP-PWD-01")
def test_api_shop_07_should_replace_password_and_end_logins_when_email_and_phone_match(
    anon_shop_api: ShopApiClient, own_shop_user: ShopUser
):
    """API-SHOP-07 should replace the password and end earlier logins when the email and phone number match"""
    # Arrange: an account of its own, because this test changes the password
    new_password = strong_password()
    body = reset_data(own_shop_user.email, own_shop_user.mobile, new_password)

    # Act
    response = anon_shop_api.reset_password(body)

    # Assert
    assert response.status == 200
    assert response.json()["message"] == "Password Changed Successfully"
    assert anon_shop_api.with_token(own_shop_user.token).me().status == 401, "the earlier login has ended"
    assert not can_log_in(anon_shop_api, own_shop_user.email, own_shop_user.password), "the old password is refused"
    assert can_log_in(anon_shop_api, own_shop_user.email, new_password), "the new password works"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-07")
@pytest.mark.srs("FR-SHOP-PWD-02")
def test_api_shop_07_should_return_404_and_keep_password_when_phone_does_not_match(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-07 should return 404 and keep the old password when the phone number is not the account's"""
    # Arrange
    wrong_mobile = another_mobile(shop_user.mobile)
    body = reset_data(shop_user.email, wrong_mobile, strong_password())

    # Act
    response = anon_shop_api.reset_password(body)

    # Assert
    assert response.status == 404
    assert response.json()["message"] == "No account matches this email and mobile number."
    assert can_log_in(anon_shop_api, shop_user.email, shop_user.password), "the old password still works"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-07")
@pytest.mark.srs("FR-SHOP-PWD-03")
@pytest.mark.parametrize(
    "field, wrong_value",
    [
        pytest.param("userEmail", "", id="no email"),
        pytest.param("userMobile", "", id="no phone"),
        pytest.param("userMobile", "912345678", id="phone with 9 digits"),
        pytest.param("confirmPassword", WRONG_PASSWORD, id="different passwords"),
    ],
)
def test_api_shop_07_should_return_422_for_field_when_value_is_invalid(
    anon_shop_api: ShopApiClient, field: str, wrong_value: str
):
    """API-SHOP-07 should return 422 with an error for only that field when its value is missing or invalid"""
    # Arrange: a made-up account is enough, because the data is checked first
    body = reset_data(shop_email(), random_mobile(), strong_password())
    body[field] = wrong_value

    # Act
    response = anon_shop_api.reset_password(body)

    # Assert
    assert response.status == 422
    assert list(response.json()["errors"]) == [field]


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-07")
@pytest.mark.srs("FR-SHOP-PWD-03")
def test_api_shop_07_should_return_422_and_keep_password_when_new_password_is_weak(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-07 should return 422 and keep the old password when the new password is weak"""
    # Arrange: the email and phone are right, so only the weak password can stop the reset
    body = reset_data(shop_user.email, shop_user.mobile, "abcdef1!")

    # Act
    response = anon_shop_api.reset_password(body)

    # Assert
    assert response.status == 422
    assert list(response.json()["errors"]) == ["userPassword"]
    assert can_log_in(anon_shop_api, shop_user.email, shop_user.password), "the old password still works"
