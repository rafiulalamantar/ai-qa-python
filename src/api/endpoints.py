"""All API paths and page addresses, in one place.

If a path changes, this is the only file to update. Never write a path anywhere else.

    API address  = BASE_URL + API_BASE + path    e.g. https://<site>/api/tickets/auth/login
    Page address = BASE_URL + path               e.g. https://<site>/tickets/login

The API paths come from the TicketTrail OpenAPI spec (v1.0.0).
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
