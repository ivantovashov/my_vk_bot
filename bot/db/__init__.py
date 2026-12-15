from bot.db.connection import db
from bot.db.models import User, Category, Expense
from bot.db.repositories import UserRepository, ExpenseRepository, ExpenseRecord

users = UserRepository()
expenses = ExpenseRepository(users)

def init_db() -> None:
    """Создать таблицы. Идемпотентно (CREATE TABLE IF NOT EXISTS)."""
    db.connect(reuse_if_open=True)
    db.create_tables([User, Category, Expense])

__all__ = [
    "db", "init_db",
    "User", "Category", "Expense",
    "users", "expenses", "ExpenseRecord",
]