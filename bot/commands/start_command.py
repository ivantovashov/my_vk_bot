from bot.commands.base import BaseCommand
from bot.state import set_state

class StartCommand(BaseCommand):
    keys = ('start', '/start', 'начать', 'ℹ️ информация', 'информация')

    def execute(self, ctx) -> None:
        ctx.sender.send(
            user_id=ctx.user_id,
            text=(
                "👋 Привет! Я записная книжка расходов.\n\n"
                "Что я умею:\n"
                "• «➕ Добавить расход» — записать трату (категория → сумма)\n"
                "• «📜 История» — последние записи\n"
                "• «🗑 Очистить историю» — удалить все записи\n"
                "• «❓ Помощь» — эта подсказка\n\n"
                "Чтобы начать запись, нажмите «➕ Добавить расход»."
            ),
            keyboard=ctx.keyboard_provider(),
        )