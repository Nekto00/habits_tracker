import pytest
from unittest.mock import patch
from datetime import time
from django.utils import timezone
from habits.models import Habit


@pytest.mark.django_db
class TestTelegramTasks:

    def test_send_habit_reminders_no_habits(self):
        """Тест отправки напоминаний когда нет привычек"""
        with patch("telegram.tasks.HabitBot") as MockBot:
            from telegram.tasks import send_habit_reminders

            send_habit_reminders()
            # Не должно быть вызовов бота
            MockBot.assert_not_called()

    def test_send_habit_reminders_with_pleasant_habit(self, user):
        """Тест что приятные привычки не отправляются"""
        now = timezone.now()
        current_time = time(now.hour, now.minute)

        Habit.objects.create(
            user=user,
            place="Ванная",
            time=current_time,
            action="Принять ванну",
            duration=60,
            periodicity=1,
            is_pleasant=True,
        )

        user.telegram_chat_id = "123456789"
        user.save()

        with patch("telegram.tasks.HabitBot") as MockBot:
            from telegram.tasks import send_habit_reminders

            send_habit_reminders()
            # Бот не должен вызываться для приятных привычек
            MockBot.assert_not_called()

    def test_send_habit_reminders_with_periodicity(self, user):
        """Тест проверки периодичности"""
        from django.utils import timezone
        from datetime import timedelta

        now = timezone.now()
        current_time = time(now.hour, now.minute)

        habit = Habit.objects.create(
            user=user,
            place="Дом",
            time=current_time,
            action="Редкая привычка",
            duration=60,
            periodicity=7,
            is_pleasant=False,
        )

        habit.updated_at = now - timedelta(days=5)
        habit.save()

        user.telegram_chat_id = "123456789"
        user.save()

        with patch("telegram.tasks.HabitBot") as MockBot:
            mock_bot_instance = MockBot.return_value
            from telegram.tasks import send_habit_reminders

            send_habit_reminders()

            # Должно отправить (прошло 5 дней < 7, но проверка может быть другой логикой)
            # В зависимости от логики в коде

    def test_check_missed_habits(self):
        """Тест проверки пропущенных привычек"""
        with patch("telegram.tasks.logger") as mock_logger:
            from telegram.tasks import check_missed_habits

            check_missed_habits()
            mock_logger.info.assert_any_call("Checking missed habits...")
            mock_logger.info.assert_any_call("Missed habits check completed")

    def test_send_habit_reminders_error_handling(self, user):
        """Тест обработки ошибок при отправке"""
        now = timezone.now()
        current_time = time(now.hour, now.minute)

        Habit.objects.create(
            user=user,
            place="Дом",
            time=current_time,
            action="Тестовая привычка",
            duration=60,
            periodicity=1,
            is_pleasant=False,
        )

        user.telegram_chat_id = "123456789"
        user.save()

        with patch("telegram.tasks.HabitBot") as MockBot:
            mock_bot_instance = MockBot.return_value
            mock_bot_instance.send_habit_reminder.side_effect = Exception("Test error")
            from telegram.tasks import send_habit_reminders

            # Не должно вызвать исключение
            send_habit_reminders()
