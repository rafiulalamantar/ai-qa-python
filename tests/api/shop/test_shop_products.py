"""API tests for ShopSphere products. Test cases TC-S13 to TC-S15 in docs/shopsphere/test-plan.md.

Every test has the same three steps:
    Arrange  prepare the data
    Act      send the request
    Assert   check the response
"""

import pytest

from src.api.shop_api_client import ShopApiClient
from src.utils.shop_helpers import get_products

pytestmark = [pytest.mark.api, pytest.mark.p1]

UNKNOWN_PRODUCT = "999999"


# ---------- Helpers ----------


def get_ids(products: list) -> list:
    """The sorted ids of these products, so two lists can be compared."""
    ids = []
    for product in products:
        ids.append(product["_id"])
    return sorted(ids)


# ---------- TC-S13: whole list and special filter values ----------


@pytest.mark.srs("API-SHOP-08")
def test_api_shop_08_should_return_all_products_with_count_when_there_are_no_filters(shop_api: ShopApiClient):
    """API-SHOP-08 should return the products and their number when there are no filters"""
    # Act
    response = shop_api.list_products()

    # Assert
    assert response.status == 200
    body = response.json()
    assert len(body["data"]) > 0
    assert body["count"] == len(body["data"])


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.srs("FR-SHOP-PRD-03")
def test_api_shop_08_should_return_no_products_when_min_price_is_above_max_price(shop_api: ShopApiClient):
    """API-SHOP-08 should return 200 with no products when the minimum price is above the maximum price"""
    # Act
    response = shop_api.list_products({"minPrice": 5000, "maxPrice": 1000})

    # Assert
    assert response.status == 200
    assert response.json()["data"] == []


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.parametrize(
    "filters",
    [
        pytest.param({"minPrice": -1}, id="negative price"),
        pytest.param({"maxPrice": "abc"}, id="price is text"),
        pytest.param({"productCategory": ["unknown"]}, id="unknown category"),
    ],
)
def test_api_shop_08_should_return_422_when_filter_value_is_invalid(shop_api: ShopApiClient, filters: dict):
    """API-SHOP-08 should return 422 when a filter value is invalid"""
    # Act
    response = shop_api.list_products(filters)

    # Assert
    assert response.status == 422


# ---------- TC-S14: filters ----------
# Each test works out the expected products from the whole list, so it still works if the catalogue changes.


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.srs("FR-SHOP-PRD-02")
def test_api_shop_08_should_return_matching_names_when_search_is_in_lower_case(shop_api: ShopApiClient):
    """API-SHOP-08 should return the products whose name contains the text, also when it is typed in lower case"""
    # Arrange: search for the first word of a product name
    all_products = get_products(shop_api)
    search_text = all_products[0]["productName"].split()[0].lower()
    expected = [p for p in all_products if search_text in p["productName"].lower()]

    # Act
    found = get_products(shop_api, {"productName": search_text})

    # Assert
    assert get_ids(found) == get_ids(expected)


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.srs("FR-SHOP-PRD-03")
def test_api_shop_08_should_include_both_limits_when_filtering_by_price(shop_api: ShopApiClient):
    """API-SHOP-08 should include products that cost exactly the minimum or maximum price"""
    # Arrange: use the prices of two products as the limits
    all_products = get_products(shop_api)
    prices = sorted(p["productPrice"] for p in all_products)
    min_price = prices[2]
    max_price = prices[5]
    expected = [p for p in all_products if min_price <= p["productPrice"] <= max_price]

    # Act
    found = get_products(shop_api, {"minPrice": min_price, "maxPrice": max_price})

    # Assert
    assert get_ids(found) == get_ids(expected)


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.srs("FR-SHOP-PRD-04")
def test_api_shop_08_should_return_products_of_both_when_two_categories_are_chosen(shop_api: ShopApiClient):
    """API-SHOP-08 should return the products of both categories when two values of one group are chosen"""
    # Arrange
    categories = ["fashion", "household"]
    expected = [p for p in get_products(shop_api) if p["productCategory"] in categories]

    # Act
    found = get_products(shop_api, {"productCategory": categories})

    # Assert
    assert len(expected) > 0
    assert get_ids(found) == get_ids(expected)


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.srs("FR-SHOP-PRD-04")
def test_api_shop_08_should_return_products_that_match_all_when_two_groups_are_chosen(shop_api: ShopApiClient):
    """API-SHOP-08 should return only products that match every group when filters of different groups are chosen"""
    # Arrange
    expected = []
    for product in get_products(shop_api):
        if product["productCategory"] == "fashion" and product["productFor"] == "men":
            expected.append(product)

    # Act
    found = get_products(shop_api, {"productCategory": ["fashion"], "productFor": ["men"]})

    # Assert
    assert len(expected) > 0
    assert get_ids(found) == get_ids(expected)


@pytest.mark.srs("API-SHOP-08")
@pytest.mark.srs("FR-SHOP-PRD-04")
def test_api_shop_08_should_return_only_this_sub_category_when_one_is_chosen(shop_api: ShopApiClient):
    """API-SHOP-08 should return only products of the sub category when one sub category is chosen"""
    # Arrange: use the sub category of the first product
    all_products = get_products(shop_api)
    sub_category = all_products[0]["productSubCategory"]
    expected = [p for p in all_products if p["productSubCategory"] == sub_category]
    assert len(expected) < len(all_products), "the filter must leave out some products"

    # Act
    found = get_products(shop_api, {"productSubCategory": [sub_category]})

    # Assert
    assert get_ids(found) == get_ids(expected)


# ---------- TC-S15: product details ----------


@pytest.mark.srs("API-SHOP-09")
def test_api_shop_09_should_return_same_data_as_list_when_product_exists(shop_api: ShopApiClient):
    """API-SHOP-09 should return the same data as the product list when the product exists"""
    # Arrange
    product = get_products(shop_api)[0]

    # Act
    response = shop_api.get_product(product["_id"])

    # Assert
    assert response.status == 200
    assert response.json()["data"] == product


@pytest.mark.srs("API-SHOP-09")
def test_api_shop_09_should_return_404_when_product_is_unknown(shop_api: ShopApiClient):
    """API-SHOP-09 should return 404 when the product id is unknown"""
    # Act
    response = shop_api.get_product(UNKNOWN_PRODUCT)

    # Assert
    assert response.status == 404
