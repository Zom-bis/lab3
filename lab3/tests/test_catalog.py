"""Тесты каталога маршрутов."""

import json
from pathlib import Path

import pytest

from src.route import Route
from src.catalog import Catalog
from src.errors import (
    CorruptedFileError, DuplicateIdError, InvalidItemError,
    ItemNotFoundError, UnsupportedVersionError,
)


def make_route(item_id: str = "1") -> Route:
    """Создать маршрут для тестов."""
    return Route(item_id, "Тестовая маршрут", "Автобус", 2020, "Москва", "Тверь", 100)


def test_valid_route() -> None:
    """Проверить создание маршруты."""
    assert make_route().distance_km == 100


@pytest.mark.parametrize("fields", [
    ("", "Маршрут", "Автобус", 2020, "Москва", "Тверь", 100),
    ("1", " ", "Автобус", 2020, "Москва", "Тверь", 100),
    ("1", "Маршрут", "Автобус", 0, "Москва", "Тверь", 100),
    ("1", "Маршрут", "Автобус", 2020, "Москва", "Тверь", -1),
    ("1", "Маршрут", "Автобус", True, "Москва", "Тверь", 100),
])
def test_invalid_route(fields: tuple[str, str, str, int, str, str, int]) -> None:
    """Проверить отклонение неверных полей."""
    with pytest.raises(InvalidItemError):
        Route(*fields)


def test_add_get_remove() -> None:
    """Проверить операции и протоколы."""
    catalog = Catalog()
    route = make_route()
    catalog.add(route)
    assert catalog.get("1") == route
    assert len(catalog) == 1
    assert "1" in catalog
    assert catalog.remove("1") == route
    assert "1" not in catalog
    assert len(catalog) == 0
    assert catalog.find_by_category("Автобус") == []
    with pytest.raises(ItemNotFoundError):
        catalog.remove("1")
    with pytest.raises(ItemNotFoundError):
        catalog.get("1")


def test_duplicate() -> None:
    """Проверить запрет одинаковых ID."""
    catalog = Catalog()
    catalog.add(make_route())
    with pytest.raises(DuplicateIdError):
        catalog.add(make_route())
    assert len(catalog) == 1


def test_search_and_order() -> None:
    """Проверить поиск, порядок и независимость результата."""
    catalog = Catalog()
    first = make_route("2")
    second = make_route("1")
    catalog.add(first)
    catalog.add(second)
    assert catalog.find_by_name("МАРШРУТ") == [first, second]
    assert catalog.find_by_category("Автобус") == [first, second]
    result = catalog.find_by_name("маршрут")
    result.clear()
    assert list(catalog) == list(catalog) == [first, second]
    assert len(catalog) == 2


def test_round_trip(tmp_path: Path) -> None:
    """Проверить сохранение всех полей и порядка."""
    path = tmp_path / "routes.json"
    catalog = Catalog()
    catalog.add(make_route("2"))
    catalog.add(make_route("1"))
    catalog.save(path)
    loaded = Catalog()
    loaded.load(path)
    assert list(loaded) == list(catalog)
    assert loaded.get("2") == catalog.get("2")


def test_bad_json(tmp_path: Path) -> None:
    """Проверить обработку поврежденного JSON."""
    path = tmp_path / "bad.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        Catalog().load(path)


def test_unknown_version(tmp_path: Path) -> None:
    """Проверить отклонение неизвестной версии."""
    path = tmp_path / "bad.json"
    path.write_text('{"format_version": 999, "items": []}', encoding="utf-8")
    with pytest.raises(UnsupportedVersionError):
        Catalog().load(path)


@pytest.mark.parametrize("bad_item", [{}, {"item_id": "2", "name": ""}])
def test_atomic_load(tmp_path: Path, bad_item: dict[str, str]) -> None:
    """Проверить сохранение состояния при ошибке после первой маршруты."""
    path = tmp_path / "bad.json"
    catalog = Catalog()
    original = make_route("1")
    catalog.add(original)
    other = Catalog()
    other.add(make_route("2"))
    other.save(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["items"].append(bad_item)
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        catalog.load(path)
    assert list(catalog) == [original]
    assert "2" not in catalog


@pytest.mark.parametrize("end_point, carrier", [
    ("", "Компания"),
    (" москва ", "Компания"),
    ("Тверь", " "),
])
def test_invalid_route_details(end_point: str, carrier: str) -> None:
    """Проверить конечную точку и перевозчика."""
    with pytest.raises(InvalidItemError):
        Route("1", "Маршрут", "Автобус", 2020, "Москва", end_point, 100, carrier)
