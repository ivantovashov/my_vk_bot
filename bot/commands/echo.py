from bot.commands.base import BaseCommand


class EchoCommand(BaseCommand):
    """Fallback: срабатывает, если ни одна команда не подошла."""
    keys = None

    def execute(self, ctx) -> None:
        ctx.sender.send(
            user_id=ctx.user_id,
            text=f"Ты написал: {ctx.text}\nНажми «Help», чтобы увидеть команды.",
            keyboard=ctx.keyboard_provider()
        )
