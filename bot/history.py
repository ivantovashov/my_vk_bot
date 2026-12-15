from typing import Optional
from datetime import datetime
from bot.db import init_db, expenses

init_db()

_history: dict[int, list[dict[str, str]]] = {}
MAX_ITEMS = 50

def add_history(user_id: int, category: str, amount: str, query: str = "", result: str = "") -> None:
    expenses.add(user_id, category, amount)

def get_history(user_id: int) -> list[dict]:
    """Сохраняем формат, который ждёт HistoryCommand: ts / category / amount / query."""
    return [
        {
            "ts": r.created_at.strftime("%d.%m.%Y %H:%M"),
            "category": r.category,
            "amount": r.amount,
            "query": f"{r.category}: {r.amount}",
        }
        for r in expenses.list_recent(user_id)
    ]

def clear_history(user_id: int) -> None:
    expenses.clear(user_id)