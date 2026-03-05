from rest_framework import generics, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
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
        return Habit.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return HabitListSerializer
        return HabitSerializer


class HabitRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    Просмотр, обновление и удаление привычки
    """
    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)


class PublicHabitListView(generics.ListAPIView):
    """
    Список публичных привычек
    """
    serializer_class = HabitListSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = HabitPagination
    queryset = Habit.objects.filter(is_public=True, is_pleasant=False)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_pleasant', 'periodicity']
    search_fields = ['action', 'place']
    ordering_fields = ['time', 'created_at']