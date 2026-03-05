import os
import django
import logging
import telebot
from django.conf import settings

# Настройка Django окружения
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from habits.models import Habit
from users.models import User

logger = logging.getLogger(__name__)


class HabitBot:
    def __init__(self):
        self.bot = telebot.TeleBot(settings.TELEGRAM_BOT_TOKEN)
        self.setup_handlers()

    def setup_handlers(self):
        @self.bot.message_handler(commands=["start"])
        def start(message):
            self.handle_start(message)

        @self.bot.message_handler(commands=["my_habits"])
        def my_habits(message):
            self.handle_my_habits(message)

        @self.bot.message_handler(commands=["help"])
        def help(message):
            self.handle_help(message)

    def handle_start(self, message):
        user_id = message.from_user.id
        username = message.from_user.username

        try:
            user = User.objects.get(telegram_username=username)
            user.telegram_chat_id = user_id
            user.save()
            self.bot.reply_to(
                message, f"Привет, {username}! Твой аккаунт успешно привязан к боту."
            )
        except User.DoesNotExist:
            self.bot.reply_to(
                message,
                f"Привет, {username}! Для использования бота нужно "
                f"сначала зарегистрироваться на сайте и добавить "
                f"свой Telegram username в профиле.",
            )
        except Exception as e:
            logger.error(f"Error in handle_start: {e}")
            self.bot.reply_to(
                message, "Произошла ошибка. Пожалуйста, попробуйте позже."
            )

    def handle_my_habits(self, message):
        try:
            user = User.objects.get(telegram_chat_id=message.chat.id)
            habits = Habit.objects.filter(user=user)[:5]

            if habits:
                response = "Твои привычки на сегодня:\n\n"
                for habit in habits:
                    response += f"📍 {habit.action}\n"
                    response += f"⏰ {habit.time.strftime('%H:%M')} в {habit.place}\n"
                    response += f"🔄 Каждые {habit.periodicity} дн.\n\n"
            else:
                response = "У тебя пока нет привычек. Создай их на сайте!"

            self.bot.reply_to(message, response)
        except User.DoesNotExist:
            self.bot.reply_to(message, "Сначала привяжи аккаунт командой /start")
        except Exception as e:
            logger.error(f"Error in handle_my_habits: {e}")
            self.bot.reply_to(message, "Произошла ошибка при получении привычек.")

    def handle_help(self, message):
        help_text = """
        Доступные команды:
        /start - Привязать аккаунт
        /my_habits - Мои привычки на сегодня
        /help - Справка

        Бот будет присылать напоминания о привычках.
        """
        self.bot.reply_to(message, help_text)

    def send_habit_reminder(self, chat_id, habit):
        """Отправка напоминания о привычке"""
        message = f"""
🔔 Напоминание о привычке!

📌 {habit.action}
📍 Место: {habit.place}
⏰ Время: {habit.time.strftime('%H:%M')}
⚡️ Выполнить за: {habit.duration} сек.

Не забудь выполнить! 💪
        """
        try:
            self.bot.send_message(chat_id, message)
            logger.info(f"Reminder sent to {chat_id} for habit {habit.id}")
        except Exception as e:
            logger.error(f"Failed to send reminder: {e}")

    def run(self):
        """Запуск бота"""
        logger.info("Starting Telegram bot...")
        try:
            self.bot.polling(none_stop=True)
        except Exception as e:
            logger.error(f"Bot polling error: {e}")


if __name__ == "__main__":
    bot = HabitBot()
    bot.run()
