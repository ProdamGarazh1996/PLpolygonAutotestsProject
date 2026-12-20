import allure
from playwright.sync_api import Page

from pages.base_page import BasePage


class SettleOrEvictUserPage(BasePage):
    path = "/#/update/houseAndUser"

    def __init__(self, page: Page):
        super().__init__(page)
        self.user_id_input = self.page.locator("#id_send")
        self.house_id_input = self.page.locator("#house_send")
        self.settle_radio_button = self.page.locator("input[type='radio'][value='settle' i]")
        self.evict_radio_button = self.page.locator("input[type='radio'][value='evict' i]")

    @allure.step("Ввести ID пользователя: {user_id}")
    def fill_user_id(self, user_id: int | str) -> None:
        self.user_id_input.fill(str(user_id))

    @allure.step("Ввести ID дома: {house_id}")
    def fill_house_id(self, house_id: int | str) -> None:
        self.house_id_input.fill(str(house_id))

    @allure.step("Выбрать «SETTLE»")
    def click_settle_radio_button(self) -> None:
        self.settle_radio_button.check()

    @allure.step("Выбрать «EVICT»")
    def click_evict_radio_button(self) -> None:
        self.evict_radio_button.check()
