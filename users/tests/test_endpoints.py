import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestUserEndpoints:

    def test_register_endpoint_get_not_allowed(self, api_client):
        """Тест: GET на регистрацию не разрешен"""
        url = reverse("register")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_register_endpoint_post_valid(self, api_client):
        """Тест: POST на регистрацию с валидными данными"""
        url = reverse("register")
        data = {
            "username": "newuser",
            "password": "test12345",
            "password2": "test12345",
            "email": "new@example.com",
        }
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["username"] == "newuser"
        assert "password" not in response.data

    def test_login_endpoint_get_not_allowed(self, api_client):
        """Тест: GET на вход не разрешен"""
        url = reverse("login")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_login_endpoint_post_valid(self, api_client, user):
        """Тест: POST на вход с валидными данными"""
        url = reverse("login")
        data = {"username": "testuser", "password": "testpass123"}
        response = api_client.post(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert "token" in response.data
        assert response.data["user"]["username"] == "testuser"

    def test_logout_endpoint(self, auth_client):
        """Тест: выход из системы"""
        url = reverse("logout")
        response = auth_client.post(url)
        assert response.status_code == status.HTTP_200_OK

    def test_profile_endpoint_unauthorized(self, api_client):
        """Тест: профиль без авторизации"""
        url = reverse("profile")
        response = api_client.get(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_profile_endpoint_authorized(self, auth_client, user):
        """Тест: профиль с авторизацией"""
        url = reverse("profile")
        response = auth_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == user.username

    def test_profile_update(self, auth_client):
        """Тест: обновление профиля"""
        url = reverse("profile")
        data = {
            "first_name": "Test",
            "last_name": "User",
            "email": "updated@example.com",
        }
        response = auth_client.patch(url, data, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["first_name"] == "Test"
        assert response.data["email"] == "updated@example.com"
