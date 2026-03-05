import pytest
from datetime import time
from django.core.exceptions import ValidationError
from habits.models import Habit


@pytest.mark.django_db
class TestHabitModel:

    def test_create_habit(self, user):
        """Тест создания привычки"""
        habit = Habit.objects.create(
            user=user,
            place="Дом",
            time=time(8, 0),
            action="Утренняя зарядка",
            duration=60,
            periodicity=1,
        )

        assert habit.action == "Утренняя зарядка"
        assert habit.user == user
        assert habit.place == "Дом"
        assert habit.duration == 60
        assert habit.periodicity == 1
        assert habit.is_pleasant is False

    def test_habit_str_method(self, habit):
        """Тест строкового представления"""
        expected = f"{habit.action} - {habit.user.username}"
        assert str(habit) == expected

    def test_habit_with_long_duration_should_fail(self, user):
        """Тест валидации длительности (>120 секунд)"""
        with pytest.raises(ValidationError) as exc_info:
            habit = Habit(
                user=user,
                place="Дом",
                time=time(8, 0),
                action="Долгая привычка",
                duration=300,  # Превышает 120 секунд
                periodicity=1,
            )
            habit.full_clean()

        assert "duration" in str(exc_info.value)

    def test_habit_with_invalid_periodicity(self, user):
        """Тест валидации периодичности (>7 дней)"""
        with pytest.raises(ValidationError) as exc_info:
            habit = Habit(
                user=user,
                place="Дом",
                time=time(8, 0),
                action="Редкая привычка",
                duration=60,
                periodicity=10,  # Превышает 7 дней
            )
            habit.full_clean()

        assert "periodicity" in str(exc_info.value)

    def test_habit_with_reward_and_related_habit(self, user):
        """Тест невозможности одновременного указания reward и related_habit"""
        # Создаем приятную привычку с корректной длительностью
        pleasant_habit = Habit.objects.create(
            user=user,
            place="Ванная",
            time=time(20, 0),
            action="Принять ванну",
            duration=60,  # Исправлено: теперь 60 секунд вместо 900
            is_pleasant=True,
            periodicity=1,
        )

        # Создаем привычку с reward и related_habit
        habit = Habit(
            user=user,
            place="Дом",
            time=time(8, 0),
            action="Зарядка",
            duration=60,
            reward="Шоколадка",
            related_habit=pleasant_habit,
            periodicity=1,
        )

        # Должно вызвать ValidationError при вызове clean
        with pytest.raises(ValidationError) as exc_info:
            habit.clean()

        # Проверяем сообщение об ошибке
        error_message = str(exc_info.value)
        assert (
            "Нельзя одновременно указывать вознаграждение и связанную привычку"
            in error_message
        )

    def test_pleasant_habit_cannot_have_reward(self, user):
        """Тест что приятная привычка не может иметь вознаграждение"""
        habit = Habit(
            user=user,
            place="Ванная",
            time=time(20, 0),
            action="Принять ванну",
            duration=60,
            is_pleasant=True,
            reward="Десерт",
            periodicity=1,
        )

        with pytest.raises(ValidationError) as exc_info:
            habit.clean()

        error_message = str(exc_info.value)
        assert (
            "У приятной привычки не может быть вознаграждения или связанной привычки"
            in error_message
        )

    def test_pleasant_habit_cannot_have_related_habit(self, user):
        """Тест что приятная привычка не может иметь связанную привычку"""
        # Создаем другую привычку
        other_habit = Habit.objects.create(
            user=user,
            place="Дом",
            time=time(8, 0),
            action="Другая привычка",
            duration=60,
            periodicity=1,
        )

        # Создаем приятную привычку со связанной привычкой
        habit = Habit(
            user=user,
            place="Ванная",
            time=time(20, 0),
            action="Принять ванну",
            duration=60,
            is_pleasant=True,
            related_habit=other_habit,
            periodicity=1,
        )

        with pytest.raises(ValidationError) as exc_info:
            habit.clean()

        error_message = str(exc_info.value)
        assert (
            "У приятной привычки не может быть вознаграждения или связанной привычки"
            in error_message
        )

    def test_related_habit_must_be_pleasant(self, user):
        """Тест что связанная привычка должна быть приятной"""
        # Создаем неприятную привычку
        unpleasant_habit = Habit.objects.create(
            user=user,
            place="Дом",
            time=time(8, 0),
            action="Неприятная привычка",
            duration=60,
            is_pleasant=False,
            periodicity=1,
        )

        # Создаем полезную привычку, которая ссылается на неприятную
        habit = Habit(
            user=user,
            place="Дом",
            time=time(9, 0),
            action="Полезная привычка",
            duration=60,
            related_habit=unpleasant_habit,
            periodicity=1,
        )

        with pytest.raises(ValidationError) as exc_info:
            habit.clean()

        error_message = str(exc_info.value)
        assert (
            "Связанной привычкой может быть только приятная привычка" in error_message
        )

    def test_related_habit_must_belong_to_user(self, user):
        """Тест что связанная привычка должна принадлежать тому же пользователю"""
        from users.models import User

        # Создаем другого пользователя
        other_user = User.objects.create_user(username="other", password="test123")

        # Создаем привычку другого пользователя
        others_habit = Habit.objects.create(
            user=other_user,
            place="Дом",
            time=time(8, 0),
            action="Чужая привычка",
            duration=60,
            is_pleasant=True,
            periodicity=1,
        )

        # Создаем привычку текущего пользователя, которая ссылается на чужую
        habit = Habit(
            user=user,
            place="Дом",
            time=time(9, 0),
            action="Моя привычка",
            duration=60,
            related_habit=others_habit,
            periodicity=1,
        )

        with pytest.raises(ValidationError) as exc_info:
            habit.clean()

        error_message = str(exc_info.value)
        assert "Можно использовать только свои привычки" in error_message
