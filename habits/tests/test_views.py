import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestHabitAPI:

    def test_list_habits_unauthorized(self, api_client):
        """Тест доступа к списку привычек без авторизации"""
        url = reverse("habit-list")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_list_habits_authorized(self, auth_client):
        """Тест получения списка привычек с авторизацией"""
        url = reverse("habit-list")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert "results" in response.data

    def test_create_habit(self, auth_client):
        """Тест создания привычки"""
        url = reverse("habit-list")
        data = {
            "place": "Офис",
            "time": "09:00:00",
            "action": "Рабочая встреча",
            "duration": 60,
            "periodicity": 1,
            "is_public": False,
        }
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["action"] == data["action"]
        assert response.data["place"] == data["place"]

    def test_create_habit_with_invalid_duration(self, auth_client):
        """Тест создания привычки с невалидной длительностью"""
        url = reverse("habit-list")
        data = {
            "place": "Офис",
            "time": "09:00:00",
            "action": "Долгая привычка",
            "duration": 300,  # > 120 секунд
            "periodicity": 1,
        }
        response = auth_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_retrieve_habit(self, auth_client, habit):
        """Тест получения конкретной привычки"""
        url = reverse("habit-detail", args=[habit.id])
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["action"] == habit.action

    def test_update_habit(self, auth_client, habit):
        """Тест обновления привычки"""
        url = reverse("habit-detail", args=[habit.id])
        data = {
            "place": "Новое место",
            "action": "Обновленная привычка",
            "duration": 90,
        }
        response = auth_client.patch(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["place"] == data["place"]
        assert response.data["action"] == data["action"]
        assert response.data["duration"] == data["duration"]

    def test_delete_habit(self, auth_client, habit):
        """Тест удаления привычки"""
        url = reverse("habit-detail", args=[habit.id])
        response = auth_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_public_habits_list(self, api_client):
        """Тест получения публичных привычек"""
        url = reverse("public-habits")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK

    def test_cannot_edit_others_habit(self, auth_client, api_client, user):
        """Тест невозможности редактирования чужой привычки"""
        from users.models import User

        other_user = User.objects.create_user(username="other", password="test123")
        from habits.models import Habit
        from datetime import time

        other_habit = Habit.objects.create(
            user=other_user,
            place="Чужое место",
            time=time(8, 0),
            action="Чужая привычка",
            duration=60,
            periodicity=1,
        )

        url = reverse("habit-detail", args=[other_habit.id])
        response = auth_client.patch(url, {"action": "Попытка изменить"})
        assert response.status_code == status.HTTP_404_NOT_FOUND
