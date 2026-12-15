from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from bot.categories import PREDEFINED

def get_categories_keyboard() -> str:
    kb = VkKeyboard(one_time=True)
    for i, cat in enumerate(PREDEFINED):
        if i > 0 and i % 2 == 0:
            kb.add_line()
        kb.add_button(cat.display, color=VkKeyboardColor.PRIMARY)
    kb.add_line()
    kb.add_button("Отмена", color=VkKeyboardColor.NEGATIVE)
    return kb.get_keyboard()