"""
Pydantic модели для FastAPI
ЗАЧЕМ: Валидация и сериализация данных webhook и API
Затрагивает: Webhook endpoint, API responses
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime


class BitrixWebhookPayload(BaseModel):
    """
    Payload от Битрикс24 webhook
    ЗАЧЕМ: Валидация входящих данных от Битрикс24
    
    Пример:
    {
      "event": "ONCRMACTIVITYADD",
      "data": {
        "FIELDS": {
          "ID": "1634362",
          "TYPE_ID": "4"
        }
      },
      "ts": "1234567890",
      "auth": {...}
    }
    """
    event: str = Field(..., description="Тип события (ONCRMACTIVITYADD)")
    data: Dict[str, Any] = Field(..., description="Данные события")
    ts: Optional[str] = Field(None, description="Timestamp")
    auth: Optional[Dict[str, Any]] = Field(None, description="Данные авторизации")


class EmailClassificationResult(BaseModel):
    """
    Результат классификации email
    ЗАЧЕМ: Структурированный ответ с результатом обработки
    """
    email_id: str = Field(..., description="ID email дела")
    subject: str = Field(..., description="Тема письма")
    sender: Optional[str] = Field(None, description="Email отправителя")
    category: str = Field(..., description="Категория (КЛИЕНТСКИЕ/ГОСУДАРСТВЕННЫЕ/ФИНАНСОВЫЕ)")
    confidence: float = Field(..., ge=0, le=1, description="Уверенность классификации (0-1)")
    reason: str = Field(..., description="Причина классификации")
    sender_type: str = Field(..., description="Тип отправителя")
    keywords_found: List[str] = Field(default_factory=list, description="Найденные ключевые слова")
    needs_manual_review: bool = Field(..., description="Требуется ручная проверка")
    processed_at: datetime = Field(default_factory=datetime.now, description="Время обработки")


class WebhookResponse(BaseModel):
    """
    Ответ на webhook запрос
    ЗАЧЕМ: Стандартизированный ответ для Битрикс24
    """
    success: bool = Field(..., description="Успешность обработки")
    message: str = Field(..., description="Сообщение")
    email_id: Optional[str] = Field(None, description="ID обработанного email")
    classification: Optional[EmailClassificationResult] = Field(None, description="Результат классификации")
    error: Optional[str] = Field(None, description="Текст ошибки")


class HealthResponse(BaseModel):
    """
    Ответ health check endpoint
    ЗАЧЕМ: Проверка работоспособности сервера
    """
    status: str = Field(..., description="Статус сервера (healthy/unhealthy)")
    version: str = Field(..., description="Версия приложения")
    timestamp: datetime = Field(default_factory=datetime.now)
    bitrix24_connected: bool = Field(..., description="Подключение к Битрикс24")
    ai_agent_ready: bool = Field(..., description="ИИ агент готов")


class ProcessEmailRequest(BaseModel):
    """
    Запрос на обработку email по ID
    ЗАЧЕМ: Ручная обработка конкретного email через API
    """
    email_id: int = Field(..., description="ID email дела в Битрикс24")


class BatchProcessRequest(BaseModel):
    """
    Запрос на пакетную обработку email
    ЗАЧЕМ: Обработка нескольких email через API
    """
    date_from: Optional[str] = Field(None, description="Дата начала (YYYY-MM-DD)")
    limit: int = Field(10, ge=1, le=100, description="Количество email (1-100)")


class StatsResponse(BaseModel):
    """
    Статистика обработки
    ЗАЧЕМ: Метрики работы системы
    """
    total: int = Field(..., description="Всего обработано")
    successful: int = Field(..., description="Успешно")
    failed: int = Field(..., description="Ошибок")
    success_rate: float = Field(..., description="Процент успешных")
    by_category: Dict[str, int] = Field(..., description="Распределение по категориям")
    avg_confidence: Optional[float] = Field(None, description="Средняя уверенность")
