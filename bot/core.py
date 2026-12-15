import re
import time
import logging
from dataclasses import dataclass, field
from typing import Callable
from decimal import Decimal, InvalidOperation

import requests

from bot.history import add_history
from bot.commands.close import CloseBot
from bot.router import CommandRouter
from bot.sender import MessageSender
from bot.state import get_state, set_state, clear_state
from bot.categories import resolve as resolve_category, PREDEFINED

log = logging.getLogger(__name__)

STEP_CATEGORY = "Please write the expense category."
STEP_AMOUNT = "Enter the amount"

CANCEL_WORDS = ("отмена", "cancel", "стоп", "stop", "выход", "exit")

def _parse_amount(text: str) -> Decimal | None:
    """'1 500', '1500.50', '1500,50' -> Decimal. None если невалидно/<=0."""
    cleaned = re.sub(r"\s+", "", text).replace(",", ".")
    try:
        value = Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None
    return value if value > 0 else None

@dataclass
class MessageContext:
    user_id: int
    text: str
    raw: dict
    sender: MessageSender
    keyboard_provider: Callable[[], str] = field(default=lambda: "")

class VkBot:
    def __init__(self, longpoll, router: CommandRouter, sender: MessageSender, keyboard_provider=None):
        self._lp = longpoll
        self._router = router
        self._sender = sender
        self._kb = keyboard_provider or (lambda: "")

    def run(self) -> None:
        log.info("Бот запущен")
        try:
            while True:
                try:
                    for event in self._lp.listen():
                        self.handle_event(event)
                except requests.exceptions.RequestException as e:
                    log.warning("Сетевая ошибка: %s. Переподключение через 3 сек...", e)
                    time.sleep(3)
                except Exception as e:
                    log.exception("Неизвестная ошибка в long poll: %s", e)
                    time.sleep(3)
        except KeyboardInterrupt:
            log.info("Бот остановлен вручную")

    def handle_event(self, event: dict) -> None:
        try:
            if event.get("type") != "message_new":
                return
            obj = event.get("object") or {}
            msg = obj.get("message")
            if not isinstance(msg, dict):
                return
            from_id = msg.get("from_id", 0)
            if from_id <= 0:
                return
            self._dispatch(msg)
        except Exception:
            log.exception("Ошибка обработки события: %r", event)

    def _dispatch(self, msg: dict) -> None:
        user_id = msg["from_id"]
        text = msg.get("text", "").strip()

        state = get_state(user_id)
        if state is not None:
            self._handle_dialog(user_id, text, state)
            return

        ctx = MessageContext(
            user_id=msg["from_id"],
            text=msg.get("text", ""),
            raw=msg,
            sender=self._sender,
            keyboard_provider=self._kb,
        )
        cmd = self._router.resolve(ctx.text)
        if cmd is None:
            self._sender.send(user_id=ctx.user_id, text="Неизвестная команда.")
            return
        try:
            cmd.execute(ctx)
        except Exception:
            log.exception("Ошибка выполнения команды %s", type(cmd).__name__)
            self._sender.send(user_id=ctx.user_id, text="⚠️ Внутренняя ошибка.")

    def run(self) -> None:
        log.info("Бот запущен")
        try:
            while True:
                try:
                    for event in self._lp.listen():
                        self.handle_event(event)
                except requests.exceptions.RequestException as e:
                    log.warning("Сетевая ошибка: %s. Переподключение через 3 сек...", e)
                    time.sleep(3)
                except Exception as e:
                    log.exception("Неизвестная ошибка в long poll: %s", e)
                    time.sleep(3)
        except KeyboardInterrupt:
            log.info("Бот остановлен вручную")