from bot.commands.base import BaseCommand
from bot.commands.close import CloseBot
from bot.commands.echo import EchoCommand

def build_commands() -> list[BaseCommand]:
    """Регистрируем здесь все команды, кроме fallback."""
    return [CloseBot()]

def build_fallback() -> BaseCommand:
    return EchoCommand()