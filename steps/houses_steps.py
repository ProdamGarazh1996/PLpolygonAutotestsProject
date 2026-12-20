from dataclasses import replace

import allure
from playwright.sync_api import Page, expect

from config import settings
from models.models import House, User
from pages.houses_page import CreateHousePage, ReadAllHousesPage, ReadByHouseIdPage
from utils.formatters import format_number


class HouseSteps:

    @staticmethod
    @allure.step("Заполнить форму создания дома: {house}")
    def fill_house_data(create_house_page: CreateHousePage, house: House) -> None:
        create_house_page.fill_floors(house.floors)
        create_house_page.fill_price(house.price)
        create_house_page.fill_warm_and_covered(house.warm_and_covered.places_count)
        create_house_page.fill_warm_and_not_covered(house.warm_not_covered.places_count)
        create_house_page.fill_cold_and_covered(house.cold_and_covered.places_count)
        create_house_page.fill_cold_and_not_covered(house.cold_not_covered.places_count)

    @staticmethod
    @allure.step("Создать дом через UI: {house}")
    def create_house(create_house_page: CreateHousePage, house: House) -> House:
        HouseSteps.fill_house_data(create_house_page, house)
        house_id = create_house_page.push_and_get_created_house_id()
        create_house_page.check_successful_message_exists(code=201)
        return replace(house, id=house_id)

    @staticmethod
    @allure.step("Перейти на страницу создания дома после авторизации")
    def go_to_house_creation_page_after_authorization(page: Page) -> CreateHousePage:
        create_house_page = CreateHousePage(page)
        create_house_page.click_on_specific_dropdown("Houses")
        create_house_page.click_on_specific_dropdown_item("#/create/house")
        return create_house_page

    @staticmethod
    @allure.step("Перейти на страницу получения дома по ID")
    def go_to_read_one_by_id_page_after_authorization(page: Page) -> ReadByHouseIdPage:
        read_by_house_id = ReadByHouseIdPage(page)
        read_by_house_id.click_on_specific_dropdown("Houses")
        read_by_house_id.click_on_specific_dropdown_item("#/read/house")
        return read_by_house_id


    @staticmethod
    @allure.step("Перейти на страницу чтения всех домов")
    def go_to_read_all_houses_page_after_authorization(page: Page) -> ReadAllHousesPage:
        read_all_houses_page = ReadAllHousesPage(page)
        read_all_houses_page.click_on_specific_dropdown("Houses")
        read_all_houses_page.click_on_specific_dropdown_item("#/read/houses")
        return read_all_houses_page

    @staticmethod
    @allure.step("Найти дом с ID {house_id} на странице поиска по ID")
    def find_house_by_id(read_page: ReadByHouseIdPage, house_id: int) -> None:
        read_page.search_house_by_id(house_id)
        read_page.wait_for_house(house_id)

    @staticmethod
    @allure.step("Проверить данные дома на странице: {expected_house}")
    def check_house_data(read_page: ReadByHouseIdPage, expected_house: House) -> None:
        house_rows = read_page.get_house_rows()
        assert house_rows, f"Данные по дому с ID '{expected_house.id}' не найдены в таблице"

        actual = house_rows[0]
        assert {"ID": actual[0], "Этажей": actual[1], "Цена": actual[2]} == {
            "ID": str(expected_house.id),
            "Этажей": str(expected_house.floors),
            "Цена": format_number(expected_house.price),
        }, "Данные дома на странице не совпадают с ожидаемыми"

        HouseSteps._check_parking_rows(read_page.get_parking_rows(), expected_house)

    @staticmethod
    @allure.step("Проверить, что пользователь {user} живёт в доме")
    def check_user_settled_in_house(read_page: ReadByHouseIdPage, user: User) -> None:
        user_row = read_page.user_row(user.id)
        expect(user_row, f"Пользователь с ID '{user.id}' не найден в списке жильцов дома").to_have_count(1)

        cells = [cell.strip() for cell in user_row.locator("td").all_inner_texts()]
        actual = dict(zip(("ID", "Имя", "Фамилия", "Возраст", "Пол", "Деньги"), cells))
        expected = {
            "ID": str(user.id),
            "Имя": user.first_name,
            "Фамилия": user.last_name,
            "Возраст": str(user.age),
            "Пол": user.sex,
            "Деньги": format_number(user.money),
        }
        assert actual == expected, f"Данные жильца с ID '{user.id}' не совпадают с ожидаемыми"

    @staticmethod
    @allure.step("Проверить, что пользователя {user} нет среди жильцов дома")
    def check_user_not_in_house(read_page: ReadByHouseIdPage, user: User) -> None:
        expect(
            read_page.user_row(user.id),
            f"Пользователь с ID '{user.id}' всё ещё в списке жильцов дома",
        ).to_have_count(0)

    @staticmethod
    @allure.step("Проверить, что дом есть на странице всех домов: {house}")
    def check_house_in_all_houses(all_houses_page: ReadAllHousesPage, house: House) -> None:
        all_houses_page.click_reload()

        with allure.step(f"Дождаться строки дома с ID {house.id}"):
            expect(all_houses_page.page.locator("#root > div > section > div > table > tbody")).not_to_be_empty(timeout=60000)
            all_houses_page.house_row(house.id).scroll_into_view_if_needed()
            expect(
                all_houses_page.house_row(house.id),
                f"Дом с ID '{house.id}' не найден в списке всех домов",
            ).to_have_count(1, timeout=60000)

        with allure.step("Проверить данные дома в списке"):
            cells = all_houses_page.get_house_cells(house.id)
            assert {"ID": cells[0], "Этажей": cells[1], "Цена": cells[2]} == {
                "ID": str(house.id),
                "Этажей": str(house.floors),
                "Цена": format_number(house.price),
            }, "Данные дома в списке всех домов не совпадают с ожидаемыми"

        HouseSteps._check_parking_rows(all_houses_page.get_parking_rows(house.id), house)

    @staticmethod
    @allure.step("Проверить парковочные места дома")
    def _check_parking_rows(rows: list[list[str]], house: House) -> None:
        actual = sorted(
            (row[1], row[2], int(row[3]))
            for row in rows
            if int(row[3]) > 0
        )
        expected = sorted(
            (group.warm_text, group.covered_text, group.places_count)
            for group in house.non_empty_parking_groups
        )
        assert actual == expected, "Парковочные места дома не совпадают с ожидаемыми"
