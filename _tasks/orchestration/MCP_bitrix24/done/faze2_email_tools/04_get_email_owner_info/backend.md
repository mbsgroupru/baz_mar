# Backend: get_email_owner_info()

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Добавить функцию для получения информации о связанной сущности CRM.

---

## 📁 ФАЙЛЫ ДЛЯ ИЗМЕНЕНИЯ

⚠️ **ДОБАВЬ В СУЩЕСТВУЮЩИЙ ФАЙЛ:**

### 1. `bitrix24-mcp/src/tools/email_tools.py`

**Добавить функцию после `search_email_activities()`:**

```python
async def get_email_owner_info(
    owner_type_id: int,  # 1=лид, 2=сделка, 3=контакт, 4=компания
    owner_id: int
) -> dict:
    """
    Получить информацию о связанной сущности CRM
    ЗАЧЕМ: Понять к какой сделке/лиду/контакту привязан email и в какой она стадии
    
    Args:
        owner_type_id: Тип сущности (1=лид, 2=сделка, 3=контакт, 4=компания)
        owner_id: ID сущности
    
    Returns:
        dict: {success: bool, owner: {type, type_id, id, title, stage_id, ...}}
    """
    
    # Маппинг типов на API методы
    # ЗАЧЕМ: Каждый тип сущности имеет свой метод API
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
        async with aiohttp.ClientSession() as session:
            # Получить сущность по ID
            params = {'id': owner_id}
            async with session.get(f"{WEBHOOK_URL}{type_info['method']}", params=params) as resp:
                data = await resp.json()
                entity = data.get('result', {})
            
            # Базовая информация
            # ЗАЧЕМ: Унифицированный формат для всех типов сущностей
            owner_info = {
                'type': type_info['name'],
                'type_id': owner_type_id,
                'id': owner_id,
                'title': entity.get(type_info['title_field'], ''),
            }
            
            # Для лидов — добавить статус
            # ЗАЧЕМ: Понять на какой стадии находится лид
            if owner_type_id == 1:
                owner_info['status_id'] = entity.get('STATUS_ID', '')
                owner_info['status_semantic_id'] = entity.get('STATUS_SEMANTIC_ID', '')
            
            # Для сделок — добавить стадию и воронку
            # ЗАЧЕМ: Понять на какой стадии находится сделка
            if owner_type_id == 2:
                owner_info['stage_id'] = entity.get('STAGE_ID', '')
                owner_info['category_id'] = entity.get('CATEGORY_ID', 0)
            
            # Для контактов — добавить ФИО
            # ЗАЧЕМ: Получить полное имя контакта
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


async def enrich_email_with_owner(email: dict) -> dict:
    """
    Обогатить email информацией о связанной сущности
    ЗАЧЕМ: Добавить к email данные о сделке/лиде/контакте для полного контекста
    
    Args:
        email: Словарь с данными email (должен содержать OWNER_TYPE_ID и OWNER_ID)
    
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
```

---

## 🧪 Проверка

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

python -c "
import asyncio
from src.tools.email_tools import get_email_activities, get_email_owner_info, enrich_email_with_owner

async def test():
    # Получить email
    emails = await get_email_activities(limit=3)
    
    for email in emails['activities']:
        owner_type_id = int(email.get('OWNER_TYPE_ID', 0))
        owner_id = int(email.get('OWNER_ID', 0))
        
        if owner_type_id and owner_id:
            # Получить информацию о владельце
            owner = await get_email_owner_info(owner_type_id, owner_id)
            if owner['success']:
                print(f'Email: {email[\"SUBJECT\"][:30]}...')
                print(f'  → {owner[\"owner\"][\"type\"]}: {owner[\"owner\"][\"title\"]}')
                if 'stage_id' in owner['owner']:
                    print(f'  → Стадия: {owner[\"owner\"][\"stage_id\"]}')
                print()

asyncio.run(test())
"
```

---

## ✅ Критерии приёмки

- [ ] Функция `get_email_owner_info()` добавлена
- [ ] Функция `enrich_email_with_owner()` добавлена
- [ ] Получение лида работает (owner_type_id=1)
- [ ] Получение сделки работает (owner_type_id=2)
- [ ] Получение контакта работает (owner_type_id=3)
- [ ] Получение компании работает (owner_type_id=4)
- [ ] Код прокомментирован на русском
