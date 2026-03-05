import pytest
from rest_framework.test import APIRequestFactory
from habits.permissions import IsOwnerOrReadOnly
from habits.models import Habit
from users.models import User


@pytest.mark.django_db
class TestPermissions:

    def setup_method(self):
        self.factory = APIRequestFactory()
        self.permission = IsOwnerOrReadOnly()

    def test_is_owner_or_readonly_owner(self, user, habit):
        """Тест: владелец имеет доступ на запись"""
        request = self.factory.get("/")
        request.user = user

        assert self.permission.has_object_permission(request, None, habit) is True

        request = self.factory.post("/")
        request.user = user
        assert self.permission.has_object_permission(request, None, habit) is True

    def test_is_owner_or_readonly_not_owner(self, user):
        """Тест: не-владелец имеет только чтение"""
        other_user = User.objects.create_user(username="other", password="test123")

        from datetime import time

        other_habit = Habit.objects.create(
            user=other_user,
            place="Дом",
            time=time(8, 0),
            action="Чужая привычка",
            duration=60,
            periodicity=1,
        )

        # GET запрос - разрешено
        request = self.factory.get("/")
        request.user = user
        assert self.permission.has_object_permission(request, None, other_habit) is True

        # POST запрос - запрещено
        request = self.factory.post("/")
        request.user = user
        assert (
            self.permission.has_object_permission(request, None, other_habit) is False
        )

        # PUT запрос - запрещено
        request = self.factory.put("/")
        request.user = user
        assert (
            self.permission.has_object_permission(request, None, other_habit) is False
        )

        # DELETE запрос - запрещено
        request = self.factory.delete("/")
        request.user = user
        assert (
            self.permission.has_object_permission(request, None, other_habit) is False
        )

    def test_is_owner_or_readonly_anonymous(self, habit):
        """Тест: анонимный пользователь имеет только чтение"""
        request = self.factory.get("/")
        request.user = None

        assert self.permission.has_object_permission(request, None, habit) is True

        request = self.factory.post("/")
        request.user = None
        assert self.permission.has_object_permission(request, None, habit) is False
