import pytest
from django.core.exceptions import ValidationError
from habits.validators import (
    validate_habit_time,
    validate_periodicity,
    validate_reward_and_related_habit,
    validate_related_habit,
)


class TestValidators:

    def test_validate_habit_time_valid(self):
        """Тест валидного времени выполнения"""
        assert validate_habit_time(60) == 60
        assert validate_habit_time(120) == 120

    def test_validate_habit_time_invalid(self):
        """Тест невалидного времени выполнения (>120)"""
        with pytest.raises(ValidationError) as exc_info:
            validate_habit_time(121)
        assert "Время выполнения не должно превышать 120 секунд" in str(exc_info.value)

        with pytest.raises(ValidationError):
            validate_habit_time(300)

    def test_validate_periodicity_valid(self):
        """Тест валидной периодичности"""
        assert validate_periodicity(1) == 1
        assert validate_periodicity(7) == 7
        assert validate_periodicity(3) == 3

    def test_validate_periodicity_invalid(self):
        """Тест невалидной периодичности (<1 или >7)"""
        with pytest.raises(ValidationError) as exc_info:
            validate_periodicity(0)
        assert "Периодичность должна быть от 1 до 7 дней" in str(exc_info.value)

        with pytest.raises(ValidationError):
            validate_periodicity(8)

        with pytest.raises(ValidationError):
            validate_periodicity(-1)

    def test_validate_reward_and_related_habit_pleasant_with_reward(self):
        """Тест: приятная привычка с вознаграждением"""
        with pytest.raises(ValidationError) as exc_info:
            validate_reward_and_related_habit(
                reward="Шоколадка", related_habit=None, is_pleasant=True
            )
        assert "У приятной привычки не может быть вознаграждения" in str(exc_info.value)

    def test_validate_reward_and_related_habit_pleasant_with_related(self):
        """Тест: приятная привычка со связанной привычкой"""
        with pytest.raises(ValidationError) as exc_info:
            validate_reward_and_related_habit(
                reward=None, related_habit="some_habit", is_pleasant=True
            )
        assert (
            "У приятной привычки не может быть вознаграждения или связанной привычки"
            in str(exc_info.value)
        )

    def test_validate_reward_and_related_habit_both_present(self):
        """Тест: полезная привычка с reward и related_habit одновременно"""
        with pytest.raises(ValidationError) as exc_info:
            validate_reward_and_related_habit(
                reward="Шоколадка", related_habit="some_habit", is_pleasant=False
            )
        assert (
            "Нельзя одновременно указывать вознаграждение и связанную привычку"
            in str(exc_info.value)
        )

    def test_validate_reward_and_related_habit_valid(self):
        """Тест: валидные комбинации"""
        # Только reward
        assert (
            validate_reward_and_related_habit(
                reward="Шоколадка", related_habit=None, is_pleasant=False
            )
            is True
        )

        # Только related_habit
        assert (
            validate_reward_and_related_habit(
                reward=None, related_habit="some_habit", is_pleasant=False
            )
            is True
        )

        # Ничего
        assert (
            validate_reward_and_related_habit(
                reward=None, related_habit=None, is_pleasant=False
            )
            is True
        )

        # Приятная привычка без ничего
        assert (
            validate_reward_and_related_habit(
                reward=None, related_habit=None, is_pleasant=True
            )
            is True
        )

    def test_validate_related_habit_not_pleasant(self):
        """Тест: связанная привычка не является приятной"""

        class MockHabit:
            def __init__(self, is_pleasant):
                self.is_pleasant = is_pleasant

        related = MockHabit(is_pleasant=False)

        with pytest.raises(ValidationError) as exc_info:
            validate_related_habit(related, "user")
        assert "Связанной привычкой может быть только приятная привычка" in str(
            exc_info.value
        )

    def test_validate_related_habit_wrong_user(self):
        """Тест: связанная привычка принадлежит другому пользователю"""

        class MockHabit:
            def __init__(self, user):
                self.is_pleasant = True
                self.user = user

        related = MockHabit(user="other_user")

        with pytest.raises(ValidationError) as exc_info:
            validate_related_habit(related, "current_user")
        assert "Можно использовать только свои привычки" in str(exc_info.value)

    def test_validate_related_habit_valid(self):
        """Тест: валидная связанная привычка"""

        class MockHabit:
            def __init__(self, user):
                self.is_pleasant = True
                self.user = user

        related = MockHabit(user="same_user")

        assert validate_related_habit(related, "same_user") is True
