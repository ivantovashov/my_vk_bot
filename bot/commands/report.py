from bot.commands.base import BaseCommand
from bot.db import expenses


class ReportCommand(BaseCommand):
    keys = ('отчет', 'итоги', '📊 отчет', '/report')

    def execute(self, ctx) -> None:
        totals = expenses.totals_by_category(ctx.user_id)

        if not totals:
            ctx.sender.send(
                user_id=ctx.user_id,
                text="У вас пока нет расходов, чтобы строить отчет.",
                keyboard=ctx.keyboard_provider()
            )
            return

        lines = ["📊 Ваши расходы по категориям:\n"]
        grand_total = 0.0

        for cat_name, amount_str in totals:
            lines.append(f"• {cat_name}: {amount_str} ₽")
            grand_total += float(amount_str)

        lines.append(f"\n💰 Итого: {grand_total:.2f} ₽".replace(".00", ""))

        ctx.sender.send(
            user_id=ctx.user_id,
            text="\n".join(lines),
            keyboard=ctx.keyboard_provider()
        )