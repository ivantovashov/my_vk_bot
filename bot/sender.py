import logging
from typing import Optional

from vk_api.utils import get_random_id

log = logging.getLogger(__name__)


class MessageSender:
    """Единая точка отправки сообщений. Принимает и user_id, и peer_id."""

    def __init__(self, vk):
        self._vk = vk

    def send(
        self,
        user_id: Optional[int] = None,
        peer_id: Optional[int] = None,
        text: str = "",
        keyboard: Optional[str] = None,
        attachment: Optional[str] = None,
    ) -> None:
        params = {"message": text, "random_id": get_random_id()}
        if user_id is not None:
            params["user_id"] = user_id
        if peer_id is not None:
            params["peer_id"] = peer_id
        if keyboard:
            params["keyboard"] = keyboard
        if attachment:
            params["attachment"] = attachment
        try:
            self._vk.messages.send(**params)
        except Exception as e:
            log.exception("Не удалось отправить сообщение: %s", e)
            return None
