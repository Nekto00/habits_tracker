import pytest
from unittest.mock import Mock, patch


@pytest.mark.django_db
class TestTelegramBot:

    def test_bot_initialization(self):
        """Тест инициализации бота"""
        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            from telegram.bot import HabitBot

            bot = HabitBot()
            MockTeleBot.assert_called_once()
            assert bot.bot is not None

    def test_handle_start_existing_user(self, user):
        """Тест команды /start для существующего пользователя"""
        user.telegram_username = "testuser"
        user.save()

        mock_message = Mock()
        mock_message.from_user.id = 123456789
        mock_message.from_user.username = "testuser"
        mock_message.chat.id = 123456789

        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            mock_bot_instance = MockTeleBot.return_value
            from telegram.bot import HabitBot

            bot = HabitBot()

            bot.handle_start(mock_message)

            user.refresh_from_db()
            assert user.telegram_chat_id == "123456789"
            mock_bot_instance.reply_to.assert_called_once()

    def test_handle_start_new_user(self):
        """Тест команды /start для нового пользователя"""
        mock_message = Mock()
        mock_message.from_user.id = 123456789
        mock_message.from_user.username = "unknown_user"
        mock_message.chat.id = 123456789

        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            mock_bot_instance = MockTeleBot.return_value
            from telegram.bot import HabitBot

            bot = HabitBot()

            bot.handle_start(mock_message)

            mock_bot_instance.reply_to.assert_called_once()

    def test_handle_my_habits_with_habits(self, user, habit):
        """Тест команды /my_habits с привычками"""
        user.telegram_chat_id = "123456789"
        user.save()

        mock_message = Mock()
        mock_message.chat.id = 123456789

        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            mock_bot_instance = MockTeleBot.return_value
            from telegram.bot import HabitBot

            bot = HabitBot()

            bot.handle_my_habits(mock_message)

            mock_bot_instance.reply_to.assert_called_once()

    def test_handle_my_habits_without_habits(self, user):
        """Тест команды /my_habits без привычек"""
        user.telegram_chat_id = "123456789"
        user.save()

        mock_message = Mock()
        mock_message.chat.id = 123456789

        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            mock_bot_instance = MockTeleBot.return_value
            from telegram.bot import HabitBot

            bot = HabitBot()

            bot.handle_my_habits(mock_message)

            mock_bot_instance.reply_to.assert_called_once()

    def test_handle_help(self):
        """Тест команды /help"""
        mock_message = Mock()

        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            mock_bot_instance = MockTeleBot.return_value
            from telegram.bot import HabitBot

            bot = HabitBot()

            bot.handle_help(mock_message)

            mock_bot_instance.reply_to.assert_called_once()

    def test_send_habit_reminder(self, user, habit):
        """Тест отправки напоминания"""
        chat_id = 123456789

        with patch("telegram.bot.telebot.TeleBot") as MockTeleBot:
            mock_bot_instance = MockTeleBot.return_value
            from telegram.bot import HabitBot

            bot = HabitBot()

            bot.send_habit_reminder(chat_id, habit)

            mock_bot_instance.send_message.assert_called_once()
