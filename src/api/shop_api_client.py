"""Sends requests to the ShopSphere API, so tests don't have to build URLs and headers.

    response = shop_api.add_to_cart("1")
    assert response.status == 200
    body = response.json()
"""

from playwright.sync_api import APIRequestContext, APIResponse

from src.api.endpoints import SHOP_API_BASE, ShopAuth, ShopCart, ShopOrders, ShopProducts


class ShopApiClient:
    """One method per API request. Each method returns the response, and the test checks it."""

    def __init__(self, request: APIRequestContext, base_url: str, token: str = None):
        """base_url is the site address (BASE_URL in .env). Leave out the token to send requests without a login."""
        self._request = request
        self._base_url = base_url.rstrip("/")
        self._token = token

    # ---------- Helpers ----------

    def with_token(self, token: str) -> "ShopApiClient":
        """Return a new client that uses another token, e.g. a wrong one to test for 401."""
        return ShopApiClient(self._request, self._base_url, token)

    def url(self, path: str) -> str:
        """Full address of an endpoint, e.g. "/auth/me" -> "https://<site>/api/ecom/auth/me"."""
        return self._base_url + SHOP_API_BASE + path

    def headers(self) -> dict:
        """Headers sent with every request. The token is added only when the client has one."""
        headers = {"Accept": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def _get(self, path: str) -> APIResponse:
        return self._request.get(self.url(path), headers=self.headers())

    def _post(self, path: str, body: dict) -> APIResponse:
        return self._request.post(self.url(path), headers=self.headers(), data=body)

    def _delete(self, path: str) -> APIResponse:
        return self._request.delete(self.url(path), headers=self.headers())

    # ---------- Accounts ----------

    def register(self, account: dict) -> APIResponse:
        """POST /auth/register: create an account (API-SHOP-01)."""
        return self._post(ShopAuth.REGISTER, account)

    def login(self, email: str, password: str) -> APIResponse:
        """POST /auth/login: log in (API-SHOP-02)."""
        return self.send_login({"userEmail": email, "userPassword": password})

    def send_login(self, body: dict) -> APIResponse:
        """POST /auth/login with any body, so tests can also leave out a field (API-SHOP-02)."""
        return self._post(ShopAuth.LOGIN, body)

    def reset_password(self, body: dict) -> APIResponse:
        """POST /auth/password-new: set a new password (API-SHOP-07)."""
        return self._post(ShopAuth.RESET_PASSWORD, body)

    def me(self) -> APIResponse:
        """GET /auth/me: who is logged in (API-SHOP-05)."""
        return self._get(ShopAuth.ME)

    def me_with_bare_token(self) -> APIResponse:
        """GET /auth/me with "Authorization: <token>", without the word Bearer (API-SHOP-04)."""
        headers = {"Accept": "application/json", "Authorization": self._token}
        return self._request.get(self.url(ShopAuth.ME), headers=headers)

    def logout(self) -> APIResponse:
        """POST /auth/logout: end this token (API-SHOP-06)."""
        return self._post(ShopAuth.LOGOUT, {})

    # ---------- Products ----------

    def list_products(self, filters: dict = None) -> APIResponse:
        """POST /product/get-all-products, e.g. list_products({"minPrice": 100}) (API-SHOP-08)."""
        return self._post(ShopProducts.LIST, filters or {})

    def get_product(self, product_id: str) -> APIResponse:
        """GET /product/get-product-detail/{id}: one product (API-SHOP-09)."""
        return self._get(ShopProducts.by_id(product_id))

    # ---------- Cart ----------

    def add_to_cart(self, product_id: str) -> APIResponse:
        """POST /user/add-to-cart: add one unit of a product (API-SHOP-10)."""
        # The API sends product ids as text, but its reference and the website send them back as a number.
        return self.send_add_to_cart({"productId": int(product_id)})

    def send_add_to_cart(self, body: dict) -> APIResponse:
        """POST /user/add-to-cart with any body, so tests can also leave out the product (API-SHOP-10)."""
        return self._post(ShopCart.ADD, body)

    def get_cart(self) -> APIResponse:
        """GET /user/get-cart-products: the cart with quantities (API-SHOP-11)."""
        return self._get(ShopCart.LIST)

    def get_cart_count(self) -> APIResponse:
        """GET /user/get-cart-count: number of units in the cart (API-SHOP-11)."""
        return self._get(ShopCart.COUNT)

    def remove_from_cart(self, product_id: str) -> APIResponse:
        """DELETE /user/remove-from-cart/{id}: remove the whole line of a product (API-SHOP-12)."""
        return self._delete(ShopCart.remove(product_id))

    # ---------- Orders ----------

    def apply_coupon(self, code: str) -> APIResponse:
        """POST /order/apply-coupon: check a coupon code (API-SHOP-13)."""
        return self._post(ShopOrders.APPLY_COUPON, {"couponCode": code})

    def create_order(self, body: dict) -> APIResponse:
        """POST /order/create-order (API-SHOP-14).

        Example body: {"orders": [{"country": "Bangladesh", "productOrderedId": 1}], "couponCode": "QA25"}
        """
        return self._post(ShopOrders.CREATE, body)

    def list_orders(self, user_id: str) -> APIResponse:
        """GET /order/get-orders-for-customer/{userId}: all orders of a user (API-SHOP-16)."""
        return self._get(ShopOrders.for_user(user_id))

    def get_order(self, order_id: str) -> APIResponse:
        """GET /order/get-orders-details?id={orderId}: one order (API-SHOP-17)."""
        return self._get(ShopOrders.details(order_id))

    def delete_order(self, order_id: str) -> APIResponse:
        """DELETE /order/delete-order/{orderId} (API-SHOP-18)."""
        return self._delete(ShopOrders.delete(order_id))

    def download_csv(self) -> APIResponse:
        """GET /order/download-csv: all own orders as a CSV file (API-SHOP-19)."""
        return self._get(ShopOrders.DOWNLOAD_CSV)
