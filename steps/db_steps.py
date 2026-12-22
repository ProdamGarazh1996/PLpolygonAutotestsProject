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
    @allure.step("Сверить автомобили пользователя {user_id} с БД")
    def check_user_cars_in_db(db_client: DbClient, user_id: int, response: object) -> None:
        expected_cars = db_client.get_user_cars(user_id)
        assert expected_cars, f"У пользователя {user_id} в БД нет автомобилей"

        assert isinstance(response, list), (
            f"Ожидался список автомобилей, получен {type(response).__name__}"
        )
        actual_cars = sorted(response, key=lambda car: car["id"])
        assert actual_cars == expected_cars, (
            f"Список автомобилей пользователя {user_id} в API отличается от списка в БД"
        )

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

    @staticmethod
    def check_house_response_in_db(db_client: DbClient, body: dict) -> None:
        house_id = body["id"]
        with allure.step(f"Сверить дом {house_id} из ответа API с базой данных"):
            house_row = db_client.get_house(house_id)
            assert house_row is not None, f"Дом с ID {house_id} из ответа API не найден в таблице house"

            api_house = {"floorCount": body["floorCount"], "price": Decimal(str(body["price"]))}
            db_house = {"floorCount": house_row["floor_count"], "price": house_row["price"]}
            assert api_house == db_house, (
                f"Дом {house_id}: этажи и цена в ответе API {api_house}, в таблице house {db_house}"
            )

            api_parking = sorted(body["parkingPlaces"], key=lambda place: place["id"])
            db_parking = [
                {
                    "id": row["id"],
                    "isWarm": row["is_warm"],
                    "isCovered": row["is_covered"],
                    "placesCount": row["places_count"],
                }
                for row in db_client.get_parking_places(house_id)
            ]
            assert api_parking == db_parking, (
                f"Дом {house_id}: парковочные места в ответе API {api_parking}, "
                f"в таблице parking_place {db_parking}"
            )

            api_lodgers = sorted(body["lodgers"], key=lambda lodger: lodger["id"])
            db_lodgers = [
                {
                    "id": row["id"],
                    "firstName": row["first_name"],
                    "secondName": row["second_name"],
                    "age": row["age"],
                    "sex": {True: "MALE", False: "FEMALE"}[row["sex"]],
                    "money": row["money"],
                }
                for row in db_client.get_house_lodgers(house_id)
            ]
            assert api_lodgers == db_lodgers, (
                f"Дом {house_id}: жильцы в ответе API {api_lodgers}, в таблице person {db_lodgers}"
            )

    @staticmethod
    def check_house_not_in_db(db_client: DbClient, house_id: int) -> None:
        with allure.step(f"Проверить, что дома {house_id} нет в базе данных"):
            house_row = db_client.get_house(house_id)
            assert house_row is None, f"Удалённый дом {house_id} всё ещё есть в таблице house: {house_row}"
            parking_rows = db_client.get_parking_places(house_id)
            assert not parking_rows, (
                f"После удаления дома {house_id} в таблице parking_place остались его места: {parking_rows}"
            )
            lodgers = db_client.get_house_lodgers(house_id)
            assert not lodgers, (
                f"После удаления дома {house_id} в таблице person остались его жильцы: {lodgers}"
            )
