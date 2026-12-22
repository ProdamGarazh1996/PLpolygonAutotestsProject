from typing import Any, Dict, List, Optional

import requests

from client.base_client import BaseClient


class HouseClient(BaseClient):

    def get_house(self, house_id: int, raise_for_status: bool = True) -> requests.Response:
        return self.request("GET", f"/house/{house_id}", raise_for_status=raise_for_status)

    def create_house(
        self,
        floor_count: int,
        price: int | float,
        parking_places: List[Dict[str, Any]],
        lodgers: Optional[List[Dict[str, Any]]] = None,
        house_id: int = 0,
        raise_for_status: bool = True,
    ) -> requests.Response:
        payload: Dict[str, Any] = {
            "id": house_id,
            "floorCount": floor_count,
            "price": price,
            "parkingPlaces": parking_places,
            "lodgers": lodgers or [],
        }
        return self.request("POST", "/house", json=payload, raise_for_status=raise_for_status)

    def update_house(
        self,
        house_id: int,
        floor_count: int,
        price: int | float,
        parking_places: List[Dict[str, Any]],
        lodgers: Optional[List[Dict[str, Any]]] = None,
        raise_for_status: bool = True,
    ) -> requests.Response:
        payload: Dict[str, Any] = {
            "id": house_id,
            "floorCount": floor_count,
            "price": price,
            "parkingPlaces": parking_places,
            "lodgers": lodgers or [],
        }
        return self.request("PUT", f"/house/{house_id}", json=payload, raise_for_status=raise_for_status)

    def delete_house(self, house_id: int, raise_for_status: bool = True) -> requests.Response:
        return self.request("DELETE", f"/house/{house_id}", raise_for_status=raise_for_status)

    def settle_user(self, house_id: int, user_id: int, raise_for_status: bool = True) -> requests.Response:
        return self.request("POST", f"/house/{house_id}/settle/{user_id}", raise_for_status=raise_for_status)

    def evict_user(self, house_id: int, user_id: int) -> requests.Response:
        return self.request("POST", f"/house/{house_id}/evict/{user_id}")
