import json
from decimal import Decimal

import allure
import pytest
from playwright.sync_api import Page, expect

from config import settings
from data.test_data import USER_ID
from db.db_client import DbClient
from pages.login_page import LoginPage
from pages.swagger_page import SwaggerPage
from steps.db_steps import DbSteps


@pytest.mark.smoke
@pytest.mark.parametrize("version", ["dev", "master"])
@allure.title("Проверка пользователя в Swagger ({version}) по данным БД")
def test_swagger_user(page: Page, db_client: DbClient, version: str) -> None:
    LoginPage(page).login(settings.USER_LOGIN, settings.USER_PASSWORD)

    swagger = SwaggerPage(page)
    if version == "master":
        swagger = swagger.open_master_from_menu()
        swagger.expect_master_loaded()
    else:
        swagger.open_from_menu()
        swagger.expect_loaded()

    swagger.user_summary.click()
    swagger.try_user.click()
    swagger.user_id.fill(str(USER_ID))
    swagger.execute_user.click()

    expect(swagger.response_code).to_have_text("200")
    expect(swagger.response_body).to_be_visible()
    response = json.loads(swagger.response_body.inner_text(), parse_float=Decimal)
    DbSteps.check_user_in_db(db_client, USER_ID, response)
