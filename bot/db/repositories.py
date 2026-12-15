from dataclasses import dataclass
from datetime import datetime
from peewee import fn
from bot.db.connection import db
from bot.db.models import User, Category, Expense
from bot.categories import resolve as resolve_category


@dataclass(frozen=True)
class ExpenseRecord:
    id: int
    user_id: int
    category: str
    amount: str
    created_at: datetime


class UserRepository:
    def get_or_create(self, user_id: int) -> User:
        user, _ = User.get_or_create(user_id=user_id)
        return user


class ExpenseRepository:
    def __init__(self, users: UserRepository):
        self._users = users

    def add(self, user_id: int, category_input: str, amount_rub: str) -> None:
        """category_input — то, что ввёл пользователь. Должен совпасть с одной из PREDEFINED."""
        cat = resolve_category(category_input)
        if cat is None:
            raise ValueError(f"Неизвестная категория: {category_input!r}")

        amount_cent = int(round(float(amount_rub) * 100))

        with db.atomic():
            user = self._users.get_or_create(user_id)
            cat_row, _ = Category.get_or_create(
                user=user, slug=cat.slug,
                defaults={"name": cat.display},
            )
            # если категория уже была со старым name — обновим отображаемое имя
            if cat_row.name != cat.display:
                cat_row.name = cat.display
                cat_row.save(only=[Category.name])
            Expense.create(user=user, category=cat_row, amount=amount_cent)

    def list_recent(self, user_id: int, limit: int = 50) -> list[ExpenseRecord]:
        rows = (
            Expense
            .select(Expense, Category)
            .join(Category)
            .where(Expense.user == user_id)
            .order_by(Expense.created_at.desc())
            .limit(limit)
        )
        return [
            ExpenseRecord(
                id=e.id, user_id=e.user_id,
                category=e.category.name,
                amount=f"{e.amount / 100:.2f}".rstrip("0").rstrip("."),
                created_at=e.created_at,
            )
            for e in rows
        ]

    def totals_by_category(self, user_id: int) -> list[tuple[str, str]]:
        """
        Возвращает список кортежей (Название категории, Сумма в рублях).
        Отсортировано по убыванию суммы.
        """

        total = fn.SUM(Expense.amount).alias("total")
        query = (
            Expense
            .select(Category.id, Category.name, total)
            .join(Category)
            .where(Expense.user == user_id)
            .group_by(Category.id, Category.name)
            .order_by(total.desc())
        )

        result = []
        for row in query:
            amount_rub = f"{row.total / 100:.2f}".rstrip("0").rstrip(".")
            result.append((row.category.name, amount_rub))

        return result

    def clear(self, user_id: int) -> None:
        Expense.delete().where(Expense.user == user_id).execute()