import json

import allure
import pytest
from playwright.sync_api import Page, expect

from config import settings
from data.test_data import EXPECTED_USER_12, USER_ID
from pages.login_page import LoginPage
from pages.swagger_page import SwaggerPage


@pytest.mark.smoke
@allure.title("Открытие Swagger UI (dev)")
def test_open_swagger_ui_dev(page: Page) -> None:
    LoginPage(page).login(settings.USER_LOGIN, settings.USER_PASSWORD)

    swagger = SwaggerPage(page)
    swagger.open_from_menu()
    swagger.expect_loaded()

    swagger.user_summary.click()
    swagger.try_user.click()
    swagger.user_id.fill(str(USER_ID))
    swagger.execute_user.click()

    expect(swagger.response_code).to_have_text("200")
    expect(swagger.response_body).to_be_visible()
    assert json.loads(swagger.response_body.inner_text()) == EXPECTED_USER_12


@pytest.mark.smoke
@allure.title("Открытие Swagger-master MVC")
def test_open_swagger_master_mvc (page: Page) -> None:
    LoginPage(page).login(settings.USER_LOGIN, settings.USER_PASSWORD)

    swagger = SwaggerPage(page)
    master = swagger.open_master_from_menu()
    master.expect_master_loaded()

    master.user_summary.click()
    master.try_user.click()
    master.user_id.fill(str(USER_ID))
    master.execute_user.click()

    expect(master.response_code).to_have_text("200")
    expect(master.response_body).to_be_visible()
    assert json.loads(master.response_body.inner_text()) == EXPECTED_USER_12
