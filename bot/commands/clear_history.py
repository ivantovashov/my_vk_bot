from bot.commands.base import BaseCommand
from bot.history import clear_history, get_history


class ClearHistoryCommand(BaseCommand):
    keys = ('очистить историю', '/clear', '🗑 очистить историю')

    def execute(self, ctx) -> None:
        if not get_history(ctx.user_id):
            ctx.sender.send(
                user_id=ctx.user_id,
                text="История и так пуста.",
                keyboard=ctx.keyboard_provider(),
            )
            return

        clear_history(ctx.user_id)
        ctx.sender.send(
            user_id=ctx.user_id,
            text="🗑 История очищена.",
            keyboard=ctx.keyboard_provider(),
        )