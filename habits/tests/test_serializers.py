import pytest
from habits.serializers import HabitSerializer, HabitListSerializer


@pytest.mark.django_db
class TestHabitSerializer:

    def test_habit_serializer_valid(self, user):
        """Тест валидного сериализатора"""
        data = {
            "place": "Дом",
            "time": "08:00:00",
            "action": "Зарядка",
            "duration": 60,
            "periodicity": 1,
            "is_public": True,
        }

        serializer = HabitSerializer(
            data=data, context={"request": type("Request", (), {"user": user})}
        )
        assert serializer.is_valid()
        assert serializer.validated_data["place"] == "Дом"

    def test_habit_serializer_invalid_duration(self, user):
        """Тест невалидной длительности"""
        data = {
            "place": "Дом",
            "time": "08:00:00",
            "action": "Зарядка",
            "duration": 300,  # > 120
            "periodicity": 1,
        }

        serializer = HabitSerializer(
            data=data, context={"request": type("Request", (), {"user": user})}
        )
        assert not serializer.is_valid()
        assert "duration" in serializer.errors

    def test_habit_serializer_invalid_periodicity(self, user):
        """Тест невалидной периодичности"""
        data = {
            "place": "Дом",
            "time": "08:00:00",
            "action": "Зарядка",
            "duration": 60,
            "periodicity": 10,  # > 7
        }

        serializer = HabitSerializer(
            data=data, context={"request": type("Request", (), {"user": user})}
        )
        assert not serializer.is_valid()
        assert "periodicity" in serializer.errors

    def test_habit_serializer_create(self, user, habit):
        """Тест создания привычки через сериализатор"""
        data = {
            "place": "Офис",
            "time": "09:00:00",
            "action": "Работа",
            "duration": 60,
            "periodicity": 1,
        }

        serializer = HabitSerializer(
            data=data, context={"request": type("Request", (), {"user": user})}
        )
        assert serializer.is_valid()
        habit = serializer.save()
        assert habit.user == user
        assert habit.place == "Офис"

    def test_habit_list_serializer(self, user, habit):
        """Тест сериализатора для списка"""
        serializer = HabitListSerializer(habit)
        data = serializer.data

        assert "id" in data
        assert "action" in data
        assert "place" in data
        assert "user_username" in data
        assert data["user_username"] == user.username
