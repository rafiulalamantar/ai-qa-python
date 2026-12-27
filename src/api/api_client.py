"""Sends requests to the TicketTrail API, so tests don't have to build URLs and headers.

    response = api.login({"email": "...", "password": "..."})
    assert response.status == 200
    body = response.json()
"""

from playwright.sync_api import APIRequestContext, APIResponse

from src.api.endpoints import API_BASE, Auth, Bookings, Events


class ApiClient:
    """One method per API request. Each method returns the response, and the test checks it."""

    def __init__(self, request: APIRequestContext, base_url: str, token: str = None):
        """base_url is the site address (BASE_URL in .env). Leave out the token to send requests without a login."""
        self._request = request
        self._base_url = base_url.rstrip("/")
        self._token = token

    # ---------- Helpers ----------

    def with_token(self, token: str) -> "ApiClient":
        """Return a new client that uses another token, e.g. a wrong one to test for 401."""
        return ApiClient(self._request, self._base_url, token)

    def url(self, path: str) -> str:
        """Full address of an endpoint, e.g. "/events" -> "https://<site>/api/tickets/events"."""
        return self._base_url + API_BASE + path

    def headers(self) -> dict:
        """Headers sent with every request. The token is added only when the client has one."""
        headers = {"Accept": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    # ---------- Register and login ----------

    def register(self, account: dict) -> APIResponse:
        """POST /auth/register: create an account (API-01)."""
        url = self.url(Auth.REGISTER)
        return self._request.post(url, headers=self.headers(), data=account)

    def login(self, credentials: dict) -> APIResponse:
        """POST /auth/login: log in (API-02). Tests may also send wrong or empty data."""
        url = self.url(Auth.LOGIN)
        return self._request.post(url, headers=self.headers(), data=credentials)

    def me(self, extra_headers: dict = None) -> APIResponse:
        """GET /auth/me: who is logged in (API-03). extra_headers are added to, or replace, the normal headers."""
        url = self.url(Auth.ME)
        headers = self.headers()
        if extra_headers:
            headers.update(extra_headers)
        return self._request.get(url, headers=headers)

    # ---------- Events ----------

    def list_events(self, filters: dict = None) -> APIResponse:
        """GET /events: list events, e.g. list_events({"limit": 5}) (API-04, API-05)."""
        url = self.url(Events.LIST)
        params = {}
        for name, value in (filters or {}).items():
            if isinstance(value, bool):
                value = str(value).lower()  # the API expects "true", Python would send "True"
            params[name] = value
        return self._request.get(url, headers=self.headers(), params=params)

    def get_event(self, event_id: int) -> APIResponse:
        """GET /events/{id}: details of one event (API-06)."""
        url = self.url(Events.by_id(event_id))
        return self._request.get(url, headers=self.headers())

    def get_seats(self, event_id: int) -> dict:
        """Seat numbers of one event, e.g. {"availableSeats": 40, "totalSeats": 50} (FR-SEAT-01).

        Unlike the other methods, it returns the numbers and not the response, and it stops the test on an error.
        """
        response = self.get_event(event_id)
        if not response.ok:
            raise RuntimeError(f"GET event {event_id} failed with {response.status}")

        event = response.json()["data"]
        return {"availableSeats": event["availableSeats"], "totalSeats": event["totalSeats"]}

    # ---------- Bookings ----------

    def create_booking(self, booking: dict) -> APIResponse:
        """POST /bookings: book tickets (API-07, API-08).

        A booking needs: eventId, customerName, customerEmail, customerPhone and quantity.
        """
        url = self.url(Bookings.CREATE)
        return self._request.post(url, headers=self.headers(), data=booking)

    def cancel_booking(self, booking_id: int) -> APIResponse:
        """DELETE /bookings/{id}: cancel a booking and free its seats (API-10)."""
        url = self.url(Bookings.by_id(booking_id))
        return self._request.delete(url, headers=self.headers())
