"""API tests for ShopSphere error messages, harmful input and HTTPS. Test cases TC-S26 to TC-S28 in the test plan.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response
"""

import pytest
from playwright.sync_api import APIRequestContext

from src.api.endpoints import SHOP_API_BASE, ShopAuth, ShopRoutes
from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import new_shop_account
from src.utils.shop_helpers import order_body
from src.utils.srs_gap import SrsGapError

pytestmark = pytest.mark.api

UNKNOWN_PRODUCT = "999999"

# Words that show a stack trace, SQL or a file path.
INTERNAL_WORDS = ["exception", "stack trace", "sqlstate", "select *", ".php", "/var/", "vendor/"]

HARMFUL_TEXTS = [
    pytest.param("<script>alert(1)</script>", id="html"),
    pytest.param("' OR '1'='1' --", id="sql"),
]


# ---------- TC-S26: error messages ----------


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-21")
def test_api_shop_21_should_have_message_without_internal_details_when_request_fails(shop_api: ShopApiClient):
    """API-SHOP-21 should have a message, and no stack trace, SQL or file path, when a request fails"""
    # Act: one example of each kind of error
    responses = [
        shop_api.with_token("garbage").me(),  # 401
        shop_api.remove_from_cart(UNKNOWN_PRODUCT),  # 404
        shop_api.list_products({"minPrice": "abc"}),  # 422
        shop_api.create_order({"orders": []}),  # 422
    ]

    # Assert
    for response in responses:
        assert response.status in (401, 404, 422)
        assert response.json()["message"] != ""
        body = response.text().lower()
        for word in INTERNAL_WORDS:
            assert word not in body


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-21")
@pytest.mark.annotation("srs-gap", "Possible defect or SRS gap: SRS 6.2 #19, D3 in docs/shopsphere/defects.md.")
@pytest.mark.xfail(
    raises=SrsGapError, strict=True, reason="Known difference D3: the message shows an internal class name."
)
def test_api_shop_21_should_not_show_class_name_when_product_is_unknown(shop_api: ShopApiClient):
    """API-SHOP-21 should not show an internal class name when the product is unknown"""
    # Act
    response = shop_api.get_product(UNKNOWN_PRODUCT)

    # Assert
    assert response.status == 404
    if "App\\Models" in response.json()["message"]:
        raise SrsGapError("the message shows an internal class name")


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-21")
@pytest.mark.annotation("srs-gap", "Possible defect or SRS gap: SRS 6.2 #17, D4 in docs/shopsphere/defects.md.")
@pytest.mark.xfail(raises=SrsGapError, strict=True, reason="Known difference D4: a header shows the PHP version.")
def test_api_shop_21_should_not_show_server_version_in_headers(shop_api: ShopApiClient):
    """API-SHOP-21 should not show the server version in the response headers"""
    # Act
    response = shop_api.me()

    # Assert
    assert response.status == 200
    if "x-powered-by" in response.headers:
        raise SrsGapError("the X-Powered-By header shows the server version")


# ---------- TC-S27: harmful input ----------


@pytest.mark.p2
@pytest.mark.srs("NFR-SHOP-SEC-05")
@pytest.mark.parametrize("text", HARMFUL_TEXTS)
def test_nfr_shop_sec_05_should_find_no_products_when_search_text_is_harmful(shop_api: ShopApiClient, text: str):
    """NFR-SHOP-SEC-05 should treat the search as plain text, and find nothing, when it contains HTML or SQL"""
    # Act
    response = shop_api.list_products({"productName": text})

    # Assert
    assert response.status == 200
    assert response.json()["data"] == []


@pytest.mark.p2
@pytest.mark.srs("NFR-SHOP-SEC-05")
@pytest.mark.parametrize("text", HARMFUL_TEXTS)
def test_nfr_shop_sec_05_should_reject_coupon_when_text_is_harmful(shop_api: ShopApiClient, text: str):
    """NFR-SHOP-SEC-05 should reject the coupon normally when it contains HTML or SQL"""
    # Act
    response = shop_api.apply_coupon(text)

    # Assert
    assert response.status == 404


@pytest.mark.p2
@pytest.mark.srs("NFR-SHOP-SEC-05")
@pytest.mark.parametrize("text", HARMFUL_TEXTS)
def test_nfr_shop_sec_05_should_reject_order_when_country_is_harmful(empty_orders, shop_api: ShopApiClient, text: str):
    """NFR-SHOP-SEC-05 should reject the order normally when the country contains HTML or SQL"""
    # `empty_orders` deletes the order if the app accepts it by mistake.
    # Act
    response = shop_api.create_order(order_body(["1"], country=text))

    # Assert
    assert response.status == 422


@pytest.mark.p2
@pytest.mark.srs("NFR-SHOP-SEC-05")
@pytest.mark.parametrize("text", HARMFUL_TEXTS)
def test_nfr_shop_sec_05_should_not_crash_when_name_is_harmful(anon_shop_api: ShopApiClient, text: str):
    """NFR-SHOP-SEC-05 should answer without a server error when the first name contains HTML or SQL"""
    # Arrange: the weak password stops the registration, so this test creates no account
    account = new_shop_account()
    account["firstName"] = text
    account["userPassword"] = "weak"
    account["confirmPassword"] = "weak"

    # Act
    response = anon_shop_api.register(account)

    # Assert
    assert response.status == 422


# ---------- TC-S28: HTTPS ----------


@pytest.mark.p1
@pytest.mark.srs("NFR-SHOP-SEC-03")
def test_nfr_shop_sec_03_should_redirect_to_https_when_page_is_opened_with_http(
    api_request: APIRequestContext, base_url: str
):
    """NFR-SHOP-SEC-03 should redirect to https when the login page is opened with http"""
    # Arrange
    http_address = base_url.replace("https://", "http://") + ShopRoutes.LOGIN

    # Act: don't follow the redirect, so we can check it
    response = api_request.get(http_address, max_redirects=0)

    # Assert
    assert response.status == 308
    assert response.headers["location"].startswith("https://")


@pytest.mark.p1
@pytest.mark.srs("NFR-SHOP-SEC-03")
def test_nfr_shop_sec_03_should_redirect_to_https_when_api_is_called_with_http(
    api_request: APIRequestContext, base_url: str
):
    """NFR-SHOP-SEC-03 should redirect to https when the API is called with http"""
    # Arrange: no token, because http would send it unprotected
    http_address = base_url.replace("https://", "http://").rstrip("/") + SHOP_API_BASE + ShopAuth.ME

    # Act: don't follow the redirect, so we can check it
    response = api_request.get(http_address, max_redirects=0)

    # Assert
    assert response.status == 308
    assert response.headers["location"].startswith("https://")
