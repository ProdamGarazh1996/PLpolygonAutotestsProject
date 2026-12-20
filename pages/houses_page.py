import re

import allure
from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage
from utils.formatters import format_number


class CreateHousePage(BasePage):
    path = "/#/create/house"

    def __init__(self, page: Page):
        super().__init__(page)
        self.floors_input = self.page.locator("#floor_send")
        self.price_input = self.page.locator("#price_send")
        self.warm_and_covered = self.page.locator("#parking_first_send")
        self.warm_and_not_covered = self.page.locator("#parking_second_send")
        self.cold_and_covered = self.page.locator("#parking_third_send")
        self.cold_and_not_covered = self.page.locator("#parking_fourth_send")

    @allure.step("Ввести количество этажей: {floors}")
    def fill_floors(self, floors: int | str) -> None:
        self.floors_input.fill(str(floors))

    def fill_price(self, price: int | float | str) -> None:
        value = format_number(price)
        with allure.step(f"Ввести цену: {value}"):
            self.price_input.fill(value)

    @allure.step("Ввести количество тёплых крытых мест: {count}")
    def fill_warm_and_covered(self, count: int | str) -> None:
        self.warm_and_covered.fill(str(count))

    @allure.step("Ввести количество тёплых открытых мест: {count}")
    def fill_warm_and_not_covered(self, count: int | str) -> None:
        self.warm_and_not_covered.fill(str(count))

    @allure.step("Ввести количество холодных крытых мест: {count}")
    def fill_cold_and_covered(self, count: int | str) -> None:
        self.cold_and_covered.fill(str(count))

    @allure.step("Ввести количество холодных открытых мест: {count}")
    def fill_cold_and_not_covered(self, count: int | str) -> None:
        self.cold_and_not_covered.fill(str(count))

    def open_master_from_menu(self) -> "CreateHousePage":
        return CreateHousePage(self.open_in_new_tab(self.master_link))

    @allure.step("Нажать «PUSH TO API» и получить ID созданного дома")
    def push_and_get_created_house_id(self) -> int:
        response = self.click_push_to_api_and_wait_response("/house")
        assert response.ok, f"Создание дома через UI вернуло статус {response.status}: {response.text()[:500]}"
        house_id = response.json().get("id")
        assert house_id, f"В ответе на создание дома нет ID: {response.text()[:500]}"
        allure.attach(str(house_id), name="ID созданного дома", attachment_type=allure.attachment_type.TEXT)
        return int(house_id)


class ReadByHouseIdPage(BasePage):
    path = "/#/read/house"

    def __init__(self, page: Page):
        super().__init__(page)
        self.house_input = self.page.locator("#house_input")
        self.read_button = self.page.get_by_role("button", name="Read", exact=True)
        self.house_elements = self._data_rows(
            self.page.locator("//table[contains(@class, 'tableHouse')]/tbody/tr")
        )
        self.parking_elements = self._data_rows(
            self.page.locator("//table[contains(@class, 'tableParkings')]/tbody/tr")
        )
        self.user_elements = self._data_rows(
            self.page.locator("table").filter(has_text="First name:").locator("tbody > tr")
        )

    @allure.step("Ввести ID дома: {house_id}")
    def fill_house_id(self, house_id: int | str) -> None:
        self.house_input.fill(str(house_id))

    @allure.step("Нажать «Read»")
    def click_read(self) -> None:
        self.read_button.click()

    def search_house_by_id(self, house_id: int | str) -> None:
        self.fill_house_id(house_id)
        self.click_read()

    @allure.step("Дождаться загрузки дома с ID {house_id}")
    def wait_for_house(self, house_id: int | str) -> None:
        expect(self.house_elements.first.locator("td").first).to_have_text(str(house_id))

    def get_house_rows(self) -> list[list[str]]:
        return self._extract_table_data(self.house_elements)

    def get_parking_rows(self) -> list[list[str]]:
        return self._extract_table_data(self.parking_elements)

    def get_user_rows(self) -> list[list[str]]:
        return self._extract_table_data(self.user_elements)

    def user_row(self, user_id: int | str) -> Locator:
        first_cell = self.page.locator("td:first-child", has_text=re.compile(rf"^\s*{user_id}\s*$"))
        return self.user_elements.filter(has=first_cell)

    def _data_rows(self, rows_locator: Locator) -> Locator:
        return rows_locator.filter(has=self.page.locator("td"))

    @staticmethod
    def _extract_table_data(rows_locator: Locator) -> list[list[str]]:
        return [
            [cell.strip() for cell in row.locator("td").all_inner_texts()]
            for row in rows_locator.all()
        ]


class ReadAllHousesPage(BasePage):
    path = "/#/read/houses"

    def __init__(self, page: Page):
        super().__init__(page)
        self.reload_button = self.page.get_by_role("button", name="Reload")

    @allure.step("Нажать «Reload»")
    def click_reload(self) -> None:
        self.reload_button.click()

    def house_row(self, house_id: int | str) -> Locator:
        return self.page.locator(
            f"(//div//section//tbody//tr//td[text()='{str(house_id)}'])[last()]"
        )

    def get_house_cells(self, house_id: int | str) -> list[str]:
        cells = self.house_row(house_id).locator("xpath=./parent::*/td").all_inner_texts()
        return [cell.strip() for cell in cells[:3]]

    def get_parking_rows(self, house_id: int | str) -> list[list[str]]:
        rows = self.house_row(house_id).locator("xpath=./parent::*/td[4]//tr[td]").all()
        return [[cell.strip() for cell in row.locator("td").all_inner_texts()] for row in rows]
