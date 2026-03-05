from django.core.management.base import BaseCommand
from django.conf import settings
import logging
import sys

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Запуск Telegram бота"

    def add_arguments(self, parser):
        parser.add_argument(
            "--poll-interval", type=int, default=5, help="Интервал опроса в секундах"
        )

    def handle(self, *args, **options):
        # Импортируем бота только после настройки Django
        try:
            from telegram.bot import HabitBot

            self.stdout.write(self.style.SUCCESS("Запуск Telegram бота..."))
            self.stdout.write(
                self.style.WARNING(f"Токен: {settings.TELEGRAM_BOT_TOKEN}")
            )
            self.stdout.write(
                self.style.WARNING(f"Username: {settings.TELEGRAM_BOT_USERNAME}")
            )

            bot = HabitBot()
            bot.run()

        except ImportError as e:
            self.stdout.write(self.style.ERROR(f"Ошибка импорта: {e}"))
            sys.exit(1)
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("Бот остановлен"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Ошибка: {e}"))
            logger.exception("Bot error")
            sys.exit(1)
