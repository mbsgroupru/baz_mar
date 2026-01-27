"""
Инструменты для работы со связанными сущностями CRM
ЗАЧЕМ: Получение информации о лидах, сделках, контактах, компаниях
Затрагивает: crm.lead.get, crm.deal.get, crm.contact.get, crm.company.get API
"""

from typing import Dict, Any
from .bitrix_client import b24


async def get_email_owner_info(
    owner_type_id: int,
    owner_id: int
) -> Dict[str, Any]:
    """
    Получить информацию о связанной сущности CRM
    ЗАЧЕМ: Понять к какой сделке/лиду/контакту привязан email и в какой стадии
    
    Args:
        owner_type_id: Тип сущности (1=лид, 2=сделка, 3=контакт, 4=компания)
        owner_id: ID сущности
    
    Returns:
        dict: Информация о сущности
    """
    
    # Маппинг типов на API методы
    # ЗАЧЕМ: Каждый тип сущности имеет свой API метод в Битрикс24
    owner_types = {
        1: {'name': 'lead', 'method': 'crm.lead.get', 'title_field': 'TITLE'},
        2: {'name': 'deal', 'method': 'crm.deal.get', 'title_field': 'TITLE'},
        3: {'name': 'contact', 'method': 'crm.contact.get', 'title_field': 'NAME'},
        4: {'name': 'company', 'method': 'crm.company.get', 'title_field': 'TITLE'}
    }
    
    if owner_type_id not in owner_types:
        return {
            'success': False,
            'error': f'Неизвестный тип сущности: {owner_type_id}'
        }
    
    type_info = owner_types[owner_type_id]
    
    try:
        # Получить сущность из CRM
        # ЗАЧЕМ: Извлечь детальную информацию о сделке/контакте/лиде
        result = await b24.call(type_info['method'], {'id': owner_id})
        entity = result.get('result', {})
        
        # Базовая информация
        owner_info = {
            'type': type_info['name'],
            'type_id': owner_type_id,
            'id': owner_id,
            'title': entity.get(type_info['title_field'], ''),
        }
        
        # Для лидов и сделок — добавить стадию
        # ЗАЧЕМ: Понять на какой стадии воронки находится сущность
        if owner_type_id in [1, 2]:
            stage_id = entity.get('STAGE_ID', '')
            owner_info['stage_id'] = stage_id
            
            if owner_type_id == 1:  # Лид
                owner_info['status_id'] = entity.get('STATUS_ID', '')
            elif owner_type_id == 2:  # Сделка
                owner_info['category_id'] = entity.get('CATEGORY_ID', 0)
        
        # Для контактов — добавить полное имя
        # ЗАЧЕМ: Удобное отображение имени контакта
        if owner_type_id == 3:
            owner_info['first_name'] = entity.get('NAME', '')
            owner_info['last_name'] = entity.get('LAST_NAME', '')
            owner_info['full_name'] = f"{entity.get('NAME', '')} {entity.get('LAST_NAME', '')}".strip()
        
        return {
            'success': True,
            'owner': owner_info
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


async def enrich_email_with_owner(email: Dict[str, Any]) -> Dict[str, Any]:
    """
    Обогатить email информацией о связанной сущности
    ЗАЧЕМ: Добавить к email данные о сделке/лиде/контакте для контекста ИИ
    
    Args:
        email: Словарь с данными email дела
    
    Returns:
        dict: Email с добавленным полем owner_info
    """
    owner_type_id = email.get('OWNER_TYPE_ID')
    owner_id = email.get('OWNER_ID')
    
    if owner_type_id and owner_id:
        owner_info = await get_email_owner_info(
            owner_type_id=int(owner_type_id),
            owner_id=int(owner_id)
        )
        if owner_info['success']:
            email['owner_info'] = owner_info['owner']
    
    return email
