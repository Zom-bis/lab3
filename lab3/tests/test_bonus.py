"""Проверки дополнительных заданий."""

import json
from pathlib import Path

import pytest

from src.route import Route
from src.catalog import Catalog
from src.errors import CatalogError, DuplicateIdError, CorruptedFileError


def route(item_id: str, category: str = "Автобус") -> Route:
    """Создать пример маршруты."""
    return Route(item_id, "Маршрут", category, 2020, "Москва", "Тверь", 100)


def test_category_index() -> None:
    """Индекс хранит несколько маршрутов и обновляется при удалении."""
    catalog = Catalog()
    a, b = route("1"), route("2")
    catalog.add(a)
    catalog.add(b)
    catalog.add(route("3", "Трамвай"))
    assert catalog.find_by_category("Автобус") == [a, b]
    catalog.remove("1")
    assert catalog.find_by_category("Автобус") == [b]
    catalog.remove("2")
    assert catalog.find_by_category("Автобус") == []
    assert "Автобус" not in catalog._categories


def test_undo() -> None:
    """Отмена возвращает маршрут на прежнее место."""
    catalog = Catalog()
    a, b = route("1"), route("2")
    catalog.add(a)
    catalog.add(b)
    catalog.remove("1")
    catalog.undo()
    assert list(catalog) == [a, b]
    assert catalog.find_by_category("Автобус") == [a, b]
    catalog.undo()
    assert list(catalog) == [a]
    catalog.undo()
    with pytest.raises(CatalogError):
        catalog.undo()


def test_view() -> None:
    """Представление обновляется, но не разрешает запись."""
    catalog = Catalog()
    view = catalog.view()
    a = route("1")
    catalog.add(a)
    assert view["1"] == a
    with pytest.raises(TypeError):
        view["2"] = a  # type: ignore[index]
    catalog.remove("1")
    assert not view


def test_migration(tmp_path: Path) -> None:
    """Версия 1 преобразуется в версию 2 с перевозчиком."""
    path = tmp_path / "routes.json"
    path.write_text(json.dumps({"format_version": 1, "items": [
        {"item_id": "1", "name": "Маршрут", "category": "Автобус",
         "year": 2020, "start_point": "Москва", "end_point": "Тверь", "distance_km": 100}]}), encoding="utf-8")
    catalog = Catalog()
    catalog.load(path)
    assert catalog.get("1").carrier == "Не указано"
    catalog.save(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == 2
    assert data["items"][0]["carrier"] == "Не указано"


def test_transaction() -> None:
    """Ошибка откатывает изменения, индекс и историю."""
    catalog = Catalog()
    a = route("1")
    catalog.add(a)
    with pytest.raises(DuplicateIdError):
        with catalog.transaction():
            catalog.remove("1")
            catalog.add(route("2"))
            catalog.add(route("2"))
    assert list(catalog) == [a]
    assert catalog.find_by_category("Автобус") == [a]
    assert catalog.version == 1
    with catalog.transaction():
        catalog.add(route("3"))
    assert "3" in catalog
    catalog.undo()
    assert list(catalog) == [a]


def test_history() -> None:
    """История хранит изменения, а не копии каталога."""
    catalog = Catalog()
    a, b = route("1"), route("2")
    catalog.add(a)
    catalog.add(b)
    catalog.remove("1")
    catalog.undo()
    assert catalog.version == 4
    assert catalog.state_at(0) == ()
    assert catalog.state_at(1) == (a,)
    assert catalog.state_at(2) == (a, b)
    assert catalog.state_at(3) == (b,)
    assert catalog.state_at(4) == (a, b)
    assert all(len(entry) == 1 for entry in catalog.history())
    with pytest.raises(CatalogError):
        catalog.state_at(5)


def test_load_undo_and_view(tmp_path: Path) -> None:
    """Загрузка обновляет представление, индекс и отменяется целиком."""
    catalog = Catalog()
    a, b = route("1"), route("2", "Трамвай")
    catalog.add(a)
    view = catalog.view()
    other = Catalog()
    other.add(b)
    path = tmp_path / "routes.json"
    other.save(path)
    catalog.load(path)
    assert list(view.values()) == [b]
    assert catalog.find_by_category("Автобус") == []
    assert catalog.state_at(1) == (a,)
    catalog.undo()
    assert list(view.values()) == [a]
    assert catalog.find_by_category("Автобус") == [a]


def test_transaction_with_undo() -> None:
    """Отмена внутри неудачной транзакции тоже откатывается."""
    catalog = Catalog()
    a = route("1")
    catalog.add(a)
    with pytest.raises(RuntimeError):
        with catalog.transaction():
            catalog.undo()
            raise RuntimeError("Ошибка")
    assert list(catalog) == [a]
    assert catalog.version == 1
    catalog.undo()
    assert not catalog


def test_missing_carrier(tmp_path: Path) -> None:
    """В формате 2 поле перевозчика обязательно."""
    path = tmp_path / "routes.json"
    path.write_text(json.dumps({"format_version": 2, "items": [
        {"item_id": "1", "name": "Маршрут", "category": "Автобус",
         "year": 2020, "start_point": "Москва", "end_point": "Тверь", "distance_km": 100}]}), encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        Catalog().load(path)
