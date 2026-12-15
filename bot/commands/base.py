from abc import ABC, abstractmethod

class BaseCommand(ABC):
    """
       Базовый класс команды.
       `keys` — список триггеров (в нижнем регистре).
       Если `keys is None` — команда считается fallback-обработчиком.
       """
    keys: tuple[str, ...] | None = ()

    @abstractmethod
    def execute(self, ctx) -> None:
        """ctx — объект с .message, .user_id, .text, .sender"""
        pass