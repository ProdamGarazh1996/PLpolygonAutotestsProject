from decimal import Decimal

import allure
import pytest

from client.user_client import UserClient
from data.test_data import USER_ID
from db.db_client import DbClient


@pytest.mark.smoke
@allure.title("Получение автомобилей пользователя через API и сверка с БД")
def test_get_user_cars(user_client: UserClient, db_client: DbClient) -> None:
    expected_cars = db_client.get_user_cars(USER_ID)
    assert expected_cars, f"У пользователя {USER_ID} в БД нет автомобилей"

    response = user_client.get_user_cars(USER_ID)
    assert response.status_code == 200
    actual_cars = response.json(parse_float=Decimal)

    with allure.step("Сверить список автомобилей с БД"):
        assert isinstance(actual_cars, list)
        assert sorted(actual_cars, key=lambda car: car["id"]) == expected_cars
