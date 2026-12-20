from dataclasses import dataclass, field
from typing import Optional

from utils.formatters import format_number


@dataclass
class ParkingGroup:
    places_count: int = 0
    warm: bool = False
    covered: bool = False

    @property
    def warm_text(self) -> str:
        return "warm" if self.warm else "cold"

    @property
    def covered_text(self) -> str:
        return "covered" if self.covered else "not covered"


@dataclass
class House:
    floors: int
    price: float
    id: Optional[int] = None
    warm_and_covered: ParkingGroup = field(
        default_factory=lambda: ParkingGroup(places_count=0, warm=True, covered=True)
    )
    warm_not_covered: ParkingGroup = field(
        default_factory=lambda: ParkingGroup(places_count=0, warm=True, covered=False)
    )
    cold_and_covered: ParkingGroup = field(
        default_factory=lambda: ParkingGroup(places_count=0, warm=False, covered=True)
    )
    cold_not_covered: ParkingGroup = field(
        default_factory=lambda: ParkingGroup(places_count=0, warm=False, covered=False)
    )

    @property
    def parking_groups(self) -> list[ParkingGroup]:
        return [self.warm_and_covered, self.warm_not_covered, self.cold_and_covered, self.cold_not_covered]

    @property
    def non_empty_parking_groups(self) -> list[ParkingGroup]:
        return [group for group in self.parking_groups if group.places_count > 0]

    def __repr__(self) -> str:
        parking = "/".join(str(group.places_count) for group in self.parking_groups)
        prefix = f"ID {self.id}: " if self.id is not None else ""
        return f"{prefix}этажей {self.floors}, цена {format_number(self.price)}, парковка {parking}"

    __str__ = __repr__


@dataclass
class User:
    first_name: str
    last_name: str
    age: int
    sex: str
    money: float
    id: Optional[int] = None

    def __repr__(self) -> str:
        suffix = f" (ID {self.id})" if self.id is not None else ""
        return f"{self.first_name} {self.last_name}{suffix}"

    __str__ = __repr__
