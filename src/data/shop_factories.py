"""Creates ShopSphere test data. All details are made up, and every account is different."""

import random
from typing import NamedTuple

from src.data.factories import unique_suffix


class ShopUser(NamedTuple):
    """A ShopSphere account that the tests created and logged in."""

    email: str
    password: str
    mobile: str
    user_id: str
    token: str

    def __repr__(self) -> str:
        """Text shown when Python prints this object. It hides the values, so they can't end up in a report."""
        return "ShopUser(<hidden>)"


def random_mobile() -> str:
    """A made-up phone number with 10 digits."""
    last_digits = random.randint(0, 999_999_999)
    return f"9{last_digits:09d}"


def strong_password() -> str:
    """A password that follows the rules: 8+ characters, upper case, lower case, number and symbol (FR-SHOP-REG-04)."""
    return f"Qa1!{unique_suffix()}"


def shop_email() -> str:
    """An email address that is not used yet. example.com is reserved for testing, so it belongs to nobody."""
    return f"shop-qa-{unique_suffix()}@example.com"


def new_shop_account() -> dict:
    """Valid data for POST /auth/register. Occupation and gender are left out, because they are optional."""
    password = strong_password()
    return {
        "firstName": "Test",
        "lastName": "Shopper",
        "userEmail": shop_email(),
        "userMobile": random_mobile(),
        "userPassword": password,
        "confirmPassword": password,
    }


def another_mobile(mobile: str) -> str:
    """A valid phone number that is different from this one."""
    last_digit = int(mobile[-1])
    new_last_digit = (last_digit + 1) % 10
    return mobile[:-1] + str(new_last_digit)


def reset_data(email: str, mobile: str, new_password: str) -> dict:
    """Body for POST /auth/password-new."""
    return {
        "userEmail": email,
        "userMobile": mobile,
        "userPassword": new_password,
        "confirmPassword": new_password,
    }
