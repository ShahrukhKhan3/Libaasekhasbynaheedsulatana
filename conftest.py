import pytest
from playwright.sync_api import expect

from Pages.home_page import HomePage

# libasekhasbynaheed.com streams its HTML very slowly (~40s until products
# render, ~100s until DOMContentLoaded), so default 5s/30s timeouts are too short.
TIMEOUT_MS = 120_000

# Headless Chromium's default "HeadlessChrome" user agent never gets the
# product list from this site, so present a regular desktop Chrome UA.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
)


# Browser, context and page fixtures come from pytest-playwright.
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1366, "height": 768},
        "user_agent": USER_AGENT,
    }


# One browser page for the whole test session: the site is opened once,
# every test reuses it, and it is closed after the last test finishes.
@pytest.fixture(scope="session")
def page(browser, browser_context_args):
    context = browser.new_context(**browser_context_args)
    page = context.new_page()
    page.set_default_timeout(TIMEOUT_MS)
    page.set_default_navigation_timeout(TIMEOUT_MS)
    expect.set_options(timeout=TIMEOUT_MS)
    HomePage(page).open()
    yield page
    context.close()
