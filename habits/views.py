from rest_framework import generics, permissions
from django.db import models
from .models import Habit
from .serializers import HabitSerializer, HabitListSerializer
from .permissions import IsOwnerOrReadOnly
from .pagination import HabitPagination


class HabitListCreateView(generics.ListCreateAPIView):
    """
    Создание и список привычек текущего пользователя
    """

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = HabitPagination

    def get_queryset(self):
        # Для генерации Swagger документации
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()
        return Habit.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == "GET":
            return HabitListSerializer
        return HabitSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class HabitRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    Просмотр, обновление и удаление привычки
    """

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        # Для генерации Swagger документации
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()
        return Habit.objects.filter(user=self.request.user)


class PublicHabitListView(generics.ListAPIView):
    """
    Список публичных привычек
    """

    serializer_class = HabitListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = HabitPagination

    def get_queryset(self):
        queryset = Habit.objects.filter(is_public=True, is_pleasant=False)

        # Для генерации Swagger документации
        if getattr(self, "swagger_fake_view", False):
            return queryset.none()

        # Фильтрация по параметрам запроса
        is_pleasant = self.request.query_params.get("is_pleasant")
        if is_pleasant is not None:
            queryset = queryset.filter(is_pleasant=is_pleasant.lower() == "true")

        periodicity = self.request.query_params.get("periodicity")
        if periodicity:
            queryset = queryset.filter(periodicity=periodicity)

        # Поиск
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                models.Q(action__icontains=search) | models.Q(place__icontains=search)
            )

        # Сортировка
        ordering = self.request.query_params.get("ordering")
        if ordering:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by("-created_at")

        return queryset
