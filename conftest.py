"""Shared fixtures for all tests.

A fixture prepares something a test needs, such as a browser page.
pytest finds this file automatically. To use a fixture, add its name to the test's arguments:

    def test_something(page):       # pytest passes in the `page` fixture below
        page.goto("/login")

Fixtures for every app:
    base_url        address of the site, from .env
    api_request     Playwright's tool for sending API requests; the API client of an app uses it
    page            browser page that is not logged in

Every app adds its own section below, with its code in the fixture names, e.g. bank_api or bank_page.
"""

from datetime import datetime
from pathlib import Path

import pytest
from playwright.sync_api import Page, Playwright, expect

from src.utils.env import get_base_url

# Longest time a browser action or an API call may take: 15 seconds.
MAX_WAIT_MS = 15_000

# Longest time expect(...) keeps checking before it fails: 10 seconds.
expect.set_options(timeout=10_000)


# ---------- Reports ----------


def keep_previous_report(report: Path) -> None:
    """Move the report of the previous run to a "history" folder, so the new run does not overwrite it."""
    if not report.exists():
        return

    history = report.parent / "history"
    history.mkdir(exist_ok=True)
    finished_at = datetime.fromtimestamp(report.stat().st_mtime)
    report.replace(history / f"{report.stem}-{finished_at:%Y-%m-%d_%H-%M-%S}.html")


@pytest.hookimpl(tryfirst=True)  # before pytest-html reads the path
def pytest_configure(config: pytest.Config) -> None:
    """Called by pytest once at the start of a run."""
    is_parallel_worker = hasattr(config, "workerinput")
    report_path = config.getoption("htmlpath", None)
    if is_parallel_worker or not report_path:
        return

    if config.option.collectonly:
        config.option.htmlpath = None  # no test runs, so there is nothing to report
    else:
        keep_previous_report(Path(report_path))


# ---------- Fixtures for every app ----------


@pytest.fixture(scope="session")
def base_url() -> str:
    """Address of the site, from .env. It lets tests write page.goto("/login") instead of the full URL."""
    return get_base_url()


@pytest.fixture(scope="session")
def api_request(playwright: Playwright):
    """Playwright's tool for sending API requests. Not traced, because a trace would contain the token (ADR-0001)."""
    context = playwright.request.new_context(timeout=MAX_WAIT_MS)
    yield context
    context.dispose()


@pytest.fixture
def page(page: Page) -> Page:
    """Browser page that is not logged in. It is pytest-playwright's own page with our time limit."""
    page.set_default_timeout(MAX_WAIT_MS)
    return page
