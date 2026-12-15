from bot.commands.base import BaseCommand
from bot.commands.close import CloseBot
from bot.commands.echo import EchoCommand
from bot.commands.add_history import HistoryCommand
from bot.commands.start_command import StartCommand
from bot.commands.help_command import HelpCommand
from bot.commands.add_expenses import AddExpenseCommand
from bot.commands.clear_history import ClearHistoryCommand
from bot.commands.add_expenses import AddExpenseCommand
from bot.commands.report import ReportCommand

def build_commands() -> list[BaseCommand]:
    """Регистрируем здесь все команды, кроме fallback."""
    return [
        CloseBot(),
        HistoryCommand(),
        StartCommand(),
        HelpCommand(),
        AddExpenseCommand(),
        ClearHistoryCommand(),
        AddExpenseCommand(),
        ReportCommand()
    ]

def build_fallback() -> BaseCommand:
    return EchoCommand()