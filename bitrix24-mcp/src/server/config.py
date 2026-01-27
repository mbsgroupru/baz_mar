"""
Конфигурация FastAPI сервера
ЗАЧЕМ: Централизованное управление настройками приложения
Затрагивает: Все компоненты сервера
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Загрузить переменные окружения
load_dotenv()


class Settings(BaseSettings):
    """
    Настройки приложения
    ЗАЧЕМ: Единая точка конфигурации с валидацией через Pydantic
    """
    
    # Основные настройки
    # ЗАЧЕМ: Базовая информация о приложении
    app_name: str = "Bitrix24 Email Classifier"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Сервер
    # ЗАЧЕМ: Настройки запуска FastAPI сервера
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False
    
    # Битрикс24
    # ЗАЧЕМ: Подключение к Битрикс24 API
    bitrix24_webhook_url: str = os.getenv("BITRIX24_WEBHOOK_URL", "")
    bitrix24_domain: str = os.getenv("BITRIX24_DOMAIN", "your-portal.bitrix24.ru")
    
    # Webhook безопасность
    # ЗАЧЕМ: Защита webhook endpoint от несанкционированного доступа
    webhook_secret: Optional[str] = os.getenv("WEBHOOK_SECRET", None)
    
    # Логирование
    # ЗАЧЕМ: Уровень детализации логов
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # ИИ Агент
    # ЗАЧЕМ: Настройки для реального ИИ
    use_real_ai: bool = False
    
    # Yandex GPT
    yandex_gpt_api_key: Optional[str] = os.getenv("YANDEX_GPT_API_KEY", None)
    yandex_folder_id: Optional[str] = os.getenv("YANDEX_FOLDER_ID", None)
    
    # OpenAI / Anthropic
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY", None)
    anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY", None)
    ai_model: str = "gpt-4"
    
    # Обработка email
    # ЗАЧЕМ: Настройки поведения обработчика
    auto_process_emails: bool = True
    confidence_threshold: float = 0.7  # Порог для ручной проверки
    max_emails_per_batch: int = 50
    
    # CORS
    # ЗАЧЕМ: Настройки Cross-Origin Resource Sharing
    cors_origins: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Глобальный экземпляр настроек
# ЗАЧЕМ: Единая точка доступа к конфигурации
settings = Settings()


def validate_settings():
    """
    Валидация критических настроек
    ЗАЧЕМ: Проверить что все необходимые настройки заданы
    
    Raises:
        ValueError: Если критические настройки отсутствуют
    """
    errors = []
    
    # Проверить Битрикс24 webhook
    if not settings.bitrix24_webhook_url:
        errors.append("BITRIX24_WEBHOOK_URL не задан в .env")
    
    # Проверить API ключи если используется реальный ИИ
    if settings.use_real_ai:
        if not settings.openai_api_key and not settings.anthropic_api_key:
            errors.append(
                "Для use_real_ai=True нужен OPENAI_API_KEY или ANTHROPIC_API_KEY"
            )
    
    if errors:
        raise ValueError(
            "Ошибки конфигурации:\n" + "\n".join(f"  - {e}" for e in errors)
        )


# Валидировать при импорте
try:
    validate_settings()
except ValueError as e:
    print(f"⚠️  {e}")
    print("💡 Создайте файл .env на основе .env.example")
