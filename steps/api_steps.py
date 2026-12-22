from dataclasses import replace

import allure

from client.house_client import HouseClient
from client.user_client import UserClient
from models.models import House, User


class ApiSteps:

    @staticmethod
    def build_parking_places(house: House) -> list[dict]:
        return [
            {"id": 0, "isWarm": group.warm, "isCovered": group.covered, "placesCount": group.places_count}
            for group in house.non_empty_parking_groups
        ]

    @staticmethod
    @allure.step("Создать дом через API: {house}")
    def create_house(house_client: HouseClient, house: House) -> House:
        response = house_client.create_house(
            floor_count=house.floors,
            price=house.price,
            parking_places=ApiSteps.build_parking_places(house),
        )
        house_id = response.json().get("id")
        assert house_id, f"В ответе на создание дома нет ID: {response.text[:500]}"
        return replace(house, id=int(house_id))

    @staticmethod
    @allure.step("Создать пользователя через API: {user}")
    def create_user(user_client: UserClient, user: User) -> User:
        response = user_client.create_user(
            first_name=user.first_name,
            second_name=user.last_name,
            age=user.age,
            sex=user.sex,
            money=user.money,
        )
        user_id = response.json().get("id")
        assert user_id, f"В ответе на создание пользователя нет ID: {response.text[:500]}"
        return replace(user, id=int(user_id))

    @staticmethod
    @allure.step("Заселить пользователя {user_id} в дом {house_id} через API")
    def settle_user(house_client: HouseClient, house_id: int, user_id: int) -> None:
        house_client.settle_user(house_id, user_id)

    @staticmethod
    @allure.step("Выселить пользователя {user_id} из дома {house_id} через API")
    def evict_user(house_client: HouseClient, house_id: int, user_id: int) -> None:
        house_client.evict_user(house_id, user_id)

    @staticmethod
    @allure.step("Удалить пользователя {user_id} через API")
    def delete_user(user_client: UserClient, user_id: int) -> None:
        user_client.delete_user(user_id)

    @staticmethod
    @allure.step("Удалить дом {house_id} через API")
    def delete_house(house_client: HouseClient, house_id: int) -> None:
        house_client.delete_house(house_id)
