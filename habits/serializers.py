from rest_framework import serializers
from .models import Habit
from .validators import (
    validate_periodicity,
    validate_reward_and_related_habit,
    validate_related_habit,
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at", "user"]

    def validate_periodicity(self, value):
        return validate_periodicity(value)

    def validate(self, data):
        user = self.context["request"].user

        # Валидация длительности только для полезных привычек
        if not data.get("is_pleasant", False):
            if data.get("duration", 0) > 120:
                raise serializers.ValidationError(
                    {"duration": "Время выполнения не должно превышать 120 секунд"}
                )

        # Валидация вознаграждения и связанной привычки
        validate_reward_and_related_habit(
            data.get("reward"),
            data.get("related_habit"),
            data.get("is_pleasant", False),
        )

        # Валидация связанной привычки
        if data.get("related_habit"):
            validate_related_habit(data["related_habit"], user)

        return data

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class HabitListSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Habit
        fields = [
            "id",
            "action",
            "place",
            "time",
            "is_pleasant",
            "is_public",
            "user_username",
            "periodicity",
        ]
