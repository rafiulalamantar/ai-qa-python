"""Small checks that several ShopSphere tests use."""

from src.api.shop_api_client import ShopApiClient


def can_log_in(client: ShopApiClient, email: str, password: str) -> bool:
    """True if this email and password are accepted. A failed check then shows True or False, never the password."""
    response = client.login(email, password)
    return response.status == 200


def get_products(client: ShopApiClient, filters: dict = None) -> list:
    """All products that match the filters. Without filters: the whole catalogue."""
    response = client.list_products(filters)
    assert response.status == 200, "list products"
    return response.json()["data"]


def order_body(product_ids: list, country: str = "Bangladesh", coupon: str = None) -> dict:
    """Body for POST /order/create-order, with one order for each product id."""
    orders = []
    for product_id in product_ids:
        orders.append({"country": country, "productOrderedId": int(product_id)})

    body = {"orders": orders}
    if coupon:
        body["couponCode"] = coupon
    return body


def create_orders(client: ShopApiClient, product_ids: list, coupon: str = None) -> list:
    """Create one order for each product id and return the new order ids."""
    response = client.create_order(order_body(product_ids, coupon=coupon))
    assert response.status == 201, "orders created"
    return response.json()["orders"]


def get_order_ids(client: ShopApiClient, user_id: str) -> list:
    """The ids of all orders of this user, newest first."""
    response = client.list_orders(user_id)
    assert response.status == 200, "list orders"

    order_ids = []
    for order in response.json()["data"]:
        order_ids.append(order["_id"])
    return order_ids
