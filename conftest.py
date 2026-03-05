import os
import django
import pytest

def pytest_configure():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()

@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()

@pytest.fixture
def user(db):
    from users.models import User
    user = User.objects.create_user(
        username='testuser',
        password='testpass123',
        email='test@example.com'
    )
    return user

@pytest.fixture
def auth_client(api_client, user):
    from rest_framework.authtoken.models import Token
    token, _ = Token.objects.get_or_create(user=user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
    return api_client

@pytest.fixture
def habit(user):
    from habits.models import Habit
    from datetime import time
    habit = Habit.objects.create(
        user=user,
        place='Тестовое место',
        time=time(10, 0),
        action='Тестовая привычка',
        duration=60,
        periodicity=1,
        is_public=True
    )
    return habit