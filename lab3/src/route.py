"""Модель транспортного маршрута."""

from dataclasses import dataclass

from src.constants import MAX_YEAR, MIN_YEAR
from src.errors import InvalidItemError


@dataclass(frozen=True)
class Route:
    """Маршрут с уникальным идентификатором."""

    item_id: str
    name: str
    category: str
    year: int
    start_point: str
    end_point: str
    distance_km: int
    carrier: str = "Не указано"

    def __post_init__(self) -> None:
        """Проверить поля при создании маршрута."""
        for value in (self.item_id, self.name, self.category, self.start_point, self.end_point,
                      self.carrier):
            if not isinstance(value, str) or not value.strip():
                raise InvalidItemError("Строковые поля не могут быть пустыми")
        if self.start_point.strip().casefold() == self.end_point.strip().casefold():
            raise InvalidItemError("Начальная и конечная точки совпадают")
        if type(self.year) is not int or not MIN_YEAR <= self.year <= MAX_YEAR:
            raise InvalidItemError("Неверный год")
        if type(self.distance_km) is not int or self.distance_km <= 0:
            raise InvalidItemError("Расстояние в км должно быть положительным")
