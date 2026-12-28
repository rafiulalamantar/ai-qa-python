"""Small checks that several ShopSphere tests use."""

from src.api.shop_api_client import ShopApiClient


def can_log_in(client: ShopApiClient, email: str, password: str) -> bool:
    """True if this email and password are accepted. A failed check then shows True or False, never the password."""
    response = client.login(email, password)
    return response.status == 200
