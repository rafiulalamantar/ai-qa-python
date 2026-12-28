"""API tests for ShopSphere coupons and orders. Test cases TC-S18 to TC-S24 in docs/shopsphere/test-plan.md.

The fixture `empty_orders` deletes the orders of the account before and after a test.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response
"""

import csv
import io

import pytest

from src.api.shop_api_client import ShopApiClient
from src.data.shop_factories import ShopUser
from src.utils.shop_helpers import create_orders, get_order_ids, order_body

pytestmark = pytest.mark.api

# Two products of the catalogue, and one that does not exist.
PRODUCT_A = "1"
PRODUCT_B = "2"
UNKNOWN_PRODUCT = "999999"
UNKNOWN_ORDER = "ffffffffffffffffffffffff"

# Coupon codes and their discount in percent.
VALID_COUPONS = [("PRACTICE10", 10), ("QA25", 25), ("FREESHIP", 5)]

# Orders that must be refused. "one valid, one unknown product" checks that nothing at all is ordered.
INVALID_ORDERS = [
    pytest.param(order_body([UNKNOWN_PRODUCT]), id="unknown product"),
    pytest.param(order_body([PRODUCT_A, UNKNOWN_PRODUCT]), id="one valid, one unknown product"),
    pytest.param(order_body([PRODUCT_A], country="Atlantis"), id="unknown country"),
    pytest.param({"orders": [{"productOrderedId": int(PRODUCT_A)}]}, id="no country"),
    pytest.param({"orders": []}, id="no orders"),
    pytest.param(order_body([PRODUCT_A], coupon="NOPE"), id="unknown coupon"),
    pytest.param(order_body([PRODUCT_A], coupon="EXPIRED50"), id="expired coupon"),
]


# ---------- Helpers ----------


def get_catalogue_price(client: ShopApiClient, product_id: str) -> float:
    """The price of a product today."""
    response = client.get_product(product_id)
    assert response.status == 200, "read the product"
    return response.json()["data"]["productPrice"]


def get_order_price(client: ShopApiClient, order_id: str) -> float:
    """The price that was charged for an order."""
    response = client.get_order(order_id)
    assert response.status == 200, "read the order"
    return response.json()["data"]["orderPrice"]


def get_csv_order_ids(client: ShopApiClient) -> list:
    """The order ids in the CSV file of this user, sorted."""
    response = client.download_csv()
    assert response.status == 200, "download the CSV"

    order_ids = []
    for row in csv.DictReader(io.StringIO(response.text())):
        order_ids.append(row["Order Id"])
    return sorted(order_ids)


# ---------- TC-S18: coupons ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-13")
@pytest.mark.parametrize("code, percent", VALID_COUPONS)
def test_api_shop_13_should_return_discount_when_coupon_is_valid(shop_api: ShopApiClient, code: str, percent: int):
    """API-SHOP-13 should return the discount in percent when the coupon is valid"""
    # Act
    response = shop_api.apply_coupon(code)

    # Assert
    assert response.status == 200
    assert response.json()["discountPercent"] == percent


@pytest.mark.p1
@pytest.mark.srs("FR-SHOP-CHK-03")
def test_fr_shop_chk_03_should_accept_coupon_when_it_is_in_lower_case(shop_api: ShopApiClient):
    """FR-SHOP-CHK-03 should accept a coupon when it is typed in lower case"""
    # Act
    response = shop_api.apply_coupon("practice10")

    # Assert
    assert response.status == 200
    assert response.json()["discountPercent"] == 10


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-13")
@pytest.mark.parametrize("code", ["EXPIRED50", "NOPE"])
def test_api_shop_13_should_return_404_when_coupon_is_expired_or_unknown(shop_api: ShopApiClient, code: str):
    """API-SHOP-13 should return 404 "Invalid Coupon" when the coupon is expired or unknown"""
    # Act
    response = shop_api.apply_coupon(code)

    # Assert
    assert response.status == 404
    assert response.json()["message"] == "Invalid Coupon"


