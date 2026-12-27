"""Page object for the login page.

A page object keeps the locators (how to find things on the page) and the actions (what a user does there) in one class.
If the page changes, only this file needs an update. The checks stay in the tests.
"""

import re

from playwright.sync_api import Locator, Page

from src.api.endpoints import UiRoutes


class LoginPage:
    """/tickets/login. Locators were confirmed on the live page on 22 Dec 2026."""

    def __init__(self, page: Page):
        self.page = page

        # Form
        self.email_input = page.get_by_label("Email")
        self.password_input = page.get_by_label("Password")
        # The button text changes from "Sign In" to "Signing in…" while the page waits for the API (FR-AUTH-09).
        self.sign_in_button = page.get_by_role("button", name=re.compile(r"^(Sign In|Signing in…)$"))

        # Messages under a field, shown before anything is sent to the API
        self.email_error = page.get_by_text("Enter a valid email", exact=True)
        self.password_error = page.get_by_text("Password is required", exact=True)

        # Error box, shown when the API rejects the login
        self.login_error = page.get_by_test_id("login-error")

    def goto(self) -> None:
        """Open the login page."""
        self.page.goto(UiRoutes.LOGIN)

    def login(self, email: str, password: str) -> None:
        """Fill in the form and click Sign In. Use "" to leave a field empty."""
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.sign_in_button.click()

    def toast(self, text: str) -> Locator:
        """Small pop-up message that contains this text, e.g. "Welcome back!"."""
        return self.page.get_by_test_id("toast").filter(has_text=text)
