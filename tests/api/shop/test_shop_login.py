"""API tests for ShopSphere login, token and logout. Test cases TC-S04 to TC-S08 in docs/shopsphere/test-plan.md.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response

The site accepts only 30 register, login and reset requests per minute in total, and 10 per email.
Creating the account of a worker already uses 2 of them. See "Limits" in docs/shopsphere/test-architecture.md.
"""

import pytest

from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import ShopUser, shop_email

pytestmark = pytest.mark.api

WRONG_PASSWORD = "Wrong-Password-1!"
WRONG_TOKEN = "garbage"
UNAUTHENTICATED = {"message": "Unauthenticated."}

# Every request that needs a login: the ShopApiClient method and its arguments.
PROTECTED_REQUESTS = [
    ("me", []),
    ("logout", []),
    ("list_products", []),
    ("get_product", ["1"]),
    ("add_to_cart", ["1"]),
    ("get_cart", []),
    ("get_cart_count", []),
    ("remove_from_cart", ["1"]),
    ("apply_coupon", ["PRACTICE10"]),
    ("create_order", [{"orders": [{"country": "Bangladesh", "productOrderedId": 1}]}]),
    ("list_orders", ["1"]),
    ("get_order", ["1"]),
    ("delete_order", ["1"]),
    ("download_csv", []),
]


# ---------- Helpers ----------


def has_token(response) -> bool:
    """True if the response body contains a token. A failed check then shows True or False, never the token."""
    return bool(response.json().get("token"))


# ---------- TC-S04 and TC-S05: login ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-02")
def test_api_shop_02_should_return_token_and_user_id_when_credentials_are_valid(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-02 should return 200 with a token, the user id and a message when the credentials are valid"""
    # Act
    response = anon_shop_api.login(shop_user.email, shop_user.password)

    # Assert
    assert response.status == 200
    assert has_token(response), "the body has a token"
    body = response.json()
    assert body["userId"] == shop_user.user_id
    assert body["message"] == "Login Successfully"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-02")
def test_api_shop_02_should_log_in_same_user_when_email_is_in_upper_case(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-02 should log in the same user when the email is typed in upper case"""
    # Act
    response = anon_shop_api.login(shop_user.email.upper(), shop_user.password)

    # Assert
    assert response.status == 200
    assert response.json()["userId"] == shop_user.user_id


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-02")
@pytest.mark.srs("FR-SHOP-AUTH-02")
def test_api_shop_02_should_return_same_401_when_password_is_wrong_or_email_is_unknown(
    anon_shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-02 should return the same 401 and no token when the password is wrong or the email is unknown"""
    # Act
    wrong_password = anon_shop_api.login(shop_user.email, WRONG_PASSWORD)
    unknown_user = anon_shop_api.login(shop_email(), WRONG_PASSWORD)

    # Assert
    assert wrong_password.status == 401
    assert unknown_user.status == 401
    assert not has_token(wrong_password), "no token for a wrong password"
    assert not has_token(unknown_user), "no token for an unknown email"
    assert wrong_password.json()["message"] == "Incorrect email or password."
    assert unknown_user.json()["message"] == "Incorrect email or password."


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-02")
def test_api_shop_02_should_return_422_when_body_is_empty(anon_shop_api: ShopApiClient):
    """API-SHOP-02 should return 422 with errors for email and password, and no token, when the body is empty"""
    # Act
    response = anon_shop_api.send_login({})

    # Assert
    assert response.status == 422
    assert not has_token(response), "no token"
    assert sorted(response.json()["errors"]) == ["userEmail", "userPassword"]


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-02")
def test_api_shop_02_should_return_422_when_email_is_badly_formed(anon_shop_api: ShopApiClient):
    """API-SHOP-02 should return 422 with an error for the email, and no token, when the email is badly formed"""
    # Act
    response = anon_shop_api.login("plainaddress", WRONG_PASSWORD)

    # Assert
    assert response.status == 422
    assert not has_token(response), "no token"
    assert list(response.json()["errors"]) == ["userEmail"]


# ---------- TC-S06 and TC-S07: token ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-03")
@pytest.mark.parametrize("method_name, arguments", PROTECTED_REQUESTS)
def test_api_shop_03_should_return_401_when_token_is_missing(
    anon_shop_api: ShopApiClient, method_name: str, arguments: list
):
    """API-SHOP-03 should return 401 on every protected endpoint when the token is missing"""
    # Arrange
    send_request = getattr(anon_shop_api, method_name)

    # Act
    response = send_request(*arguments)

    # Assert
    assert response.status == 401
    assert response.json() == UNAUTHENTICATED


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-03")
@pytest.mark.parametrize("method_name, arguments", PROTECTED_REQUESTS)
def test_api_shop_03_should_return_401_when_token_is_invalid(
    anon_shop_api: ShopApiClient, method_name: str, arguments: list
):
    """API-SHOP-03 should return 401 on every protected endpoint when the token is invalid"""
    # Arrange
    api_with_wrong_token = anon_shop_api.with_token(WRONG_TOKEN)
    send_request = getattr(api_with_wrong_token, method_name)

    # Act
    response = send_request(*arguments)

    # Assert
    assert response.status == 401
    assert response.json() == UNAUTHENTICATED


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-05")
def test_api_shop_05_should_return_only_user_fields_when_token_is_valid(shop_api: ShopApiClient, shop_user: ShopUser):
    """API-SHOP-05 should return the 4 user fields and no password data when the token is valid"""
    # Act
    response = shop_api.me()

    # Assert
    assert response.status == 200
    body = response.json()
    assert sorted(body) == ["firstName", "lastName", "userEmail", "userId"]
    assert body["userId"] == shop_user.user_id
    assert body["userEmail"] == shop_user.email


@pytest.mark.p3
@pytest.mark.srs("API-SHOP-04")
def test_api_shop_04_should_give_same_result_when_token_is_sent_without_bearer(shop_api: ShopApiClient):
    """API-SHOP-04 should give the same result when the token is sent with or without the word Bearer"""
    # Act
    with_bearer = shop_api.me()
    without_bearer = shop_api.me_with_bare_token()

    # Assert
    assert with_bearer.status == 200
    assert without_bearer.status == 200
    assert without_bearer.json() == with_bearer.json()


# ---------- TC-S08: logout ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-06")
@pytest.mark.srs("FR-SHOP-AUTH-06")
def test_api_shop_06_should_end_only_this_token_when_user_logs_out(shop_api: ShopApiClient, shop_user: ShopUser):
    """API-SHOP-06 should end this token, but not another login of the same account, when the user logs out"""
    # Arrange: a second login. The other tests need the token of shop_api, so we don't log that one out.
    login = shop_api.login(shop_user.email, shop_user.password)
    second_login = shop_api.with_token(login.json()["token"])
    assert second_login.me().status == 200, "the second login works"

    # Act
    response = second_login.logout()

    # Assert
    assert response.status == 200
    assert response.json()["message"] == "Logout Successfully"
    assert second_login.me().status == 401, "the logged-out token"
    assert shop_api.me().status == 200, "the other login"
