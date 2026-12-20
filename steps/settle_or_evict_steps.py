import allure
from playwright.sync_api import Page

from pages.settle_or_evict_page import SettleOrEvictUserPage


class SettleOrEvictSteps:

    @staticmethod
    @allure.step("Заселить пользователя {user_id} в дом {house_id} через UI")
    def settle_user(settle_page: SettleOrEvictUserPage, user_id: int, house_id: int) -> None:
        settle_page.open()
        settle_page.fill_user_id(user_id)
        settle_page.fill_house_id(house_id)
        settle_page.click_settle_radio_button()
        settle_page.click_push_to_api()
        settle_page.check_successful_message_exists()

    @staticmethod
    @allure.step("Выселить пользователя {user_id} из дома {house_id} через UI")
    def evict_user(evict_page: SettleOrEvictUserPage, user_id: int, house_id: int) -> None:
        evict_page.open()
        evict_page.fill_user_id(user_id)
        evict_page.fill_house_id(house_id)
        evict_page.click_evict_radio_button()
        evict_page.click_push_to_api()
        evict_page.check_successful_message_exists()

    @staticmethod
    @allure.step("Перейти на страницу получения заселения и выселения пользователя")
    def go_to_read_one_by_id_page_after_authorization(page: Page) -> SettleOrEvictUserPage:
        settle_or_evict_user_page = SettleOrEvictUserPage(page)
        settle_or_evict_user_page.click_on_specific_dropdown("Houses")
        settle_or_evict_user_page.click_on_specific_dropdown_item("#/update/houseAndUser")
        return settle_or_evict_user_page
