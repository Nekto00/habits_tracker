import pytest
from unittest.mock import patch
from io import StringIO
from django.core.management import call_command


class TestManagementCommands:

    def test_runbot_command(self):
        """Тест команды runbot"""
        # Мокаем HabitBot там где он используется - в модуле bot, а не в runbot
        with patch("telegram.bot.HabitBot") as MockBot:
            mock_bot_instance = MockBot.return_value

            out = StringIO()
            call_command("runbot", stdout=out)

            # Проверяем что бот был создан и запущен
            MockBot.assert_called_once()
            mock_bot_instance.run.assert_called_once()
            assert "Запуск Telegram бота" in out.getvalue()

    def test_runbot_command_with_poll_interval(self):
        """Тест команды runbot с интервалом опроса"""
        with patch("telegram.bot.HabitBot") as MockBot:
            mock_bot_instance = MockBot.return_value

            out = StringIO()
            call_command("runbot", poll_interval=10, stdout=out)

            MockBot.assert_called_once()
            mock_bot_instance.run.assert_called_once()

    def test_runbot_command_keyboard_interrupt(self):
        """Тест прерывания бота (Ctrl+C)"""
        with patch("telegram.bot.HabitBot") as MockBot:
            mock_bot_instance = MockBot.return_value
            mock_bot_instance.run.side_effect = KeyboardInterrupt()

            out = StringIO()
            call_command("runbot", stdout=out)

            assert "Бот остановлен" in out.getvalue()
