import warnings

import allure

from client.house_client import HouseClient
from client.user_client import UserClient
from steps.api_steps import ApiSteps


class DataCleaner:

    def __init__(self, house_client: HouseClient, user_client: UserClient):
        self.house_client = house_client
        self.user_client = user_client
        self.user_ids: list[int] = []
        self.house_ids: list[int] = []

    def add_user(self, user_id: int) -> None:
        self.user_ids.append(user_id)

    def add_house(self, house_id: int) -> None:
        self.house_ids.append(house_id)

    def forget_house(self, house_id: int) -> None:
        if house_id in self.house_ids:
            self.house_ids.remove(house_id)

    def delete_all(self) -> None:
        if not self.user_ids and not self.house_ids:
            return

        errors = []
        with allure.step("Удалить тестовые данные через API"):
            for house_id in self.house_ids:
                try:
                    self._evict_lodgers(house_id)
                except Exception as error:
                    errors.append(f"выселение жильцов из дома {house_id}: {error}")
            for user_id in reversed(self.user_ids):
                try:
                    ApiSteps.delete_user(self.user_client, user_id)
                except Exception as error:
                    errors.append(f"пользователь {user_id}: {error}")
            for house_id in reversed(self.house_ids):
                try:
                    ApiSteps.delete_house(self.house_client, house_id)
                except Exception as error:
                    errors.append(f"дом {house_id}: {error}")

        self.user_ids.clear()
        self.house_ids.clear()
        if errors:
            warnings.warn("Не удалось удалить тестовые данные: " + "; ".join(errors), stacklevel=2)

    def _evict_lodgers(self, house_id: int) -> None:
        response = self.house_client.get_house(house_id, raise_for_status=False)
        if response.status_code != 200:
            return
        for lodger in response.json().get("lodgers", []):
            ApiSteps.evict_user(self.house_client, house_id, lodger["id"])
