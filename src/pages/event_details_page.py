"""Page object for the details page of one event. See login_page.py for what a page object is."""

import re

from playwright.sync_api import Page

from src.api.endpoints import UiRoutes


class EventDetailsPage:
    """/tickets/events/{id}: event details, free seats and the booking form.

    Locators come from the page's source code (22 Dec 2026).
    [verify] No test has used this page while signed in yet, so check the locators when you write the first one.
    """

    def __init__(self, page: Page):
        self.page = page

        # Event details
        self.title = page.get_by_role("heading", level=1)
        self.description = page.get_by_test_id("event-description")
        self.price = page.get_by_test_id("event-price")
        self.not_found = page.get_by_test_id("event-not-found")

        # Seats (FR-SEAT-01)
        self.seats = page.get_by_test_id("event-seats")  # "40 seats available" or "3 seat(s) left!"
        self.capacity = page.get_by_text(re.compile(r"of [\d,]+ seats left$"))  # "40 of 50 seats left"
        self.sold_out_message = page.get_by_test_id("sold-out-msg")

        # Number of tickets
        self.fewer_tickets_button = page.get_by_role("button", name="Fewer tickets")
        self.more_tickets_button = page.get_by_role("button", name="More tickets")
        self.ticket_count = page.get_by_test_id("ticket-count")
        self.total = page.get_by_test_id("booking-total")

        # Booking form. The button text changes to "Booking…" while the page waits for the API.
        self.name_input = page.get_by_label("Full Name")
        self.email_input = page.get_by_label("Email")
        self.phone_input = page.get_by_label("Phone")
        self.confirm_booking_button = page.get_by_role("button", name=re.compile(r"^(Confirm Booking|Booking…)$"))

        # Shown after a successful booking
        self.success_panel = page.get_by_test_id("booking-success")
        self.booking_ref = page.get_by_test_id("booking-ref")

    def goto(self, event_id: int) -> None:
        """Open the details page of one event."""
        self.page.goto(UiRoutes.event_details(event_id))

    def set_quantity(self, quantity: int) -> None:
        """Click + or - until the counter shows this number of tickets. The page starts at 1."""
        current = int(self.ticket_count.text_content())

        while current < quantity:
            self.more_tickets_button.click()
            current = current + 1

        while current > quantity:
            self.fewer_tickets_button.click()
            current = current - 1

    def fill_customer(self, name: str, phone: str, email: str = None) -> None:
        """Fill in the customer details. The page already shows the account email; pass one only to change it."""
        self.name_input.fill(name)
        self.phone_input.fill(phone)
        if email is not None:
            self.email_input.fill(email)

    def book(self) -> None:
        """Click Confirm Booking. The booking is sent at once: the page does not ask "Are you sure?" (SRS §6.2 #4)."""
        self.confirm_booking_button.click()
