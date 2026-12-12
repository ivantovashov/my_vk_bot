from typing import Optional
from datetime import datetime

_history: dict[int, list[dict[str, str]]] = {}
MAX_ITEMS = 90

def add_history(user_id: int, query: str, result: str = "") -> None:
    """Добавляет запись в историю пользователя."""
    items = _history.setdefault(user_id, [])
    items.append({
        #TODO переделать под финансовую записную книжку
        "ts": datetime.now().strftime("%d.%m.%Y %H:%M")
    })

    if len(items) > MAX_ITEMS:
        del items[: len(items) - MAX_ITEMS]


def get_history(user_id: int) -> list[dict]:
    return _history.get(user_id, [])


def clear_history(user_id: int) -> None:
    _history.pop(user_id, None)
