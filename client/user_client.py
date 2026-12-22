import requests
from typing import Dict, Any
from client.base_client import BaseClient


class UserClient(BaseClient):

    def get_user(self, user_id: int) -> requests.Response:
        return self.request("GET", f"/user/{user_id}")

    def get_user_cars(self, user_id: int) -> requests.Response:
        return self.request("GET", f"/user/{user_id}/cars")

    def create_user(
        self,
        first_name: str,
        second_name: str,
        age: int,
        sex: str,
        money: int | float,
        user_id: int = 0,
    ) -> requests.Response:
        payload: Dict[str, Any] = {
            "id": user_id,
            "firstName": first_name,
            "secondName": second_name,
            "age": age,
            "sex": sex,
            "money": money,
        }
        return self.request("POST", "/user", json=payload)

    def delete_user(self, user_id: int) -> requests.Response:
        return self.request("DELETE", f"/user/{user_id}")
