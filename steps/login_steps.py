import allure
from playwright.sync_api import Page

from pages.login_page import LoginPage


class LoginSteps:

    @staticmethod
    def login(page: Page, username: str, password: str) -> None:
        with (allure.step(f"Авторизоваться на стенде как {username}")):
            login_page = LoginPage(page)
            login_page.login(username, password)
            login_page.refresh_page()
            login_page.refresh_page()
            login_page.refresh_page()
