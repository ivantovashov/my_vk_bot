import vk_api
from vk_api.bot_longpoll import VkBotLongPoll
from vk_api.longpoll import VkLongPoll

from config import settings
from bot.sender import MessageSender
from bot.core import VkBot
from bot.router import CommandRouter
from bot.commands import build_commands, build_fallback
from keyboards.main import get_main_keyboard

_vk_session = vk_api.VkApi(token=settings.token, api_version=settings.api_version)
vk = _vk_session.get_api()
longpoll = VkBotLongPoll(_vk_session, settings.group_id)

sender = MessageSender(vk)
router = CommandRouter(
    commands=build_commands(),
    fallback=build_fallback()
)

bot = VkBot(
    longpoll=longpoll,
    router=router,
    sender=sender,
    keyboard_provider=get_main_keyboard
)