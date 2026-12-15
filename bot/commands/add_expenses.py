# bot/commands/add_expense.py

from bot.commands.base import BaseCommand
from bot.state import set_state
from keyboards.categories import get_categories_keyboard

STEP_CATEGORY = "Please write the expense category."


class AddExpenseCommand(BaseCommand):
    keys = ('добавить расход', '/expense', '➕ добавить расход')

    def execute(self, ctx) -> None:
        set_state(ctx.user_id, STEP_CATEGORY)

        ctx.sender.send(
            user_id=ctx.user_id,
            text="Выберите категорию расхода:",
            keyboard=get_categories_keyboard()
        )