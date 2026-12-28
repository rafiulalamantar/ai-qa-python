"""API tests for the ShopSphere cart. Test cases TC-S16, TC-S17 and TC-S25 in docs/shopsphere/test-plan.md.

The fixture `empty_cart` empties the cart before and after a test.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response
"""

import pytest

from src.api.shop_api_client import ShopApiClient

pytestmark = [pytest.mark.api, pytest.mark.p1]

# Two products of the catalogue, and one that does not exist.
PRODUCT_A = "1"
PRODUCT_B = "2"
UNKNOWN_PRODUCT = "999999"


# ---------- Helpers ----------


def get_quantities(client: ShopApiClient) -> dict:
    """The cart as {product id: quantity}, e.g. {"1": 2}."""
    response = client.get_cart()
    assert response.status == 200, "read the cart"

    quantities = {}
    for product in response.json()["products"]:
        quantities[product["_id"]] = product["quantity"]
    return quantities


# ---------- TC-S16: add and count ----------


@pytest.mark.srs("API-SHOP-10")
@pytest.mark.srs("FR-SHOP-CART-01")
def test_api_shop_10_should_return_new_count_when_product_is_added(empty_cart, shop_api: ShopApiClient):
    """API-SHOP-10 should confirm and return the new count when a product is added"""
    # Act
    response = shop_api.add_to_cart(PRODUCT_A)

    # Assert
    assert response.status == 200
    assert response.json() == {"message": "Product Added To Cart", "count": 1}


@pytest.mark.srs("API-SHOP-10")
@pytest.mark.srs("FR-SHOP-CART-02")
def test_api_shop_10_should_raise_quantity_when_same_product_is_added_again(empty_cart, shop_api: ShopApiClient):
    """API-SHOP-10 should keep one line and raise its quantity when the same product is added again"""
    # Act
    shop_api.add_to_cart(PRODUCT_A)
    shop_api.add_to_cart(PRODUCT_A)

    # Assert
    assert get_quantities(shop_api) == {PRODUCT_A: 2}


@pytest.mark.srs("API-SHOP-11")
def test_api_shop_11_should_count_units_on_both_endpoints_when_cart_has_two_products(
    empty_cart, shop_api: ShopApiClient
):
    """API-SHOP-11 should return the number of units, the same on both endpoints, when the cart has two products"""
    # Arrange: 2 units of one product and 1 of another make 3 units
    shop_api.add_to_cart(PRODUCT_A)
    shop_api.add_to_cart(PRODUCT_A)
    shop_api.add_to_cart(PRODUCT_B)

    # Act
    count_in_cart = shop_api.get_cart().json()["count"]
    count_alone = shop_api.get_cart_count().json()["count"]

    # Assert
    assert count_in_cart == 3
    assert count_alone == 3


@pytest.mark.srs("API-SHOP-10")
def test_api_shop_10_should_return_422_and_keep_cart_when_product_is_unknown(empty_cart, shop_api: ShopApiClient):
    """API-SHOP-10 should return 422 and leave the cart unchanged when the product is unknown"""
    # Arrange
    shop_api.add_to_cart(PRODUCT_A)

    # Act
    response = shop_api.add_to_cart(UNKNOWN_PRODUCT)

    # Assert
    assert response.status == 422
    assert get_quantities(shop_api) == {PRODUCT_A: 1}


@pytest.mark.srs("API-SHOP-10")
def test_api_shop_10_should_return_422_and_keep_cart_when_product_is_missing(empty_cart, shop_api: ShopApiClient):
    """API-SHOP-10 should return 422 and leave the cart unchanged when the body has no product"""
    # Act
    response = shop_api.send_add_to_cart({})

    # Assert
    assert response.status == 422
    assert get_quantities(shop_api) == {}


# ---------- TC-S17: remove ----------


@pytest.mark.srs("API-SHOP-12")
@pytest.mark.srs("FR-SHOP-CART-04")
def test_api_shop_12_should_remove_whole_line_when_quantity_is_two(empty_cart, shop_api: ShopApiClient):
    """API-SHOP-12 should remove the whole line, and nothing else, when its quantity is 2"""
    # Arrange
    shop_api.add_to_cart(PRODUCT_A)
    shop_api.add_to_cart(PRODUCT_A)
    shop_api.add_to_cart(PRODUCT_B)

    # Act
    response = shop_api.remove_from_cart(PRODUCT_A)

    # Assert
    assert response.status == 200
    assert get_quantities(shop_api) == {PRODUCT_B: 1}


@pytest.mark.srs("API-SHOP-12")
def test_api_shop_12_should_return_404_when_product_is_not_in_cart(empty_cart, shop_api: ShopApiClient):
    """API-SHOP-12 should return 404 when the product is not in the cart"""
    # Act
    response = shop_api.remove_from_cart(PRODUCT_A)

    # Assert
    assert response.status == 404


# ---------- TC-S25: private carts ----------


@pytest.mark.srs("API-SHOP-22")
@pytest.mark.srs("NFR-SHOP-SEC-01")
def test_api_shop_22_should_not_show_cart_when_other_user_reads_their_own(
    empty_cart, shop_api: ShopApiClient, shop_other_api: ShopApiClient
):
    """API-SHOP-22 should not show user A's products when user B reads their own cart"""
    # Arrange: only user A has something in the cart
    shop_api.add_to_cart(PRODUCT_A)

    # Act
    cart_of_b = get_quantities(shop_other_api)

    # Assert
    assert cart_of_b == {}


@pytest.mark.srs("API-SHOP-22")
@pytest.mark.srs("NFR-SHOP-SEC-01")
def test_api_shop_22_should_keep_cart_when_other_user_adds_and_removes_same_product(
    empty_cart, shop_api: ShopApiClient, shop_other_api: ShopApiClient
):
    """API-SHOP-22 should leave user A's cart unchanged when user B adds and removes the same product"""
    # Arrange
    shop_api.add_to_cart(PRODUCT_A)
    shop_api.add_to_cart(PRODUCT_A)

    # Act
    added = shop_other_api.add_to_cart(PRODUCT_A)
    removed = shop_other_api.remove_from_cart(PRODUCT_A)

    # Assert
    assert added.status == 200
    assert removed.status == 200
    assert get_quantities(shop_api) == {PRODUCT_A: 2}
    assert shop_api.get_cart_count().json()["count"] == 2
