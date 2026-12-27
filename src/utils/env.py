"""Reads the settings from the .env file: BASE_URL, TT_EMAIL and TT_PASSWORD.

If a setting is missing, the error names the setting but never shows a value.
"""

import os
from pathlib import Path
from typing import NamedTuple

from dotenv import load_dotenv

# The project folder: this file is in src/utils/, so go two folders up from there.
PROJECT_FOLDER = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_FOLDER / ".env")

# Everyone can use this shared account, so tests on it would affect each other. Never use it for testing.
DEMO_EMAIL = "demo@practice.test"

# The login of a test run is saved here. The folder is git-ignored.
AUTH_DIR = PROJECT_FOLDER / "playwright" / ".auth"
TOKEN_FILE = AUTH_DIR / "api-token.json"  # used by API tests
USER_STATE = AUTH_DIR / "user.json"  # browser session, used by UI tests


class Credentials(NamedTuple):
    """Email and password of the test account."""

    email: str
    password: str

    def __repr__(self) -> str:
        """Text shown when Python prints this object. It hides the values, so they can't end up in a report."""
        return "Credentials(<hidden>)"


def read_setting(name: str) -> str:
    """Return one setting, or stop with a clear message if it is missing or empty."""
    value = os.environ.get(name, "").strip()
    if value == "":
        raise RuntimeError(f"{name} is missing. Set it in .env (template: .env.example).")
    return value


def get_base_url() -> str:
    """Address of the site without a "/" at the end, e.g. https://www.qapracticelabs.com"""
    return read_setting("BASE_URL").rstrip("/")


def get_credentials() -> Credentials:
    """Your own account from .env.

    Use both values:    email, password = get_credentials()
    Use only the email: email = get_credentials().email
    """
    email = read_setting("TT_EMAIL")
    password = read_setting("TT_PASSWORD")

    if email.lower() == DEMO_EMAIL:
        raise RuntimeError(
            "TT_EMAIL is the shared demo account, which this project does not allow. "
            "Register your own account and put it in .env."
        )
    return Credentials(email, password)
