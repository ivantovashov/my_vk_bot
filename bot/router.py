from typing import Iterable, Optional
from bot.commands.base import BaseCommand


class CommandRouter:
    """Реестр команд: точное совпадение по тексту + fallback."""

    def __init__(self, commands: Iterable[BaseCommand], fallback: Optional[BaseCommand] = None):
        self._map: dict[str, BaseCommand] = {}
        for cmd in commands:
            for key in (cmd.keys or ()):
                self._map[key.lower()] = cmd
        self._fallback = fallback

    def resolve(self, text: str) -> Optional[BaseCommand]:
        cmd = self._map.get(text.strip().lower())
        if cmd is None:
            cmd = self._fallback
        return cmd
