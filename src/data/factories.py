"""Creates test data. Every value is different, so tests that run at the same time don't affect each other."""

from uuid import uuid4


def unique_suffix() -> str:
    """Random text of 12 characters, e.g. "3f9a1c0b7d2e"."""
    random_text = uuid4().hex
    return random_text[:12]


def unknown_email() -> str:
    """An email address that has no account. example.com is reserved for testing, so it belongs to nobody."""
    return f"tt-unknown-{unique_suffix()}@example.com"
