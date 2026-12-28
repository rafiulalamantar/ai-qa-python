"""API tests for ShopSphere registration (API-SHOP-01). Test cases TC-S01 to TC-S03 in docs/shopsphere/test-plan.md.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response

The site accepts only 30 register, login and reset requests per minute in total, and 10 per email.
Creating the account of a worker already uses 2 of them. See "Limits" in docs/shopsphere/test-architecture.md.
"""

import pytest

from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import ShopUser, new_shop_account, strong_password
from src.utils.shop_helpers import can_log_in

pytestmark = pytest.mark.api

# Registration data that must be rejected: the field and its wrong value.
INVALID_ACCOUNT_FIELDS = [
    pytest.param("firstName", "", id="no first name"),
    pytest.param("lastName", "", id="no last name"),
    pytest.param("userEmail", "", id="no email"),
    pytest.param("userEmail", "plainaddress", id="email without @"),
    pytest.param("userMobile", "", id="no phone"),
    pytest.param("userMobile", "912345678", id="phone with 9 digits"),
    pytest.param("userMobile", "91234567890", id="phone with 11 digits"),
]

# One password for each broken rule of FR-SHOP-REG-04.
WEAK_PASSWORDS = [
    pytest.param("", id="empty"),
    pytest.param("Abc1!xy", id="7 characters"),
    pytest.param("abcdef1!", id="no upper case"),
    pytest.param("ABCDEF1!", id="no lower case"),
    pytest.param("Abcdefg!", id="no number"),
    pytest.param("Abcdefg1", id="no symbol"),
]


# ---------- TC-S01 to TC-S03: register ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-01")
@pytest.mark.srs("FR-SHOP-REG-01")
@pytest.mark.srs("FR-SHOP-REG-06")
def test_api_shop_01_should_create_account_that_can_log_in_when_data_is_valid(anon_shop_api: ShopApiClient):
    """API-SHOP-01 should create an account that can log in when the data is valid, without occupation and gender"""
    # Arrange
    account = new_shop_account()

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 201
    assert response.json()["message"] == "Registered Successfully"
    assert can_log_in(anon_shop_api, account["userEmail"], account["userPassword"]), "the new account can log in"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-01")
@pytest.mark.srs("FR-SHOP-REG-03")
def test_api_shop_01_should_return_400_and_keep_account_when_email_exists(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-01 should return 400 and leave the existing account unchanged when the email is already registered"""
    # Arrange: new data, but with the email of an existing account
    account = new_shop_account()
    account["userEmail"] = shop_user.email

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 400
    assert response.json()["message"] == "User already exists with this Email Id!"
    assert can_log_in(anon_shop_api, shop_user.email, shop_user.password), "the old password still works"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-01")
@pytest.mark.srs("FR-SHOP-REG-03")
def test_api_shop_01_should_return_400_when_email_exists_in_upper_case(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-01 should return 400 when the email is already registered, but typed in upper case"""
    # Arrange
    account = new_shop_account()
    account["userEmail"] = shop_user.email.upper()

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 400
    assert response.json()["message"] == "User already exists with this Email Id!"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-01")
@pytest.mark.parametrize("field, wrong_value", INVALID_ACCOUNT_FIELDS)
def test_api_shop_01_should_return_422_for_field_when_value_is_invalid(
    anon_shop_api: ShopApiClient, field: str, wrong_value: str
):
    """API-SHOP-01 should return 422 with an error for only that field when its value is missing or invalid"""
    # Arrange
    account = new_shop_account()
    account[field] = wrong_value

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 422
    assert list(response.json()["errors"]) == [field]


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-01")
@pytest.mark.srs("FR-SHOP-REG-04")
@pytest.mark.parametrize("weak_password", WEAK_PASSWORDS)
def test_api_shop_01_should_return_422_for_password_when_it_is_weak(anon_shop_api: ShopApiClient, weak_password: str):
    """API-SHOP-01 should return 422 with a password error when the password breaks one of the rules"""
    # Arrange
    account = new_shop_account()
    account["userPassword"] = weak_password
    account["confirmPassword"] = weak_password

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 422
    assert "userPassword" in response.json()["errors"]


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-01")
@pytest.mark.srs("FR-SHOP-REG-05")
def test_api_shop_01_should_return_422_when_passwords_are_different(anon_shop_api: ShopApiClient):
    """API-SHOP-01 should return 422 when the password and its confirmation are different"""
    # Arrange
    account = new_shop_account()
    account["confirmPassword"] = strong_password()

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 422
    messages = response.json()["errors"]["confirmPassword"]
    assert messages == ["Password and Confirm Password must match with each other."]
