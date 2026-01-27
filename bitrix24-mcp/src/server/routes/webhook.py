"""
Webhook endpoint для Битрикс24
ЗАЧЕМ: Прием событий о новых email делах от Битрикс24
Затрагивает: Битрикс24 исходящий webhook, EmailProcessor, AI Agent
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from typing import Dict, Any
import sys
import os

# Добавить путь к src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

from src.server.models import BitrixWebhookPayload, WebhookResponse
from src.server.config import settings
from src.integration.email_processor import EmailProcessor
from src.agents.ai_agent_mock import AIAgent1Mock
from src.utils.logger import logger, log_email_processed, log_error, classification_logger

# Создать router
# ЗАЧЕМ: Группировка webhook endpoints
router = APIRouter(prefix="/webhook", tags=["webhook"])

# Инициализировать ИИ агента
# ЗАЧЕМ: Использовать один экземпляр для всех запросов
ai_agent = AIAgent1Mock()
email_processor = EmailProcessor(ai_agent)


async def process_email_activity(activity_id: str):
    """
    Обработать email дело в фоне
    ЗАЧЕМ: Не блокировать ответ webhook, обрабатывать асинхронно
    
    Args:
        activity_id: ID email дела из Битрикс24
    """
    try:
        logger.info(f"📧 Начало обработки email ID: {activity_id}")
        
        # Получить и обработать email
        # ЗАЧЕМ: Использовать существующую логику EmailProcessor
        result = await email_processor.process_single_email(int(activity_id))
        
        if result.get('status') == 'processed':
            classification = result['classification']
            
            # Логировать результат
            log_email_processed(
                email_id=activity_id,
                category=classification['category'],
                confidence=classification['confidence'],
                status='success'
            )
            
            # Сохранить в JSON лог
            classification_logger.log_classification(result)
            
            logger.info(
                f"✅ Email {activity_id} обработан: {classification['category']} "
                f"(confidence: {classification['confidence']:.0%})"
            )
        else:
            log_error(
                context=f"process_email_{activity_id}",
                error=result.get('error', 'Unknown error'),
                email_id=activity_id
            )
            logger.error(f"❌ Ошибка обработки email {activity_id}: {result.get('error')}")
            
    except Exception as e:
        log_error(
            context=f"process_email_{activity_id}",
            error=str(e),
            email_id=activity_id
        )
        logger.error(f"❌ Критическая ошибка при обработке {activity_id}: {e}", exc_info=True)


@router.post("/bitrix24", response_model=WebhookResponse)
async def bitrix24_webhook(
    payload: BitrixWebhookPayload,
    background_tasks: BackgroundTasks,
    request: Request
):
    """
    Webhook endpoint для событий Битрикс24
    ЗАЧЕМ: Принимать уведомления о новых email делах
    
    События:
    - ONCRMACTIVITYADD - новое дело создано
    
    Args:
        payload: Данные от Битрикс24
        background_tasks: Фоновые задачи FastAPI
        request: HTTP запрос
    
    Returns:
        WebhookResponse: Подтверждение приема
    """
    logger.info(f"📨 Получен webhook: {payload.event}")
    
    # Проверить тип события
    # ЗАЧЕМ: Обрабатывать только события создания email дел
    if payload.event != "ONCRMACTIVITYADD":
        logger.warning(f"⚠️  Неизвестное событие: {payload.event}")
        return WebhookResponse(
            success=False,
            message=f"Событие {payload.event} не поддерживается",
            error="Unsupported event type"
        )
    
    # Извлечь ID дела
    # ЗАЧЕМ: Получить ID для обработки
    try:
        fields = payload.data.get("FIELDS", {})
        activity_id = fields.get("ID")
        type_id = fields.get("TYPE_ID")
        
        if not activity_id:
            raise ValueError("ID дела не найден в payload")
        
        # Проверить что это email (TYPE_ID=4)
        # ЗАЧЕМ: Обрабатывать только email, игнорировать звонки/встречи
        if type_id and type_id != "4":
            logger.info(f"ℹ️  Пропускаем дело {activity_id} (TYPE_ID={type_id}, не email)")
            return WebhookResponse(
                success=True,
                message=f"Дело {activity_id} не является email, пропущено",
                email_id=activity_id
            )
        
        logger.info(f"📧 Email дело ID: {activity_id}, TYPE_ID: {type_id}")
        
    except Exception as e:
        log_error(context="webhook_parse", error=str(e))
        logger.error(f"❌ Ошибка парсинга webhook: {e}")
        raise HTTPException(status_code=400, detail=f"Неверный формат данных: {e}")
    
    # Добавить обработку в фоновые задачи
    # ЗАЧЕМ: Быстро ответить Битрикс24, обработать email асинхронно
    if settings.auto_process_emails:
        background_tasks.add_task(process_email_activity, activity_id)
        logger.info(f"⏳ Email {activity_id} добавлен в очередь обработки")
        
        return WebhookResponse(
            success=True,
            message=f"Email {activity_id} принят в обработку",
            email_id=activity_id
        )
    else:
        logger.info(f"ℹ️  Автообработка отключена, email {activity_id} не обработан")
        return WebhookResponse(
            success=True,
            message=f"Email {activity_id} получен, автообработка отключена",
            email_id=activity_id
        )


@router.get("/test")
async def webhook_test():
    """
    Тестовый endpoint для проверки webhook
    ЗАЧЕМ: Проверить что webhook доступен
    """
    return {
        "status": "ok",
        "message": "Webhook endpoint работает",
        "auto_process": settings.auto_process_emails
    }
