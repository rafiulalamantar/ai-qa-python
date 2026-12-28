"""All API paths and page addresses, in one place.

If a path changes, this is the only file to update. Never write a path anywhere else.

    API address  = BASE_URL + API_BASE + path    e.g. https://<site>/api/tickets/auth/login
    Page address = BASE_URL + path               e.g. https://<site>/tickets/login

The API paths come from the TicketTrail OpenAPI spec (v1.0.0).
ShopSphere is a second app on the same site. Its classes start with "Shop" and are at the end of this file.
"""

from urllib.parse import quote

API_BASE = "/api/tickets"


# ---------- API paths ----------


class Auth:
    """Register and login."""

    REGISTER = "/auth/register"  # POST, no login needed
    LOGIN = "/auth/login"  # POST, no login needed (confirmed on the live site, 22 Dec 2026)
    ME = "/auth/me"  # GET


class Events:
    """Events."""

    LIST = "/events"  # GET
    CREATE = "/events"  # POST

    @staticmethod
    def by_id(event_id: int) -> str:
        """One event: GET, PUT or DELETE."""
        return f"/events/{event_id}"


class Bookings:
    """Bookings."""

    LIST = "/bookings"  # GET
    CREATE = "/bookings"  # POST
    CLEAR_ALL = "/bookings"  # DELETE
    BULK_CANCEL = "/bookings/bulk-cancel"  # POST

    @staticmethod
    def by_ref(booking_ref: str) -> str:
        """One booking by its reference (TKT-XXXXXX): GET."""
        # quote() makes special characters, such as spaces, safe to use in an address.
        safe_ref = quote(booking_ref, safe="!'()*")
        return f"/bookings/ref/{safe_ref}"

    @staticmethod
    def by_id(booking_id: int) -> str:
        """One booking: GET, or DELETE to cancel it."""
        return f"/bookings/{booking_id}"


class Meta:
    """Information about the API itself."""

    HEALTH = "/health"  # GET, no login needed
    CONFIG = "/config"  # GET, no login needed


# ---------- Page addresses ----------


class UiRoutes:
    """Pages of the website, used by the page objects in src/pages/."""

    HOME = "/tickets"
    LOGIN = "/tickets/login"
    REGISTER = "/tickets/register"
    EVENTS = "/tickets/events"
    BOOKINGS = "/tickets/bookings"

    @staticmethod
    def event_details(event_id: int) -> str:
        """Details page of one event."""
        return f"/tickets/events/{event_id}"

    @staticmethod
    def booking_details(booking_id: int) -> str:
        """Details page of one booking."""
        return f"/tickets/bookings/{booking_id}"


# ---------- ShopSphere: API paths ----------
# From the ShopSphere API reference (https://www.qapracticelabs.com/docs/api), 28 Dec 2026.

SHOP_API_BASE = "/api/ecom"


class ShopAuth:
    """ShopSphere: register, login, logout and password reset."""

    REGISTER = "/auth/register"  # POST, no login needed
    LOGIN = "/auth/login"  # POST, no login needed
    RESET_PASSWORD = "/auth/password-new"  # POST, no login needed
    ME = "/auth/me"  # GET
    LOGOUT = "/auth/logout"  # POST


class ShopProducts:
    """ShopSphere: products."""

    LIST = "/product/get-all-products"  # POST, the filters are sent in the body

    @staticmethod
    def by_id(product_id: str) -> str:
        """One product: GET."""
        return f"/product/get-product-detail/{quote(product_id, safe='')}"


class ShopCart:
    """ShopSphere: the cart of the logged-in user."""

    ADD = "/user/add-to-cart"  # POST
    LIST = "/user/get-cart-products"  # GET
    COUNT = "/user/get-cart-count"  # GET

    @staticmethod
    def remove(product_id: str) -> str:
        """Remove one product from the cart: DELETE."""
        return f"/user/remove-from-cart/{quote(product_id, safe='')}"


class ShopOrders:
    """ShopSphere: coupons and orders."""

    APPLY_COUPON = "/order/apply-coupon"  # POST
    CREATE = "/order/create-order"  # POST
    DOWNLOAD_CSV = "/order/download-csv"  # GET

    @staticmethod
    def for_user(user_id: str) -> str:
        """All orders of one user: GET."""
        return f"/order/get-orders-for-customer/{quote(user_id, safe='')}"

    @staticmethod
    def details(order_id: str) -> str:
        """One order: GET."""
        return f"/order/get-orders-details?id={quote(order_id, safe='')}"

    @staticmethod
    def delete(order_id: str) -> str:
        """Delete one order: DELETE."""
        return f"/order/delete-order/{quote(order_id, safe='')}"


# ---------- ShopSphere: page addresses ----------


class ShopRoutes:
    """Pages of ShopSphere."""

    LOGIN = "/client/auth/login"
    REGISTER = "/client/auth/register"
    RESET_PASSWORD = "/client/auth/password-new"
    PRODUCTS = "/client/dashboard/dash"
    CART = "/client/dashboard/cart"
    CHECKOUT = "/client/dashboard/order"
    THANK_YOU = "/client/dashboard/thanks"
    ORDERS = "/client/dashboard/myorders"

    @staticmethod
    def product_details(product_id: str) -> str:
        """Details page of one product."""
        return f"/client/dashboard/product-details/{quote(product_id, safe='')}"

    @staticmethod
    def order_details(order_id: str) -> str:
        """Details page of one order."""
        return f"/client/dashboard/order-details/{quote(order_id, safe='')}"
