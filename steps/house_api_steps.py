from decimal import Decimal
from typing import Any

import allure
import requests

from client.house_client import HouseClient
from models.models import House, User
from schemas.house_schemas import HOUSE_SCHEMA
from steps.api_check_steps import ApiCheckSteps
from steps.cleanup_steps import DataCleaner


class HouseApiSteps:

    @staticmethod
    @allure.step("Прочитать JSON из ответа")
    def parse_json(response: requests.Response) -> Any:
        try:
            return response.json(parse_float=Decimal)
        except ValueError:
            raise AssertionError(
                f"{response.request.method} {response.request.url}: тело ответа не является JSON: "
                f"{response.text[:500]}"
            ) from None

    @staticmethod
    @allure.step("Получить текущие данные дома {house_id}")
    def get_current_house(house_client: HouseClient, house_id: int) -> dict:
        return HouseApiSteps.parse_json(house_client.get_house(house_id))

    @staticmethod
    @allure.step("Запомнить созданный дом для удаления после теста")
    def remember_created_house(response: requests.Response, data_cleaner: DataCleaner) -> None:
        try:
            house_id = response.json().get("id")
        except (ValueError, AttributeError):
            return
        if response.ok and house_id:
            data_cleaner.add_house(int(house_id))

    @staticmethod
    @allure.step("Не удалять дом {house_id} после теста: он удалён в тесте")
    def forget_deleted_house(response: requests.Response, data_cleaner: DataCleaner, house_id: int) -> None:
        if response.ok:
            data_cleaner.forget_house(house_id)

    @staticmethod
    def check_house_body(body: dict, expected_house: House) -> None:
        with allure.step(f"Проверить данные дома в ответе: {expected_house}"):
            house_id = body["id"]
            if expected_house.id is None:
                assert house_id > 0, f"ID созданного дома должен быть положительным, получен {house_id}"
            else:
                assert house_id == expected_house.id, (
                    f"В ответе дом с ID {house_id}, ожидался дом с ID {expected_house.id}"
                )

            actual = {"floorCount": body["floorCount"], "price": Decimal(str(body["price"]))}
            expected = {"floorCount": expected_house.floors, "price": Decimal(str(expected_house.price))}
            assert actual == expected, (
                f"Дом {house_id}: этажи и цена в ответе {actual}, ожидались {expected}"
            )

            actual_parking = sorted(
                (place["isWarm"], place["isCovered"], place["placesCount"])
                for place in body["parkingPlaces"]
                if place["placesCount"] > 0
            )
            expected_parking = sorted(
                (group.warm, group.covered, group.places_count)
                for group in expected_house.non_empty_parking_groups
            )
            assert actual_parking == expected_parking, (
                f"Дом {house_id}: парковочные места (тёплое, крытое, мест) в ответе {actual_parking}, "
                f"ожидались {expected_parking}"
            )

            ids_without_value = [place for place in body["parkingPlaces"] if place["id"] <= 0]
            assert not ids_without_value, (
                f"Дом {house_id}: у парковочных мест нет ID, присвоенного сервером: {ids_without_value}"
            )

    @staticmethod
    @allure.step("Проверить жильцов дома в ответе")
    def check_lodgers(body: dict, expected_lodgers: list[dict]) -> None:
        actual = sorted(body["lodgers"], key=lambda lodger: lodger["id"])
        expected = sorted(expected_lodgers, key=lambda lodger: lodger["id"])
        assert actual == expected, (
            f"Дом {body['id']}: жильцы в ответе {actual}, ожидались {expected}"
        )

    @staticmethod
    def expected_lodger(user: User, money: Decimal) -> dict:
        return {
            "id": user.id,
            "firstName": user.first_name,
            "secondName": user.last_name,
            "age": user.age,
            "sex": user.sex,
            "money": money,
        }

    @staticmethod
    def expected_lodger_after_settle(user: User, house: House) -> dict:
        money = Decimal(str(user.money)) - Decimal(str(house.price))
        return HouseApiSteps.expected_lodger(user, money)

    @staticmethod
    @allure.step("Проверить, что ответ совпадает с данными дома, полученными ранее")
    def check_same_house(actual: dict, expected: dict) -> None:
        actual_house = HouseApiSteps._normalize_house(actual)
        expected_house = HouseApiSteps._normalize_house(expected)
        assert actual_house == expected_house, (
            f"Дом {expected.get('id')}: GET /house вернул {actual_house}, ожидалось {expected_house}"
        )

    @staticmethod
    @allure.step("Проверить, что парковочные места дома не изменились")
    def check_parking_places_unchanged(body: dict, parking_places_before: list[dict]) -> None:
        actual = HouseApiSteps._parking_content(body["parkingPlaces"])
        expected = HouseApiSteps._parking_content(parking_places_before)
        assert actual == expected, (
            f"Дом {body['id']}: парковочные места (тёплое, крытое, мест) после изменения {actual}, "
            f"ожидались прежние {expected}"
        )

    @staticmethod
    def _normalize_house(house: dict) -> dict:
        return {
            **house,
            "price": Decimal(str(house["price"])),
            "parkingPlaces": sorted(house["parkingPlaces"], key=lambda place: place["id"]),
            "lodgers": sorted(house["lodgers"], key=lambda lodger: lodger["id"]),
        }

    @staticmethod
    def _parking_content(parking_places: list[dict]) -> list[tuple]:
        return sorted((place["isWarm"], place["isCovered"], place["placesCount"]) for place in parking_places)

    @staticmethod
    @allure.step("Проверить тело ответа на удаление дома")
    def check_deleted_house_response(response: requests.Response, deleted_house: House) -> None:
        if response.status_code == 204:
            ApiCheckSteps.check_empty_body(response)
            return
        ApiCheckSteps.check_json_content_type(response)
        body = HouseApiSteps.parse_json(response)
        ApiCheckSteps.check_json_schema(body, HOUSE_SCHEMA, "Дом")
        HouseApiSteps.check_house_body(body, deleted_house)
