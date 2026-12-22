import os
from typing import Generator, Optional

import allure
import allure_commons
import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import Page, expect

from client.auth_client import AuthClient
from client.house_client import HouseClient
from client.user_client import UserClient
from config import settings
from config.logger import get_logger, setup_logging
from data.test_data import Houses, Users
from db.db_client import DbClient
from models.models import House, User
from steps.api_steps import ApiSteps
from steps.cleanup_steps import DataCleaner
from utils.allure_step_logger import AllureStepLogger

os.environ.setdefault("PW_TEST_SCREENSHOT_NO_FONTS_READY", "1")
expect.set_options(timeout=settings.EXPECT_TIMEOUT_MS)

logger = get_logger("tests")
step_logger = AllureStepLogger()
STEP_LOGGER_NAME = "autotests_step_logger"


def pytest_configure(config: pytest.Config) -> None:
    if not config.option.browser:
        config.option.browser = [settings.BROWSER]
    if not settings.HEADLESS:
        config.option.headed = True

    setup_logging()
    if allure_commons.plugin_manager.get_plugin(STEP_LOGGER_NAME) is None:
        allure_commons.plugin_manager.register(step_logger, name=STEP_LOGGER_NAME)


def pytest_unconfigure(config: pytest.Config) -> None:
    if allure_commons.plugin_manager.get_plugin(STEP_LOGGER_NAME) is not None:
        allure_commons.plugin_manager.unregister(name=STEP_LOGGER_NAME)


def pytest_runtest_logstart(nodeid: str, location: tuple) -> None:
    step_logger.reset()
    logger.info("========== Старт теста: %s", nodeid)


def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    if report.when == "call" or (report.when == "setup" and not report.passed):
        logger.info("========== Результат теста %s: %s", report.nodeid, report.outcome.upper())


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
def api_url() -> str:
    if not settings.API_URL:
        pytest.fail("Не задан API_URL: укажите в .env адрес REST API стенда", pytrace=False)
    return settings.API_URL


@pytest.fixture(scope="session")
def api_token(api_url: str) -> Optional[str]:
    if not (settings.USER_LOGIN and settings.USER_PASSWORD):
        return None
    client = AuthClient(api_url, timeout=settings.API_TIMEOUT_S)
    try:
        with allure.step("Авторизоваться в API"):
            return client.login(settings.USER_LOGIN, settings.USER_PASSWORD)
    finally:
        client.close()


@pytest.fixture(scope="session")
def house_client(api_url: str, api_token: Optional[str]) -> Generator[HouseClient, None, None]:
    client = HouseClient(api_url, timeout=settings.API_TIMEOUT_S, token=api_token)
    yield client
    client.close()


@pytest.fixture(scope="session")
def user_client(api_url: str, api_token: Optional[str]) -> Generator[UserClient, None, None]:
    client = UserClient(api_url, timeout=settings.API_TIMEOUT_S, token=api_token)
    yield client
    client.close()


@pytest.fixture(scope="session")
def db_client() -> Generator[DbClient, None, None]:
    required = {
        "DB_HOST": settings.DB_HOST,
        "DB_NAME": settings.DB_NAME,
        "DB_USER": settings.DB_USER,
        "DB_PASSWORD": settings.DB_PASSWORD,
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        pytest.fail(f"Не заданы настройки базы данных: {', '.join(missing)}", pytrace=False)
    client = DbClient(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        dbname=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
    )
    yield client
    client.close()


@pytest.fixture
def data_cleaner(house_client: HouseClient, user_client: UserClient) -> Generator[DataCleaner, None, None]:
    cleaner = DataCleaner(house_client, user_client)
    yield cleaner
    cleaner.delete_all()


@pytest.fixture
def created_house(request: pytest.FixtureRequest, house_client: HouseClient, data_cleaner: DataCleaner) -> House:
    house = getattr(request, "param", Houses.DEFAULT_HOUSE)
    created = ApiSteps.create_house(house_client, house)
    data_cleaner.add_house(created.id)
    return created


@pytest.fixture
def created_user(request: pytest.FixtureRequest, user_client: UserClient, data_cleaner: DataCleaner) -> User:
    user = getattr(request, "param", Users.default_user)
    created = ApiSteps.create_user(user_client, user)
    data_cleaner.add_user(created.id)
    return created


@pytest.fixture
def settled_user(house_client: HouseClient, created_house: House, created_user: User) -> User:
    ApiSteps.settle_user(house_client, created_house.id, created_user.id)
    return created_user
