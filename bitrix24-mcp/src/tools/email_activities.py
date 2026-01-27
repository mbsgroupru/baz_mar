"""
Инструменты для работы с email делами в Битрикс24
ЗАЧЕМ: Получение и фильтрация email дел из CRM
Затрагивает: crm.activity.list API, фильтрация email
"""

from typing import Optional, Dict, Any
from .bitrix_client import b24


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
    
    Args:
        direction: Направление email (incoming/outgoing/all)
        date_from: Дата начала периода (YYYY-MM-DD)
        date_to: Дата окончания периода (YYYY-MM-DD)
        responsible_id: ID ответственного пользователя
        limit: Максимальное количество результатов (по умолчанию 50)
    
    Returns:
        dict: {
            'success': bool,
            'count': int,
            'activities': List[dict] - список email дел
        }
    """
    
    # Базовый фильтр: только email (TYPE_ID=4)
    # ЗАЧЕМ: Отфильтровать только email дела, исключив звонки, встречи
    filter_params = {'TYPE_ID': 4}
    
    # Фильтр по направлению
    # ЗАЧЕМ: Разделить входящие и исходящие письма
    # DIRECTION: 1 = входящее, 2 = исходящее
    if direction == "incoming":
        filter_params['DIRECTION'] = 1
    elif direction == "outgoing":
        filter_params['DIRECTION'] = 2
    
    # Фильтр по датам
    # ЗАЧЕМ: Получить email за определенный период
    if date_from:
        filter_params['>START_TIME'] = date_from
    if date_to:
        filter_params['<START_TIME'] = date_to
    
    # Фильтр по ответственному
    # ЗАЧЕМ: Получить email конкретного менеджера
    if responsible_id:
        filter_params['RESPONSIBLE_ID'] = responsible_id
    
    try:
        # Пагинация для получения всех email дел
        # ЗАЧЕМ: Bitrix24 возвращает максимум 50 элементов за запрос
        all_activities = []
        start = 0
        batch_size = 50
        
        while True:
            # Запрос к Битрикс24 API
            result = await b24.call('crm.activity.list', {
                'filter': filter_params,
                'select': [
                    'ID', 'SUBJECT', 'DESCRIPTION', 'DIRECTION',
                    'START_TIME', 'END_TIME', 'RESPONSIBLE_ID',
                    'COMMUNICATIONS', 'FILES', 'OWNER_TYPE_ID', 'OWNER_ID'
                ],
                'order': {'START_TIME': 'DESC'},
                'start': start
            })
            
            # Парсим результат
            if isinstance(result, list):
                activities = result
            elif isinstance(result, dict):
                activities = result.get('result', [])
            else:
                activities = []
            
            # Если элементов нет - выходим
            if not activities:
                break
            
            # Проверяем не превысим ли лимит
            remaining = limit - len(all_activities)
            if remaining <= 0:
                break
            
            # Добавляем только нужное количество элементов
            if len(activities) > remaining:
                all_activities.extend(activities[:remaining])
                break
            else:
                all_activities.extend(activities)
            
            # Если получили меньше batch_size - это последняя порция
            if len(activities) < batch_size:
                break
            
            # Переходим к следующей порции
            start += batch_size
        
        return {
            'success': True,
            'count': len(all_activities),
            'activities': all_activities
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'count': 0,
            'activities': []
        }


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
    
    Args:
        query: Текст для поиска в теме и описании
        sender_email: Email адрес отправителя
        subject_contains: Подстрока в теме письма
        owner_type: Тип связанной сущности (contact/deal/lead/company)
        owner_id: ID связанной сущности
        limit: Максимальное количество результатов
    
    Returns:
        dict: Найденные email дела
    """
    
    # Базовый фильтр: только email
    filter_params = {'TYPE_ID': 4}
    
    # Поиск по теме
    # ЗАЧЕМ: Найти письма с определенными ключевыми словами
    if query or subject_contains:
        filter_params['%SUBJECT'] = query or subject_contains
    
    # Фильтр по типу владельца (связанной сущности CRM)
    # ЗАЧЕМ: Найти все письма по конкретной сделке/контакту/лиду
    owner_type_map = {
        'lead': 1,
        'deal': 2,
        'contact': 3,
        'company': 4
    }
    if owner_type and owner_type in owner_type_map:
        filter_params['OWNER_TYPE_ID'] = owner_type_map[owner_type]
    
    if owner_id:
        filter_params['OWNER_ID'] = owner_id
    
    try:
        # Запрос к Битрикс24
        result = await b24.call('crm.activity.list', {
            'filter': filter_params,
            'select': [
                'ID', 'SUBJECT', 'DESCRIPTION', 'DIRECTION',
                'START_TIME', 'COMMUNICATIONS', 'FILES',
                'OWNER_TYPE_ID', 'OWNER_ID'
            ],
            'order': {'START_TIME': 'DESC'},
            'start': 0
        })
        
        activities = result.get('result', [])
        
        # Дополнительная фильтрация по email отправителя
        # ЗАЧЕМ: Битрикс24 API не поддерживает фильтр по COMMUNICATIONS напрямую
        if sender_email:
            activities = [
                a for a in activities
                if any(
                    sender_email.lower() in str(c.get('VALUE', '')).lower()
                    for c in a.get('COMMUNICATIONS', [])
                )
            ]
        
        return {
            'success': True,
            'query': query or subject_contains or sender_email,
            'count': len(activities[:limit]),
            'activities': activities[:limit]
        }
        
    except Exception as e:
        return {
            'success': False,
            'query': query,
            'error': str(e),
            'count': 0,
            'activities': []
        }
