from dataclasses import replace
import allure
import pytest

from client.house_client import HouseClient
from data.test_data import HouseApiStatus, Houses, HouseUpdate
from db.db_client import DbClient
from models.models import House, User
from schemas.house_schemas import HOUSE_SCHEMA
from steps.api_check_steps import ApiCheckSteps
from steps.api_steps import ApiSteps
from steps.cleanup_steps import DataCleaner
from steps.db_steps import DbSteps
from steps.house_api_steps import HouseApiSteps

HOUSES = [
    pytest.param(Houses.ONE_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE, id="1-floor"),
    pytest.param(Houses.TWO_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE, id="2-floors"),
    pytest.param(Houses.THREE_FLOOR_HOUSE_WITH_VARIOUS_PARKING_PLACES, id="3-floors-all-parking-types"),
]


@allure.epic("PFLB Test-API")
@allure.feature("Дома: REST API")
@pytest.mark.api
@pytest.mark.regression
class TestHousesApi:

    @allure.story("GET /house/{houseId}")
    @allure.title("Получение дома с жильцом по ID")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_house_by_id(
        self, house_client: HouseClient, db_client: DbClient, created_house: House, settled_user: User
    ):
        response = house_client.get_house(created_house.id, raise_for_status=False)

        ApiCheckSteps.check_status_code(response, HouseApiStatus.GET)
        ApiCheckSteps.check_json_content_type(response)
        body = HouseApiSteps.parse_json(response)
        ApiCheckSteps.check_json_schema(body, HOUSE_SCHEMA, "Дом")
        HouseApiSteps.check_house_body(body, created_house)
        HouseApiSteps.check_lodgers(body, [HouseApiSteps.expected_lodger_after_settle(settled_user, created_house)])
        DbSteps.check_house_response_in_db(db_client, body)

    @allure.story("POST /house")
    @allure.title("Создание дома: {house}")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("house", HOUSES)
    def test_create_house(
        self, house_client: HouseClient, db_client: DbClient, data_cleaner: DataCleaner, house: House
    ):
        response = house_client.create_house(
            floor_count=house.floors,
            price=house.price,
            parking_places=ApiSteps.build_parking_places(house),
            raise_for_status=False,
        )
        HouseApiSteps.remember_created_house(response, data_cleaner)

        ApiCheckSteps.check_status_code(response, HouseApiStatus.CREATE)
        ApiCheckSteps.check_json_content_type(response)
        body = HouseApiSteps.parse_json(response)
        ApiCheckSteps.check_json_schema(body, HOUSE_SCHEMA, "Дом")
        HouseApiSteps.check_house_body(body, house)
        HouseApiSteps.check_lodgers(body, [])
        DbSteps.check_house_response_in_db(db_client, body)

        get_response = house_client.get_house(body["id"], raise_for_status=False)
        ApiCheckSteps.check_status_code(get_response, HouseApiStatus.GET)
        HouseApiSteps.check_same_house(HouseApiSteps.parse_json(get_response), body)

    @allure.story("PUT /house/{houseId}")
    @allure.title("Изменение этажности и цены дома")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_update_house(self, house_client: HouseClient, db_client: DbClient, created_house: House):
        house_before = HouseApiSteps.get_current_house(house_client, created_house.id)
        expected_house = replace(created_house, floors=HouseUpdate.floors, price=HouseUpdate.price)

        response = house_client.update_house(
            house_id=created_house.id,
            floor_count=expected_house.floors,
            price=expected_house.price,
            parking_places=house_before["parkingPlaces"],
            raise_for_status=False,
        )

        ApiCheckSteps.check_status_code(response, HouseApiStatus.UPDATE)
        ApiCheckSteps.check_json_content_type(response)
        body = HouseApiSteps.parse_json(response)
        ApiCheckSteps.check_json_schema(body, HOUSE_SCHEMA, "Дом")
        HouseApiSteps.check_house_body(body, expected_house)
        HouseApiSteps.check_parking_places_unchanged(body, house_before["parkingPlaces"])
        DbSteps.check_house_response_in_db(db_client, body)

        get_response = house_client.get_house(created_house.id, raise_for_status=False)
        ApiCheckSteps.check_status_code(get_response, HouseApiStatus.GET)
        HouseApiSteps.check_same_house(HouseApiSteps.parse_json(get_response), body)

    @allure.story("DELETE /house/{houseId}")
    @allure.title("Удаление дома")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_delete_house(
        self, house_client: HouseClient, db_client: DbClient, data_cleaner: DataCleaner, created_house: House
    ):
        response = house_client.delete_house(created_house.id, raise_for_status=False)
        HouseApiSteps.forget_deleted_house(response, data_cleaner, created_house.id)

        ApiCheckSteps.check_status_code(response, HouseApiStatus.DELETE)
        HouseApiSteps.check_deleted_house_response(response, created_house)
        DbSteps.check_house_not_in_db(db_client, created_house.id)

        get_response = house_client.get_house(created_house.id, raise_for_status=False)
        ApiCheckSteps.check_status_code(get_response, HouseApiStatus.GET_DELETED)
        ApiCheckSteps.check_empty_body(get_response)

    @allure.story("POST /house/{houseId}/settle/{userId}")
    @allure.title("Заселение пользователя в дом")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_settle_user(
        self, house_client: HouseClient, db_client: DbClient, created_house: House, created_user: User
    ):
        response = house_client.settle_user(created_house.id, created_user.id, raise_for_status=False)

        ApiCheckSteps.check_status_code(response, HouseApiStatus.SETTLE)
        ApiCheckSteps.check_json_content_type(response)
        body = HouseApiSteps.parse_json(response)
        ApiCheckSteps.check_json_schema(body, HOUSE_SCHEMA, "Дом")
        HouseApiSteps.check_house_body(body, created_house)
        HouseApiSteps.check_lodgers(body, [HouseApiSteps.expected_lodger_after_settle(created_user, created_house)])
        DbSteps.check_house_response_in_db(db_client, body)

        get_response = house_client.get_house(created_house.id, raise_for_status=False)
        ApiCheckSteps.check_status_code(get_response, HouseApiStatus.GET)
        HouseApiSteps.check_same_house(HouseApiSteps.parse_json(get_response), body)
