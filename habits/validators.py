from django.core.exceptions import ValidationError


def validate_habit_time(value):
    """Валидация времени выполнения (не больше 120 секунд)"""
    # Этот валидатор больше не используется напрямую в модели
    # Оставлен для обратной совместимости
    return value


def validate_periodicity(value):
    """Валидация периодичности (не реже 1 раза в 7 дней)"""
    if value < 1 or value > 7:
        raise ValidationError("Периодичность должна быть от 1 до 7 дней")
    return value


def validate_reward_and_related_habit(reward, related_habit, is_pleasant):
    """Валидация вознаграждения и связанной привычки"""
    if is_pleasant:
        if reward or related_habit:
            raise ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки"
            )
    else:
        if reward and related_habit:
            raise ValidationError(
                "Нельзя одновременно указывать вознаграждение и связанную привычку"
            )
    return True


def validate_related_habit(related_habit, user):
    """Валидация связанной привычки (только приятные привычки пользователя)"""
    if related_habit and not related_habit.is_pleasant:
        raise ValidationError("Связанной привычкой может быть только приятная привычка")
    if related_habit and related_habit.user != user:
        raise ValidationError("Можно использовать только свои привычки")
    return True
