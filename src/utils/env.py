"""Reads the settings from the .env file.

If a setting is missing, the error names the setting but never shows a value.
"""

import os
from pathlib import Path
from typing import NamedTuple

from dotenv import load_dotenv

# The project folder: this file is in src/utils/, so go two folders up from there.
PROJECT_FOLDER = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_FOLDER / ".env")

# A saved login of a test run belongs in this folder. It is git-ignored.
AUTH_DIR = PROJECT_FOLDER / "playwright" / ".auth"


class Credentials(NamedTuple):
    """Email and password of a test account."""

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
    """Address of the site without a "/" at the end, e.g. https://www.example.com"""
    return read_setting("BASE_URL").rstrip("/")


def get_credentials(app_code: str) -> Credentials:
    """The test account of one app. get_credentials("BANK") reads BANK_EMAIL and BANK_PASSWORD from .env.

    Use both values:    email, password = get_credentials("BANK")
    Use only the email: email = get_credentials("BANK").email
    """
    email = read_setting(f"{app_code}_EMAIL")
    password = read_setting(f"{app_code}_PASSWORD")
    return Credentials(email, password)
