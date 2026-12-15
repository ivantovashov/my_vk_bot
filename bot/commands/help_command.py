from bot.commands.base import BaseCommand


class HelpCommand(BaseCommand):
    keys = ('help', 'помощь', '/help', '❓ помощь')

    def execute(self, ctx) -> None:
        ctx.sender.send(
            user_id=ctx.user_id,
            text=(
                "Команды:\n"
                "• «➕ Добавить расход» — записать трату\n"
                "• «📜 История» — последние записи\n"
                "• «🗑 Очистить историю» — удалить все записи\n"
                "• «❓ Помощь» — эта подсказка\n"
                "• «Стоп» — выйти из диалога"
            ),
            keyboard=ctx.keyboard_provider(),
        )