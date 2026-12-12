from typing import Generator

import allure
import pytest
import requests
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, expect

from config import settings

expect.set_options(timeout=settings.EXPECT_TIMEOUT_MS)


def pytest_configure(config: pytest.Config) -> None:
    if not config.option.browser:
        config.option.browser = [settings.BROWSER]
    if not settings.HEADLESS:
        config.option.headed = True


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    return {
        "base_url": settings.BASE_URL,
        "viewport": settings.VIEWPORT,
        "locale": settings.LOCALE,
        **browser_context_args,
    }


@pytest.fixture
def page(page: Page) -> Page:
    page.set_default_timeout(settings.DEFAULT_TIMEOUT_MS)
    return page


def _attach_screenshot(page: Page) -> None:
    if page.is_closed():
        return
    try:
        screenshot = page.screenshot(full_page=True, timeout=5_000)
    except PlaywrightError:
        return
    allure.attach(screenshot, name="screenshot", attachment_type=allure.attachment_type.PNG)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    report = yield
    if report.when == "call" and report.failed:
        page = getattr(item, "funcargs", {}).get("page")
        if isinstance(page, Page):
            _attach_screenshot(page)
    return report


@pytest.fixture(scope="session")
def api_session() -> Generator[requests.Session, None, None]:
    session = requests.Session()
    session.headers.update({"Accept": "application/json"})
    yield session
    session.close()
