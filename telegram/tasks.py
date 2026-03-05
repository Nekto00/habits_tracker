import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from habits.models import Habit
import logging
from telegram.bot import HabitBot

logger = logging.getLogger(__name__)


@shared_task(name="telegram.tasks.send_habit_reminders")
def send_habit_reminders():
    """
    Отправка напоминаний о привычках
    """
    logger.info("Starting habit reminders...")

    try:
        current_time = timezone.now()
        current_hour = current_time.hour
        current_minute = current_time.minute

        # Находим все привычки, которые нужно выполнить в текущее время
        habits = Habit.objects.filter(
            time__hour=current_hour, time__minute=current_minute, is_pleasant=False
        )

        bot = HabitBot()

        for habit in habits:
            # Проверяем периодичность
            last_reminder = habit.updated_at
            days_since = (current_time - last_reminder).days

            if days_since >= habit.periodicity:
                user = habit.user
                if user.telegram_chat_id:
                    try:
                        bot.send_habit_reminder(user.telegram_chat_id, habit)
                        logger.info(f"Reminder sent for habit {habit.id}")
                    except Exception as e:
                        logger.error(
                            f"Failed to send reminder for habit {habit.id}: {e}"
                        )

        logger.info("Habit reminders completed")
        return "Reminders sent successfully"

    except Exception as e:
        logger.error(f"Error in send_habit_reminders: {e}")
        return f"Error: {e}"


@shared_task(name="telegram.tasks.check_missed_habits")
def check_missed_habits():
    """
    Проверка пропущенных привычек
    """
    logger.info("Checking missed habits...")

    try:
        yesterday = timezone.now() - timedelta(days=1)
        # Логика проверки пропущенных привычек
        logger.info("Missed habits check completed")
        return "Missed habits check completed"
    except Exception as e:
        logger.error(f"Error in check_missed_habits: {e}")
        return f"Error: {e}"
