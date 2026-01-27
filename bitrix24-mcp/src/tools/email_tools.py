"""
MCP инструменты для работы с email делами в Битрикс24
ЗАЧЕМ: Регистрация всех email инструментов в MCP сервере
Затрагивает: Битрикс24 CRM API, email дела, вложения, связанные сущности
"""

from fastmcp import FastMCP
from typing import Optional, Dict, Any

# Импорт функций из модулей
# ЗАЧЕМ: Модульная структура согласно правилам проекта (макс 300 строк на файл)
from .email_activities import get_email_activities as _get_email_activities
from .email_activities import search_email_activities as _search_email_activities
from .email_attachments import get_email_attachments as _get_email_attachments
from .email_owner import get_email_owner_info as _get_email_owner_info
from .email_owner import enrich_email_with_owner

# Инициализация MCP сервера
# ЗАЧЕМ: Регистрация инструментов для использования через MCP протокол
mcp = FastMCP("Bitrix24 Email Server")


@mcp.tool()
async def get_email_activities(
    direction: str = "incoming",
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    responsible_id: Optional[int] = None,
    limit: int = 50
) -> Dict[str, Any]:
    """
    Получить email дела из Битрикс24 с фильтрацией
    ЗАЧЕМ: Основной инструмент для получения входящих email для анализа ИИ
    """
    return await _get_email_activities(direction, date_from, date_to, responsible_id, limit)


@mcp.tool()
async def get_email_attachments(
    activity_id: int,
    download_content: bool = False
) -> Dict[str, Any]:
    """
    Получить вложения для конкретного email дела
    ЗАЧЕМ: Извлечение файлов из email для анализа ИИ
    """
    return await _get_email_attachments(activity_id, download_content)


@mcp.tool()
async def search_email_activities(
    query: Optional[str] = None,
    sender_email: Optional[str] = None,
    subject_contains: Optional[str] = None,
    owner_type: Optional[str] = None,
    owner_id: Optional[int] = None,
    limit: int = 50
) -> Dict[str, Any]:
    """
    Поиск email дел по различным критериям
    ЗАЧЕМ: Найти конкретные email для анализа или связать с сущностями CRM
    """
    return await _search_email_activities(query, sender_email, subject_contains, owner_type, owner_id, limit)


@mcp.tool()
async def get_email_owner_info(
    owner_type_id: int,
    owner_id: int
) -> Dict[str, Any]:
    """
    Получить информацию о связанной сущности CRM
    ЗАЧЕМ: Понять к какой сделке/лиду/контакту привязан email и в какой стадии
    """
    return await _get_email_owner_info(owner_type_id, owner_id)


# Экспорт вспомогательной функции
# ЗАЧЕМ: Доступ к функции обогащения email для других модулей
__all__ = ['mcp', 'get_email_activities', 'get_email_attachments', 'search_email_activities', 'get_email_owner_info', 'enrich_email_with_owner']
