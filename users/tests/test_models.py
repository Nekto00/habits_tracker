import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:

    def test_create_user(self):
        """Тест создания пользователя"""
        user = User.objects.create_user(
            username="testuser", password="testpass123", email="test@example.com"
        )

        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.check_password("testpass123")
        assert user.is_active
        assert not user.is_staff
        assert not user.is_superuser

    def test_create_user_with_telegram(self):
        """Тест создания пользователя с Telegram данными"""
        user = User.objects.create_user(
            username="teleuser",
            password="testpass123",
            telegram_chat_id="123456789",
            telegram_username="test_bot_user",
        )

        assert user.telegram_chat_id == "123456789"
        assert user.telegram_username == "test_bot_user"

    def test_user_str_method(self):
        """Тест строкового представления"""
        user = User.objects.create_user(username="strtest", password="testpass123")
        assert str(user) == "strtest"

    def test_create_superuser(self):
        """Тест создания суперпользователя"""
        admin = User.objects.create_superuser(
            username="admin", password="admin123", email="admin@example.com"
        )

        assert admin.is_superuser
        assert admin.is_staff