# ---------- TC-S19 and TC-S20: create orders ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-14")
def test_api_shop_14_should_create_one_order_per_item_when_request_is_valid(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-14 should create one order for each item when the request is valid"""
    # Act: 2 units of one product and 1 of another
    response = shop_api.create_order(order_body([PRODUCT_A, PRODUCT_A, PRODUCT_B]))

    # Assert
    assert response.status == 201
    new_ids = response.json()["orders"]
    assert len(new_ids) == 3
    assert sorted(get_order_ids(shop_api, shop_user.user_id)) == sorted(new_ids)


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-14")
@pytest.mark.parametrize("body", INVALID_ORDERS)
def test_api_shop_14_should_return_422_and_create_nothing_when_request_is_invalid(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser, body: dict
):
    """API-SHOP-14 should return 422 and create no order when any part of the request is invalid"""
    # Act
    response = shop_api.create_order(body)

    # Assert
    assert response.status == 422
    assert get_order_ids(shop_api, shop_user.user_id) == []


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-14")
def test_api_shop_14_should_create_two_sets_when_same_request_is_sent_twice(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-14 should create two sets of orders when the same request is sent twice"""
    # Act
    first_ids = create_orders(shop_api, [PRODUCT_A])
    second_ids = create_orders(shop_api, [PRODUCT_A])

    # Assert
    assert first_ids != second_ids
    assert len(get_order_ids(shop_api, shop_user.user_id)) == 2


# ---------- TC-S21: price ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-15")
def test_api_shop_15_should_charge_catalogue_price_when_there_is_no_coupon(empty_orders, shop_api: ShopApiClient):
    """API-SHOP-15 should charge the catalogue price when there is no coupon"""
    # Arrange
    catalogue_price = get_catalogue_price(shop_api, PRODUCT_A)

    # Act
    order_ids = create_orders(shop_api, [PRODUCT_A])

    # Assert
    assert get_order_price(shop_api, order_ids[0]) == catalogue_price


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-15")
@pytest.mark.srs("FR-SHOP-CHK-03")
@pytest.mark.parametrize("code, percent", VALID_COUPONS)
def test_api_shop_15_should_lower_every_order_price_when_coupon_is_used(
    empty_orders, shop_api: ShopApiClient, code: str, percent: int
):
    """API-SHOP-15 should lower the price of every order by the discount when a coupon is used"""
    # Arrange: work out the expected prices
    expected_prices = []
    for product_id in [PRODUCT_A, PRODUCT_B]:
        catalogue_price = get_catalogue_price(shop_api, product_id)
        expected_prices.append(round(catalogue_price * (100 - percent) / 100, 2))

    # Act
    order_ids = create_orders(shop_api, [PRODUCT_A, PRODUCT_B], code)

    # Assert
    charged_prices = []
    for order_id in order_ids:
        charged_prices.append(get_order_price(shop_api, order_id))
    assert sorted(charged_prices) == sorted(expected_prices)


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-15")
def test_api_shop_15_should_ignore_price_when_client_sends_one(empty_orders, shop_api: ShopApiClient):
    """API-SHOP-15 should charge the catalogue price when the request contains a false price"""
    # Arrange
    catalogue_price = get_catalogue_price(shop_api, PRODUCT_A)
    body = order_body([PRODUCT_A])
    body["orders"][0]["orderPrice"] = 1
    body["orders"][0]["productPrice"] = 1

    # Act
    response = shop_api.create_order(body)

    # Assert
    assert response.status == 201
    order_id = response.json()["orders"][0]
    assert get_order_price(shop_api, order_id) == catalogue_price


@pytest.mark.p1
@pytest.mark.srs("FR-SHOP-CHK-03")
def test_fr_shop_chk_03_should_give_discount_again_when_coupon_was_used_before(empty_orders, shop_api: ShopApiClient):
    """FR-SHOP-CHK-03 should give the same discount when a coupon is used for a second order"""
    # Act
    first_ids = create_orders(shop_api, [PRODUCT_A], "QA25")
    second_ids = create_orders(shop_api, [PRODUCT_A], "QA25")

    # Assert
    first_price = get_order_price(shop_api, first_ids[0])
    second_price = get_order_price(shop_api, second_ids[0])
    assert first_price < get_catalogue_price(shop_api, PRODUCT_A)
    assert second_price == first_price


# ---------- TC-S22: another user's orders ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-16")
@pytest.mark.srs("NFR-SHOP-SEC-01")
def test_api_shop_16_should_return_403_when_other_user_lists_orders(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser, shop_other_api: ShopApiClient
):
    """API-SHOP-16 should return 403 and no orders when user B lists the orders of user A"""
    # Arrange
    create_orders(shop_api, [PRODUCT_A])

    # Act
    response = shop_other_api.list_orders(shop_user.user_id)

    # Assert
    assert response.status == 403
    assert "data" not in response.json()


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-17")
@pytest.mark.srs("NFR-SHOP-SEC-01")
def test_api_shop_17_should_return_403_when_other_user_opens_order(
    empty_orders, shop_api: ShopApiClient, shop_other_api: ShopApiClient
):
    """API-SHOP-17 should return 403 and no order data when user B opens an order of user A"""
    # Arrange
    order_ids = create_orders(shop_api, [PRODUCT_A])

    # Act
    response = shop_other_api.get_order(order_ids[0])

    # Assert
    assert response.status == 403
    assert "data" not in response.json()
    assert response.json()["message"] == "You are not authorize to view this order"


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-18")
@pytest.mark.srs("NFR-SHOP-SEC-01")
def test_api_shop_18_should_return_403_and_keep_order_when_other_user_deletes_it(
    empty_orders, shop_api: ShopApiClient, shop_other_api: ShopApiClient
):
    """API-SHOP-18 should return 403 and keep the order when user B deletes an order of user A"""
    # Arrange
    order_ids = create_orders(shop_api, [PRODUCT_A])

    # Act
    response = shop_other_api.delete_order(order_ids[0])

    # Assert
    assert response.status == 403
    assert shop_api.get_order(order_ids[0]).status == 200, "user A still has the order"


# ---------- TC-S23: own orders ----------


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-16")
def test_api_shop_16_should_return_own_orders_with_count_when_user_lists_them(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-16 should return the user's own orders and their number"""
    # Arrange
    order_ids = create_orders(shop_api, [PRODUCT_A, PRODUCT_B])

    # Act
    response = shop_api.list_orders(shop_user.user_id)

    # Assert
    assert response.status == 200
    assert response.json()["count"] == 2
    assert sorted(get_order_ids(shop_api, shop_user.user_id)) == sorted(order_ids)


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-17")
def test_api_shop_17_should_return_order_data_when_order_is_own(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-17 should return the product, country and buyer when the order belongs to the user"""
    # Arrange
    order_ids = create_orders(shop_api, [PRODUCT_A])

    # Act
    response = shop_api.get_order(order_ids[0])

    # Assert
    assert response.status == 200
    order = response.json()["data"]
    assert order["_id"] == order_ids[0]
    assert order["productOrderedId"] == PRODUCT_A
    assert order["country"] == "Bangladesh"
    assert order["orderBy"] == shop_user.email


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-18")
def test_api_shop_18_should_remove_only_this_order_when_user_deletes_it(
    empty_orders, shop_api: ShopApiClient, shop_user: ShopUser
):
    """API-SHOP-18 should remove this order, and no other, when the user deletes it"""
    # Arrange
    order_to_delete, order_to_keep = create_orders(shop_api, [PRODUCT_A, PRODUCT_B])

    # Act
    response = shop_api.delete_order(order_to_delete)

    # Assert
    assert response.status == 200
    assert response.json()["message"] == "Orders Deleted Successfully"
    assert get_order_ids(shop_api, shop_user.user_id) == [order_to_keep]


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-17")
def test_api_shop_17_should_return_404_when_order_is_unknown(shop_api: ShopApiClient):
    """API-SHOP-17 should return 404 when the order id is unknown"""
    # Act
    response = shop_api.get_order(UNKNOWN_ORDER)

    # Assert
    assert response.status == 404


@pytest.mark.p1
@pytest.mark.srs("API-SHOP-18")
def test_api_shop_18_should_return_404_when_order_was_already_deleted(empty_orders, shop_api: ShopApiClient):
    """API-SHOP-18 should return 404 when the order was already deleted"""
    # Arrange
    order_ids = create_orders(shop_api, [PRODUCT_A])
    shop_api.delete_order(order_ids[0])

    # Act
    response = shop_api.delete_order(order_ids[0])

    # Assert
    assert response.status == 404


# ---------- TC-S24: CSV ----------


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-19")
@pytest.mark.srs("NFR-SHOP-SEC-01")
def test_api_shop_19_should_contain_only_own_orders_when_two_users_have_orders(
    empty_orders, shop_api: ShopApiClient, shop_other_api: ShopApiClient
):
    """API-SHOP-19 should put only the user's own orders in the CSV when two users have orders"""
    # Arrange
    ids_of_a = create_orders(shop_api, [PRODUCT_A, PRODUCT_B])
    ids_of_b = create_orders(shop_other_api, [PRODUCT_A])

    # Act
    csv_of_a = get_csv_order_ids(shop_api)
    csv_of_b = get_csv_order_ids(shop_other_api)

    # Assert
    assert csv_of_a == sorted(ids_of_a)
    assert csv_of_b == sorted(ids_of_b)


@pytest.mark.p2
@pytest.mark.srs("API-SHOP-19")
def test_api_shop_19_should_be_sent_as_csv_attachment(shop_api: ShopApiClient):
    """API-SHOP-19 should send the orders as a CSV attachment"""
    # Act
    response = shop_api.download_csv()

    # Assert
    assert response.status == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"].startswith("attachment")
