"""Page object for the events list. See login_page.py for what a page object is."""

from playwright.sync_api import Locator, Page

from src.api.endpoints import UiRoutes


class EventsPage:
    """/tickets/events. Locators come from the page's source code (22 Dec 2026).

    [verify] No test has used this page while signed in yet, so check the locators when you write the first one.
    """

    def __init__(self, page: Page):
        self.page = page
        self.heading = page.get_by_role("heading", name="Upcoming Events", level=1)

        # Search and filters
        self.search_input = page.get_by_label("Search")
        self.category_filter = page.get_by_label("Category")
        self.city_filter = page.get_by_label("City")
        self.clear_filters_button = page.get_by_role("button", name="Clear filters").first

        # List of events. The grid has aria-busy="true" while it is loading (FR-EVT-06).
        self.grid = page.get_by_test_id("events-grid")
        self.cards = page.get_by_test_id("event-card")
        self.empty_state = page.get_by_test_id("events-empty")
        self.error_state = page.get_by_test_id("events-error")

        # Page buttons
        self.next_page_button = page.get_by_role("button", name="Next")
        self.prev_page_button = page.get_by_role("button", name="Prev")

    def goto(self) -> None:
        """Open the events page."""
        self.page.goto(UiRoutes.EVENTS)

    def card(self, title: str) -> Locator:
        """The card of one event, found by its title."""
        title_link = self.page.get_by_role("link", name=title, exact=True)
        return self.cards.filter(has=title_link)

    def open_event(self, title: str) -> None:
        """Click the title on an event's card to open its details page."""
        event_card = self.card(title)
        event_card.get_by_role("link", name=title, exact=True).click()
