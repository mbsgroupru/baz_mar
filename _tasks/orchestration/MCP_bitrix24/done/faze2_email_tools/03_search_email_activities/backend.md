# Backend: search_email_activities()

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Добавить функцию для поиска email дел по различным критериям.

---

## 📁 ФАЙЛЫ ДЛЯ ИЗМЕНЕНИЯ

⚠️ **ДОБАВЬ В СУЩЕСТВУЮЩИЙ ФАЙЛ:**

### 1. `bitrix24-mcp/src/tools/email_tools.py`

**Добавить функцию после `get_email_attachments()`:**

```python
async def search_email_activities(
    subject_contains: str = None,  # Подстрока в теме
    owner_type: str = None,        # lead | deal | contact | company
    owner_id: int = None,          # ID связанной сущности
    direction: str = "all",        # incoming | outgoing | all
    limit: int = 50
) -> dict:
    """
    Поиск email дел по различным критериям
    ЗАЧЕМ: Найти конкретные email для анализа или связать с сущностями CRM
    
    Args:
        subject_contains: Подстрока в теме письма
        owner_type: Тип связанной сущности (lead/deal/contact/company)
        owner_id: ID связанной сущности
        direction: Направление email (incoming/outgoing/all)
        limit: Максимальное количество результатов
    
    Returns:
        dict: {success: bool, count: int, activities: list}
    """
    
    # Базовые параметры: только email (TYPE_ID=4)
    params = {
        'filter[TYPE_ID]': 4,
        'select[]': ['ID', 'SUBJECT', 'DESCRIPTION', 'DIRECTION',
                     'START_TIME', 'OWNER_TYPE_ID', 'OWNER_ID', 'FILES'],
        'order[ID]': 'DESC'
    }
    
    # Поиск по теме
    # ЗАЧЕМ: Найти email с определённой темой (например, "заказ", "счёт")
    if subject_contains:
        params['filter[%SUBJECT]'] = subject_contains
    
    # Фильтр по типу владельца
    # ЗАЧЕМ: Получить email, привязанные к определённому типу сущности
    owner_type_map = {
        'lead': 1,
        'deal': 2,
        'contact': 3,
        'company': 4
    }
    if owner_type and owner_type in owner_type_map:
        params['filter[OWNER_TYPE_ID]'] = owner_type_map[owner_type]
    
    # Фильтр по ID владельца
    # ЗАЧЕМ: Получить email конкретной сделки/контакта/компании
    if owner_id:
        params['filter[OWNER_ID]'] = owner_id
    
    # Фильтр по направлению
    if direction == "incoming":
        params['filter[DIRECTION]'] = 1
    elif direction == "outgoing":
        params['filter[DIRECTION]'] = 2
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{WEBHOOK_URL}crm.activity.list", params=params) as resp:
                data = await resp.json()
                
                activities = data.get('result', [])[:limit]
                
                return {
                    'success': True,
                    'query': subject_contains,
                    'owner_type': owner_type,
                    'owner_id': owner_id,
                    'count': len(activities),
                    'activities': activities
                }
                
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'count': 0,
            'activities': []
        }
```

---

## 🧪 Проверка

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

python -c "
import asyncio
from src.tools.email_tools import search_email_activities

async def test():
    # Тест 1: Поиск по теме
    result = await search_email_activities(subject_contains='счёт', limit=5)
    print(f'По теме \"счёт\": {result[\"count\"]} найдено')
    
    # Тест 2: Email компаний
    result = await search_email_activities(owner_type='company', limit=5)
    print(f'Email компаний: {result[\"count\"]} найдено')
    
    # Тест 3: Входящие с темой
    result = await search_email_activities(subject_contains='заказ', direction='incoming', limit=5)
    print(f'Входящие \"заказ\": {result[\"count\"]} найдено')

asyncio.run(test())
"
```

---

## ✅ Критерии приёмки

- [ ] Функция `search_email_activities()` добавлена
- [ ] Поиск по теме работает
- [ ] Фильтрация по owner_type работает
- [ ] Фильтрация по owner_id работает
- [ ] Код прокомментирован на русском
