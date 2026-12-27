"""Page object for the bookings list. See login_page.py for what a page object is."""

from playwright.sync_api import Locator, Page

from src.api.endpoints import UiRoutes


class MyTicketsPage:
    """/tickets/bookings. The app calls it "My Bookings", the SRS calls it "My Tickets".

    Locators come from the page's source code (22 Dec 2026).
    [verify] No test has used this page while signed in yet, so check the locators when you write the first one,
    including the name of the confirm dialog.
    """

    def __init__(self, page: Page):
        self.page = page
        self.heading = page.get_by_role("heading", name="My Bookings", level=1)

        # List of bookings. The list has aria-busy="true" while it is loading.
        self.list = page.get_by_test_id("bookings-list")
        self.cards = page.get_by_test_id("booking-card")
        self.empty_state = page.get_by_test_id("bookings-empty")

        # Buttons
        self.refresh_button = page.get_by_role("button", name="Refresh")
        self.clear_all_button = page.get_by_role("button", name="Clear all bookings")
        self.next_page_button = page.get_by_role("button", name="Next")
        self.prev_page_button = page.get_by_role("button", name="Prev")

        # "Cancel this booking?" dialog (NFR-A11Y-04)
        self.confirm_dialog = page.get_by_role("dialog", name="Cancel this booking?")
        self.confirm_yes_button = self.confirm_dialog.get_by_role("button", name="Yes, cancel it")
        self.confirm_no_button = self.confirm_dialog.get_by_test_id("confirm-dialog-no")

    def goto(self) -> None:
        """Open the bookings page."""
        self.page.goto(UiRoutes.BOOKINGS)

    def card(self, booking_ref: str) -> Locator:
        """The card of one booking, found by its reference (TKT-XXXXXX)."""
        reference = self.page.get_by_test_id("booking-ref").get_by_text(booking_ref, exact=True)
        return self.cards.filter(has=reference)

    def status(self, booking_ref: str) -> Locator:
        """The status shown on the card of one booking."""
        return self.card(booking_ref).get_by_test_id("booking-status")

    def start_cancel(self, booking_ref: str) -> None:
        """Click Cancel Booking on a card. This opens the dialog but does not cancel yet."""
        booking_card = self.card(booking_ref)
        booking_card.get_by_role("button", name="Cancel Booking").click()

    def cancel(self, booking_ref: str) -> None:
        """Cancel a booking and answer "Yes" in the dialog (FR-TKT-02)."""
        self.start_cancel(booking_ref)
        self.confirm_yes_button.click()
