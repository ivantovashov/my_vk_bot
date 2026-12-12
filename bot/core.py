import logging
from dataclasses import dataclass, field
from typing import Callable
from datetime import datetime

from vk_api.bot_longpoll import VkBotEventType

from bot.history import add_history
from bot.commands.close import CloseBot
from bot.router import CommandRouter
from bot.sender import MessageSender
from bot.state import get_state, set_state, clear_state

log = logging.getLogger(__name__)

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
        #TODO настроить обработчик состояний диалога
        step = state["step"]
        data = state["data"]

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

        if step == "":
            pass

        elif step == "":
            pass

        elif step == "":
            pass

        add_history(
            user_id,
            query=f"",
        )

        # TODO
        result = ''

        self._sender.send(
            user_id=user_id,
            text=result,
            keyboard=self._kb()
        )

        clear_state(user_id)