"""Запись одного изменения каталога."""

from dataclasses import dataclass

from src.route import Route


@dataclass(frozen=True)
class Change:
    """Маршрут, операция и позиция для восстановления порядка."""

    action: str
    route: Route
    position: int

    def reverse(self) -> 'Change':
        """Получить обратную операцию."""
        action = 'remove' if self.action == 'add' else 'add'
        return Change(action, self.route, self.position)
