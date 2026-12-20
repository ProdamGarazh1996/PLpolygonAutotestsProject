from models.models import House, ParkingGroup, User

USER_ID = 12

EXPECTED_USER_12 = {
    "id": USER_ID,
    "firstName": "Nike",
    "secondName": "Adidas",
    "age": 50,
    "sex": "MALE",
    "money": 9906061.00,
}


class Houses:
    ONE_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE = House(
        floors=1,
        price=150000.0,
        warm_and_covered=ParkingGroup(places_count=1, warm=True, covered=True),
        cold_and_covered=ParkingGroup(places_count=1, warm=False, covered=True),
        warm_not_covered=ParkingGroup(places_count=0, warm=True, covered=False),
        cold_not_covered=ParkingGroup(places_count=0, warm=False, covered=False),
    )

    TWO_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE = House(
        floors=2,
        price=250000.0,
        warm_and_covered=ParkingGroup(places_count=1, warm=True, covered=True),
        cold_and_covered=ParkingGroup(places_count=1, warm=False, covered=True),
        warm_not_covered=ParkingGroup(places_count=0, warm=True, covered=False),
        cold_not_covered=ParkingGroup(places_count=0, warm=False, covered=False),
    )

    THREE_FLOOR_HOUSE_WITH_VARIOUS_PARKING_PLACES = House(
        floors=3,
        price=1000000.0,
        warm_and_covered=ParkingGroup(places_count=1, warm=True, covered=True),
        cold_and_covered=ParkingGroup(places_count=2, warm=False, covered=True),
        warm_not_covered=ParkingGroup(places_count=3, warm=True, covered=False),
        cold_not_covered=ParkingGroup(places_count=4, warm=False, covered=False),
    )

    DEFAULT_HOUSE = ONE_FLOOR_HOUSE_WITH_ONE_WARM_AND_COLD_COVERED_PARKING_PLACE


class Users:
    default_user = User(first_name="Дефолт", last_name="Дефолтов", age=21, sex="MALE", money=1000000.0)
