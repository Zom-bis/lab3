"""Ошибки каталога."""


class CatalogError(Exception):
    """Общая ошибка каталога."""


class InvalidItemError(CatalogError):
    """Неверные данные маршруты."""


class DuplicateIdError(CatalogError):
    """Повторяющийся ID."""


class ItemNotFoundError(CatalogError):
    """Маршрут не найдена."""


class UnsupportedVersionError(CatalogError):
    """Неизвестная версия файла."""


class CorruptedFileError(CatalogError):
    """Неверный формат файла."""
