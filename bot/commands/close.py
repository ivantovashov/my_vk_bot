from bot.commands.base import BaseCommand
from bot.state import clear_state

class CloseBot(BaseCommand):
    keys = ('стоп', 'close', '/stop')

    def execute(self, ctx) -> None:
        clear_state(ctx.user_id)
        ctx.sender.send(
            user_id=ctx.user_id,
            text="Если я понадоблюсь вы всегда можете написать мне снова))",
            keyboard=ctx.keyboard_provider()
        )
