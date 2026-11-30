"""Каталог маршрутов и работа с JSON."""

import json
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from types import MappingProxyType
from dataclasses import asdict
from pathlib import Path

from src.route import Route
from src.constants import FORMAT_VERSION, OLD_FORMAT_VERSION
from src.history import Change
from src.errors import (
    CatalogError,
    CorruptedFileError,
    DuplicateIdError,
    InvalidItemError,
    ItemNotFoundError,
    UnsupportedVersionError,
)


class Catalog:
    """Хранит маршруты в словаре в порядке добавления."""

    def __init__(self) -> None:
        """Создать пустой каталог."""
        self._items: dict[str, Route] = {}
        self._categories: dict[str, dict[str, Route]] = {}
        self._history: list[tuple[Change, ...]] = []
        self._undo: list[tuple[Change, ...]] = []

    def _apply(self, change: Change) -> None:
        """Применить изменение без записи в историю."""
        route = change.route
        if change.action == 'remove':
            del self._items[route.item_id]
            group = self._categories[route.category]
            del group[route.item_id]
            if not group:
                del self._categories[route.category]
        else:
            if change.position == len(self._items):
                self._items[route.item_id] = route
                self._categories.setdefault(route.category, {})[route.item_id] = route
            else:
                pairs = list(self._items.items())
                pairs.insert(change.position, (route.item_id, route))
                self._items.clear()
                self._items.update(pairs)
                self._categories.clear()
                for item in self._items.values():
                    self._categories.setdefault(item.category, {})[item.item_id] = item

    def _record(self, changes: tuple[Change, ...]) -> None:
        """Применить и запомнить одну операцию."""
        for change in changes:
            self._apply(change)
        self._history.append(changes)
        self._undo.append(changes)

    def undo(self) -> None:
        """Отменить последнее неотмененное изменение."""
        if not self._undo:
            raise CatalogError("Нечего отменять")
        changes = self._undo.pop()
        reverse = tuple(change.reverse() for change in reversed(changes))
        for change in reverse:
            self._apply(change)
        self._history.append(reverse)

    def view(self) -> Mapping[str, Route]:
        """Вернуть живое представление словаря только для чтения."""
        return MappingProxyType(self._items)

    @property
    def version(self) -> int:
        """Вернуть номер текущей версии каталога."""
        return len(self._history)

    def history(self) -> tuple[tuple[Change, ...], ...]:
        """Вернуть неизменяемый журнал изменений."""
        return tuple(self._history)

    def state_at(self, version: int) -> tuple[Route, ...]:
        """Восстановить содержимое каталога на указанной версии."""
        if type(version) is not int or not 0 <= version <= self.version:
            raise CatalogError("Неверная версия каталога")
        old = Catalog()
        for changes in self._history[:version]:
            for change in changes:
                old._apply(change)
        return tuple(old)

    @contextmanager
    def transaction(self) -> Iterator['Catalog']:
        """Отменить все изменения блока при исключении."""
        start = self.version
        old_undo = self._undo.copy()
        try:
            yield self
        except BaseException:
            for changes in reversed(self._history[start:]):
                for change in reversed(changes):
                    self._apply(change.reverse())
            del self._history[start:]
            self._undo = old_undo
            raise

    def add(self, item: Route) -> None:
        """Добавить новый маршрут."""
        if not isinstance(item, Route):
            raise InvalidItemError("Можно добавлять только маршруты")
        if item.item_id in self._items:
            raise DuplicateIdError(item.item_id)
        self._record((Change("add", item, len(self)),))

    def get(self, item_id: str) -> Route:
        """Получить маршрут по ID."""
        if item_id not in self._items:
            raise ItemNotFoundError(item_id)
        return self._items[item_id]

    def remove(self, item_id: str) -> Route:
        """Удалить и вернуть маршрут."""
        item = self.get(item_id)
        position = list(self._items).index(item_id)
        self._record((Change("remove", item, position),))
        return item

    def find_by_category(self, category: str) -> list[Route]:
        """Найти маршруты заданной категории."""
        return list(self._categories.get(category, {}).values())

    def find_by_name(self, query: str) -> list[Route]:
        """Найти маршруты по части названия без учета регистра."""
        result = []
        for item in self._items.values():
            if query.casefold() in item.name.casefold():
                result.append(item)
        return result

    def __len__(self) -> int:
        """Вернуть количество маршрутов."""
        return len(self._items)

    def __iter__(self) -> Iterator[Route]:
        """Перебрать маршруты в порядке добавления."""
        return iter(self._items.values())

    def __contains__(self, item_id: object) -> bool:
        """Проверить наличие строкового ID."""
        return isinstance(item_id, str) and item_id in self._items

    def save(self, path: str | Path) -> None:
        """Сохранить каталог в JSON."""
        data = {"format_version": FORMAT_VERSION,
                "items": [asdict(item) for item in self]}
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def load(self, path: str | Path) -> None:
        """Загрузить маршруты только после проверки всего файла."""
        new_catalog = Catalog()
        try:
            with open(path, encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict) or "format_version" not in data:
                raise CorruptedFileError("Нет версии формата")
            version = data["format_version"]
            if type(version) is not int or version not in (OLD_FORMAT_VERSION, FORMAT_VERSION):
                raise UnsupportedVersionError(str(version))
            if not isinstance(data.get("items"), list):
                raise CorruptedFileError("Нет списка маршрутов")
            for fields in data["items"]:
                if not isinstance(fields, dict):
                    raise CorruptedFileError("Маршрут должен быть словарем")
                if version == OLD_FORMAT_VERSION:
                    fields = dict(fields)
                    fields.setdefault("carrier", "Не указано")
                elif "carrier" not in fields:
                    raise CorruptedFileError("Нет перевозчика")
                new_catalog.add(Route(**fields))
        except (OSError, ValueError, TypeError, InvalidItemError,
                DuplicateIdError) as error:
            raise CorruptedFileError("Не удалось загрузить каталог") from error
        # Загрузка считается одной операцией; удаляем с конца.
        changes = []
        for position, route in reversed(list(enumerate(self._items.values()))):
            changes.append(Change("remove", route, position))
        for position, route in enumerate(new_catalog):
            changes.append(Change("add", route, position))
        self._record(tuple(changes))
