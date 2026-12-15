import unittest
from unittest.mock import patch, MagicMock
from main import main
from bot.core import VkBot

class CorrectRun(unittest.TestCase):


    @patch("main.bot")
    def test_bot_run(self, mock_bot):
        """Проверяет, что main() вызывает bot.run()."""
        main()
        mock_bot.run.assert_called_once()


    @patch("bot.core.time.sleep", return_value=None)
    def test_run_logs_started_and_listen(self, mock_sleep):
        """Проверяет, что VkBot.run() пишет 'Бот запущен' и 'Начинаю listen()...'."""
        longpoll = MagicMock()
        longpoll.listen.side_effect = KeyboardInterrupt()

        bot = VkBot(
            longpoll=longpoll,
            router=MagicMock(),
            sender=MagicMock(),
        )

        with self.assertLogs("bot.core", level="INFO") as cm:
            bot.run()

        logs = "\n".join(cm.output)
        self.assertIn("Бот запущен", logs)
        self.assertIn("Начинаю listen()...", logs)


if __name__ == '__main__':
    unittest.main()