from decimal import Decimal

import allure

from db.db_client import DbClient
from models.models import House


class DbSteps:

    @staticmethod
    @allure.step("Сверить ответ API с данными пользователя {user_id} в БД")
    def check_user_in_db(db_client: DbClient, user_id: int, response: dict) -> None:
        person = db_client.get_person(user_id)
        assert person is not None, f"Пользователь с ID {user_id} не найден в таблице person"
        assert response == {
            "id": person["id"],
            "firstName": person["first_name"],
            "secondName": person["second_name"],
            "age": person["age"],
            "sex": {True: "MALE", False: "FEMALE"}[person["sex"]],
            "money": person["money"],
        }

    @staticmethod
    @allure.step("Проверить дом в базе данных: {house}")
    def check_house_in_db(db_client: DbClient, house: House) -> None:
        house_row = db_client.get_house(house.id)
        assert house_row is not None, f"Дом с ID '{house.id}' не найден в таблице house"
        assert {"floor_count": house_row["floor_count"], "price": Decimal(house_row["price"])} == {
            "floor_count": house.floors,
            "price": Decimal(str(house.price)),
        }, "Данные дома в таблице house не совпадают с ожидаемыми"

        parking_rows = db_client.get_parking_places(house.id)
        actual_parking = sorted(
            (row["is_warm"], row["is_covered"], row["places_count"])
            for row in parking_rows
            if row["places_count"] > 0
        )
        expected_parking = sorted(
            (group.warm, group.covered, group.places_count)
            for group in house.non_empty_parking_groups
        )
        assert actual_parking == expected_parking, "Парковочные места в таблице parking_place не совпадают с ожидаемыми"
