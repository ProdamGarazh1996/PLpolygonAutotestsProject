from decimal import Decimal

import allure
import pytest

from client.user_client import UserClient
from data.test_data import USER_ID
from db.db_client import DbClient
from steps.db_steps import DbSteps


@pytest.mark.smoke
@allure.title("Получение автомобилей пользователя через API и сверка с БД")
def test_get_user_cars(user_client: UserClient, db_client: DbClient) -> None:
    response = user_client.get_user_cars(USER_ID)
    assert response.status_code == 200
    actual_cars = response.json(parse_float=Decimal)

    DbSteps.check_user_cars_in_db(db_client, USER_ID, actual_cars)
