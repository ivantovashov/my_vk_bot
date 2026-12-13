from bot.commands.base import BaseCommand

class StartCommand(BaseCommand):
    keys = ("начать", "привет", "/hello", "/start")

    def execute(self, ctx) -> None:
        ctx.sender.send(
            user_id=ctx.user_id,
            text="Привет! Я бот который запишет твои расходы в категории которые ты укажешь,\n"
                 "тебе нужно только написать в какой категории и сколько ты потратил\n"
                 "\n"
                 "Напиши /help чтобы увидеть список доступных команд\n"
                 "или воспользуйся интерактивной клавиатурой ниже",
            keyboard=ctx.keyboard_provider()
        )
