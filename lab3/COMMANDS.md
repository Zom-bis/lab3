# Команды 

## Терминал Windows (из папки lab3)

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m src.main
python -m pytest -q
python -m pytest -v
python -m pytest tests/test_catalog.py
python -m pytest tests/test_bonus.py
pre-commit install
pre-commit run --all-files
```

## Пример Python

```python
from src.route import Route
from src.catalog import Catalog
from src.errors import CatalogError

catalog = Catalog()
a = Route("1", "Москва — Тверь", "Автобус", 2020, "Москва", "Тверь", 180)
b = Route("2", "Вокзал — Парк", "Трамвай", 2021, "Вокзал", "Парк", 12)
catalog.add(a)
catalog.add(b)
print(catalog.get("1"))
print(catalog.find_by_name("МОСКВА"))
print(catalog.find_by_category("Автобус"))
print(len(catalog))
print("1" in catalog)
for route in catalog:
    print(route)
catalog.remove("1")
catalog.undo()
print(catalog.view())
print(catalog.version)
print(catalog.history())
print(catalog.state_at(1))
try:
    with catalog.transaction():
        catalog.remove("1")
        catalog.remove("999")
except CatalogError:
    print("Откат")
catalog.save("routes.json")
catalog.load("routes.json")
```

## Где реализованы требования

| Файл | Метод или объект | Назначение |
|---|---|---|
| route.py | Route, __post_init__ | dataclass и проверка полей |
| catalog.py | __init__, _items | словарь по ID |
| catalog.py | add, get, remove | основные операции |
| catalog.py | find_by_name, find_by_category | поиск |
| catalog.py | __len__, __iter__, __contains__ | протоколы |
| catalog.py | save, load | JSON, проверка версии, атомарность, миграция |
| catalog.py | _categories, _apply | индекс категорий и его обновление |
| catalog.py | undo, _record | отмена и запись изменений |
| catalog.py | view | представление только для чтения |
| catalog.py | transaction | откат блока при исключении |
| catalog.py | version, history, state_at | история версий |
| history.py | Change, reverse | запись изменения и обратное действие |
| errors.py | CatalogError и подклассы | предметные исключения |
| constants.py | FORMAT_VERSION, OLD_FORMAT_VERSION, MIN_YEAR, MAX_YEAR | константы |
| main.py | main | демонстрация |
| tests/ | test_catalog.py, test_bonus.py | 17 основных и 9 бонусных проверок |

## Словарь конструкций

- import, from — импорт; class — класс; def — функция; self — текущий объект; return — результат.
- if, elif, else — условия; for, in — перебор; not, and, or — логика; del — удаление.
- try, except, raise, raise ... from — обработка и вызов исключений; with — контекстный менеджер; yield — передача управления; assert — проверка.
- str, int, bool, list, dict, tuple, None — типы и отсутствие значения.
- len, iter, isinstance, type, enumerate, reversed, all, open, print — встроенные функции.
- strip, casefold — обработка строк; append, pop, insert, clear, copy, index — операции списков; get, values, items, setdefault, update, clear — операции словарей.
- @dataclass(frozen=True) — класс данных с неизменяемыми полями; @property — свойство; @contextmanager — менеджер контекста.
- asdict — dataclass в словарь; Route(**fields) — распаковка словаря; json.load / json.dump — чтение и запись JSON.
- MappingProxyType — живое представление словаря без права записи; Iterator и Mapping — аннотации типов; Path — путь к файлу.
- pytest.raises — проверка исключения; pytest.mark.parametrize — повтор теста с разными данными; tmp_path — временная папка.
- CatalogError — базовая ошибка; InvalidItemError — неверный маршрут; DuplicateIdError — повтор ID; ItemNotFoundError — отсутствующий ID; UnsupportedVersionError — неизвестная версия; CorruptedFileError — поврежденный документ.

## Git

```bash
git status
git add .
git commit -m "feat: complete transport routes catalog"
git push
```
