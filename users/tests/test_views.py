import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestUserAPI:

    def test_user_registration(self, api_client):
        """Тест регистрации пользователя"""
        url = reverse("register")
        data = {
            "username": "newuser",
            "password": "testpass123",
            "password2": "testpass123",
            "email": "new@example.com",
        }
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["username"] == data["username"]

    def test_user_registration_password_mismatch(self, api_client):
        """Тест регистрации с несовпадающими паролями"""
        url = reverse("register")
        data = {
            "username": "newuser",
            "password": "pass123",
            "password2": "pass456",
            "email": "new@example.com",
        }
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_user_login(self, api_client, user):
        """Тест входа пользователя"""
        url = reverse("login")
        data = {"username": "testuser", "password": "testpass123"}
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert "token" in response.data
        assert response.data["user"]["username"] == "testuser"

    def test_user_login_invalid_credentials(self, api_client):
        """Тест входа с неверными данными"""
        url = reverse("login")
        data = {"username": "wrong", "password": "wrong"}
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_user_profile(self, auth_client, user):
        """Тест получения профиля"""
        url = reverse("profile")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == user.username

    def test_user_logout(self, auth_client):
        """Тест выхода пользователя"""
        url = reverse("logout")
        response = auth_client.post(url)
        assert response.status_code == status.HTTP_200_OK
