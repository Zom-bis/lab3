"""Пример использования каталога."""

from src.route import Route
from src.catalog import Catalog
from src.errors import CatalogError


def main() -> None:
    """Показать основные операции с каталогом."""
    catalog = Catalog()
    catalog.add(Route("1", "Москва — Тверь", "Автобус", 2020, "Москва", "Тверь", 180))
    catalog.add(Route("2", "Маршрут 2", "Трамвай", 2021, "Вокзал", "Парк", 12))
    print("Все маршруты:")
    for route in catalog:
        print(route)
    print("Поиск:", catalog.find_by_name("МОСКВА"))
    print("Количество маршрутов:", len(catalog))
    catalog.save("routes.json")
    loaded = Catalog()
    loaded.load("routes.json")
    print("Загружено маршрутов:", len(loaded))
    loaded.remove("1")
    print("После удаления:", len(loaded))
    loaded.undo()
    print("После отмены:", len(loaded))
    print("Категория Автобус:", loaded.find_by_category("Автобус"))
    print("Представление:", loaded.view())
    try:
        with loaded.transaction():
            loaded.remove("1")
            loaded.remove("999")
    except CatalogError:
        print("Транзакция отменена:", len(loaded))
    print("Версия каталога:", loaded.version)
    print("Состояние версии 1:", loaded.state_at(1))


if __name__ == "__main__":
    main()
