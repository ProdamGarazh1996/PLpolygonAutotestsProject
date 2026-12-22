PARKING_PLACE_SCHEMA = {
    "type": "object",
    "required": ["id", "isWarm", "isCovered", "placesCount"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer"},
        "isWarm": {"type": "boolean"},
        "isCovered": {"type": "boolean"},
        "placesCount": {"type": "integer"},
    },
}

LODGER_SCHEMA = {
    "type": "object",
    "required": ["id", "firstName", "secondName", "age", "sex", "money"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer"},
        "firstName": {"type": "string"},
        "secondName": {"type": "string"},
        "age": {"type": "integer"},
        "sex": {"type": "string", "enum": ["MALE", "FEMALE"]},
        "money": {"type": "number"},
    },
}

HOUSE_SCHEMA = {
    "type": "object",
    "required": ["id", "floorCount", "price", "parkingPlaces", "lodgers"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer"},
        "floorCount": {"type": "integer"},
        "price": {"type": "number"},
        "parkingPlaces": {"type": "array", "items": PARKING_PLACE_SCHEMA},
        "lodgers": {"type": "array", "items": LODGER_SCHEMA},
    },
}
