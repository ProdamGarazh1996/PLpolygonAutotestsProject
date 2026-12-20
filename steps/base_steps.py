import allure

from pages.base_page import BasePage


class BaseSteps:

    @staticmethod
    @allure.step("Проверить сообщение об успешной отправке")
    def check_successful_message_exists(page: BasePage, code: int | None = None) -> None:
        page.check_successful_message_exists(code)