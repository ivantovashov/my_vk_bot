from bot.commands import BaseCommand
from bot.history import get_history
from vk_api import keyboard


class HistoryCommand(BaseCommand):
    keys = ('/history', 'history')

    def execute(self, ctx) -> None:
        items = get_history(ctx.user_id)
        if not items:
            ctx.sender.send(
                user_id=ctx.user+id,
                text='you don`t have any notes',
                keyboard=ctx.keyboard_provider()
            )
            return

        lines = ['Your last notes:\n']
        for i, item in enumerate(reversed(items), 1):
            lines.append(f"{i}. [{item['ts']}] {item['query']}")
        text = "\n".join(lines)

        ctx.sender.send(
            user_id=ctx.user_id,
            text=text,
            keyboard=ctx.keyboard_provider()
        )