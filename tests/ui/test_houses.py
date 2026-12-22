import allure
import pytest
from playwright.sync_api import Page

from config import settings
from data.test_data import Houses
from db.db_client import DbClient
from models.models import House, User
from steps.cleanup_steps import DataCleaner
from steps.db_steps import DbSteps
from steps.houses_steps import HouseSteps
from steps.login_steps import LoginSteps
from steps.settle_or_evict_steps import SettleOrEvictSteps

HOUSES = [
    pytest.param(Houses.ONE_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE, id="1-floor"),
    pytest.param(Houses.TWO_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE, id="2-floors"),
    pytest.param(Houses.THREE_FLOOR_HOUSE_WITH_VARIOUS_PARKING_PLACES, id="3-floors-all-parking-types"),
]


@allure.epic("PFLB Test-API")
@allure.feature("Дома")
@pytest.mark.ui
@pytest.mark.regression
class TestHouses:

    @allure.story("Создание дома")
    @allure.title("Создание дома через UI и проверка в базе данных: {house}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("house", HOUSES)
    def test_create_house_and_check_in_db(
        self, page: Page, db_client: DbClient, data_cleaner: DataCleaner, house: House
    ):
        LoginSteps.login(page, settings.USER_LOGIN, settings.USER_PASSWORD)
        create_house_page = HouseSteps.go_to_house_creation_page_after_authorization(page)
        created_house = HouseSteps.create_house(create_house_page, house)
        data_cleaner.add_house(created_house.id)
        DbSteps.check_house_in_db(db_client, created_house)

    @allure.story("Поиск дома по ID")
    @allure.title("Поиск дома по ID: {created_house}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("created_house", HOUSES, indirect=True)
    def test_find_house_by_id(self, page: Page, created_house: House):
        LoginSteps.login(page, settings.USER_LOGIN, settings.USER_PASSWORD)
        read_by_house_id = HouseSteps.go_to_read_one_by_id_page_after_authorization(page)
        HouseSteps.find_house_by_id(read_by_house_id, created_house.id)
        HouseSteps.check_house_data(read_by_house_id, created_house)

    @allure.story("Заселение пользователя")
    @allure.title("Заселение пользователя в дом (SETTLE)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_settle_user(self, page: Page, created_house: House, created_user: User):
        LoginSteps.login(page, settings.USER_LOGIN, settings.USER_PASSWORD)
        settle_or_evict_page = SettleOrEvictSteps.go_to_read_one_by_id_page_after_authorization(page)
        SettleOrEvictSteps.settle_user(settle_or_evict_page, created_user.id, created_house.id)
        read_by_house_id = HouseSteps.go_to_read_one_by_id_page_after_authorization(page)
        HouseSteps.find_house_by_id(read_by_house_id, created_house.id)
        created_user.money = created_user.money - created_house.price
        HouseSteps.check_user_settled_in_house(read_by_house_id, created_user)

    @allure.story("Выселение пользователя")
    @allure.title("Выселение пользователя из дома (EVICT)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_evict_user(self, page: Page, created_house: House, settled_user: User):
        LoginSteps.login(page, settings.USER_LOGIN, settings.USER_PASSWORD)
        settle_or_evict_page = SettleOrEvictSteps.go_to_read_one_by_id_page_after_authorization(page)
        SettleOrEvictSteps.evict_user(settle_or_evict_page, settled_user.id, created_house.id)
        read_by_house_id = HouseSteps.go_to_read_one_by_id_page_after_authorization(page)
        HouseSteps.find_house_by_id(read_by_house_id, created_house.id)
        HouseSteps.check_user_not_in_house(read_by_house_id, settled_user)

    @allure.story("Список всех домов")
    @allure.title("Созданный дом есть в списке всех домов")
    @allure.severity(allure.severity_level.NORMAL)
    def test_created_house_in_all_houses(self, page: Page, created_house: House):
        LoginSteps.login(page, settings.USER_LOGIN, settings.USER_PASSWORD)
        read_all_houses_page = HouseSteps.go_to_read_all_houses_page_after_authorization(page)
        HouseSteps.check_house_in_all_houses(read_all_houses_page, created_house)
