"""Модель библиотечной книги."""

from dataclasses import dataclass

from src.constants import MAX_YEAR, MIN_YEAR
from src.errors import InvalidItemError


@dataclass(frozen=True)
class Book:
    """Книга с уникальным идентификатором."""

    item_id: str
    name: str
    category: str
    year: int
    author: str
    pages: int
    publisher: str = "Не указано"

    def __post_init__(self) -> None:
        """Проверить поля при создании книги."""
        for value in (self.item_id, self.name, self.category, self.author,
                      self.publisher):
            if not isinstance(value, str) or not value.strip():
                raise InvalidItemError("Строковые поля не могут быть пустыми")
        if type(self.year) is not int or not MIN_YEAR <= self.year <= MAX_YEAR:
            raise InvalidItemError("Неверный год")
        if type(self.pages) is not int or self.pages <= 0:
            raise InvalidItemError("Количество страниц должно быть положительным")
