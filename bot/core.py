import re
import logging
from dataclasses import dataclass, field
from typing import Callable
from decimal import Decimal, InvalidOperation

from vk_api.bot_longpoll import VkBotEventType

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
        for event in self._lp.listen():
            if event.type != VkBotEventType.MESSAGE_NEW:
                continue
            msg = event.obj.message
            if not msg or msg.get("from_id", 0) <= 0:
                continue
            self._dispatch(msg)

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

            set_state(user_id, STEP_AMOUNT, category=text)
            self._sender.send(
                user_id=user_id,
                text=f"Категория: «{text}».\nТеперь введите сумму расхода:",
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