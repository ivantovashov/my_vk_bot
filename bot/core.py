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
                    log.info("Начинаю listen()...")  # ← временно
                    for event in self._lp.listen():
                        log.info("ПОЛУЧЕНО СОБЫТИЕ: %r", event)  # ← временно
                        self.handle_event(event)
                    log.warning("listen() завершился, перезапуск")  # ← временно
                except requests.exceptions.RequestException as e:
                    log.exception("Неизвестная ошибка в long poll: %s", e)
                    time.sleep(3)

        except KeyboardInterrupt:
            log.info("Бот остановлен вручную")


    def handle_event(self, event) -> None:
        log.info("handle_event: type=%r", getattr(event, "type", None))
        try:
            event_type = getattr(event, "type", None)
            if getattr(event_type, "value", event_type) != "message_new":
                return

            obj = getattr(event, "object", None) or {}
            msg = obj.get("message") if isinstance(obj, dict) else None
            if not isinstance(msg, dict):
                return

            from_id = msg.get("from_id", 0)
            if from_id <= 0:
                return

            self._dispatch(msg)
        except Exception:
            log.exception("Ошибка обработки события: %r", event)


    def _dispatch(self, msg: dict) -> None:
        log.info("_dispatch: msg=%r", msg)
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
        log.info("resolve(%r) -> %r", ctx.text, cmd)
        if cmd is None:
            self._sender.send(user_id=ctx.user_id, text="Неизвестная команда.")
            return
        try:
            cmd.execute(ctx)
            log.info("Команда %s выполнена", type(cmd).__name__)
        except Exception:
            log.exception("Ошибка выполнения команды %s", type(cmd).__name__)
            self._sender.send(user_id=ctx.user_id, text="⚠️ Внутренняя ошибка.")


    def _handle_dialog(self, user_id: int, text: str, state: dict) -> None:
        """Обработка шагов диалога"""
        step = state["step"]
        data = state.setdefault("data", {})
        text = text.strip()

        if text.lower() in CloseBot.keys:
            clear_state(user_id)
            ctx = MessageContext(
                user_id=user_id,
                text=text,
                raw=state,
                sender=self._sender,
                keyboard_provider=self._kb
            )
            CloseBot().execute(ctx)
            return

        if text.lower() in CANCEL_WORDS:
            clear_state(user_id)
            self._sender.send(
                user_id=user_id,
                text="Запись отменена.",
                keyboard=self._kb(),
            )
            return

        if step == STEP_CATEGORY:
            cat = resolve_category(text)
            if cat is None:
                allowed = ", ".join(c.display for c in PREDEFINED)
                self._sender.send(
                    user_id=user_id,
                    text=f"⚠️ Такой категории нет. Доступные: {allowed}.\nВведите одну из них:",
                )
                return
            set_state(user_id, STEP_AMOUNT, category=cat.display)
            self._sender.send(
                user_id=user_id,
                text=f"Категория: «{cat.display}».\nВведите сумму расхода:",
            )
            return


        if step == STEP_AMOUNT:
            amount = _parse_amount(text)
            if amount is None:
                self._sender.send(
                    user_id=user_id,
                    text="Некорректная сумма. Введите положительное число, например: 1500 или 1500.50",
                )
                return

            category = data.get("category", "—")
            amount_str = f"{amount:.2f}".rstrip("0").rstrip(".")

            add_history(
                user_id,
                category=category,
                amount=amount_str,
                query=f"Расход: {category} — {amount_str}",
                result="ok",
            )

            clear_state(user_id)
            self._sender.send(
                user_id=user_id,
                text=(
                    f"✅ Расход записан:\n"
                    f"• Категория: {category}\n"
                    f"• Сумма: {amount_str}"
                ),
                keyboard=self._kb(),
            )
            return

        log.warning("Неизвестный шаг диалога %r для user_id=%s", step, user_id)
        clear_state(user_id)
        self._sender.send(
            user_id=user_id,
            text="Что-то пошло не так, начните заново.",
            keyboard=self._kb(),
        )
