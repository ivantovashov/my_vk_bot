from typing import Iterable
from vk_api.keyboard import VkKeyboard, VkKeyboardColor

MAIN_LAYOUT: list[tuple[str, VkKeyboardColor, bool]] = [
    ('ℹ️ Информация', VkKeyboardColor.PRIMARY, False),
    ('➕ Добавить расход', VkKeyboardColor.POSITIVE, False),
    ('📜 История', VkKeyboardColor.SECONDARY, True),
    ('📊 Отчет', VkKeyboardColor.PRIMARY, False),  # <-- Новая кнопка
    ('🗑 Очистить историю', VkKeyboardColor.NEGATIVE, True),
    ('❓ Помощь', VkKeyboardColor.SECONDARY, False),
]


def build_keyboard(layout: Iterable[tuple[str, str, bool]] = MAIN_LAYOUT,
                   one_time: bool = False) -> str:
    kb = VkKeyboard(one_time=one_time)
    for i, (label, color, new_row) in enumerate(layout):
        if i > 0 and new_row:
            kb.add_line()
        kb.add_button(label, color=color)
    return kb.get_keyboard()

MAIN_KEYBOARD = build_keyboard()

def get_main_keyboard() -> str:
    return MAIN_KEYBOARD