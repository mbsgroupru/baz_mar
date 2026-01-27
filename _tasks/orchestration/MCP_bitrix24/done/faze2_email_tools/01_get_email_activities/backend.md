# Backend: get_email_activities()

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Создать функцию для получения email дел из Битрикс24 с фильтрацией.

---

## 📁 ФАЙЛЫ ДЛЯ СОЗДАНИЯ

⚠️ **СОЗДАЙ ЭТОТ ФАЙЛ:**

### 1. `bitrix24-mcp/src/tools/email_tools.py` (~100 строк)

```python
"""
Инструменты для работы с email делами Битрикс24
ЗАЧЕМ: Получение и фильтрация email для анализа ИИ агентами
Затрагивает: Битрикс24 API crm.activity.list
"""

import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

# URL вебхука Битрикс24
WEBHOOK_URL = os.getenv('BITRIX24_WEBHOOK_URL')


async def get_email_activities(
    direction: str = "all",       # incoming | outgoing | all
    date_from: str = None,        # YYYY-MM-DD
    date_to: str = None,          # YYYY-MM-DD
    responsible_id: int = None,   # ID ответственного
    limit: int = 50               # Макс. количество
) -> dict:
    """
    Получить email дела из Битрикс24 с фильтрацией
    ЗАЧЕМ: Основной инструмент для получения входящих email для анализа ИИ
    
    Args:
        direction: Направление email (incoming/outgoing/all)
        date_from: Дата начала периода (YYYY-MM-DD)
        date_to: Дата окончания периода (YYYY-MM-DD)
        responsible_id: ID ответственного пользователя
        limit: Максимальное количество результатов
    
    Returns:
        dict: {success: bool, count: int, total: int, activities: list}
    """
    
    # Базовые параметры запроса
    # ЗАЧЕМ: TYPE_ID=4 фильтрует только email (не звонки, не задачи)
    params = {
        'filter[TYPE_ID]': 4,
        'select[]': ['ID', 'SUBJECT', 'DESCRIPTION', 'DIRECTION', 
                     'START_TIME', 'END_TIME', 'RESPONSIBLE_ID',
                     'OWNER_TYPE_ID', 'OWNER_ID', 'FILES'],
        'order[ID]': 'DESC'
    }
    
    # Фильтр по направлению
    # ЗАЧЕМ: DIRECTION=1 входящие, DIRECTION=2 исходящие
    if direction == "incoming":
        params['filter[DIRECTION]'] = 1
    elif direction == "outgoing":
        params['filter[DIRECTION]'] = 2
    
    # Фильтр по датам
    # ЗАЧЕМ: Ограничить выборку по периоду
    if date_from:
        params['filter[>START_TIME]'] = date_from
    if date_to:
        params['filter[<START_TIME]'] = date_to
    
    # Фильтр по ответственному
    # ЗАЧЕМ: Получить email конкретного менеджера
    if responsible_id:
        params['filter[RESPONSIBLE_ID]'] = responsible_id
    
    try:
        # Выполняем запрос к Битрикс24 API
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{WEBHOOK_URL}crm.activity.list", params=params) as resp:
                data = await resp.json()
                
                activities = data.get('result', [])[:limit]
                total = data.get('total', len(activities))
                
                return {
                    'success': True,
                    'count': len(activities),
                    'total': total,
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
from src.tools.email_tools import get_email_activities

async def test():
    # Тест 1: Все email
    result = await get_email_activities(limit=5)
    print(f'Все email: {result[\"count\"]} (всего: {result[\"total\"]})')
    
    # Тест 2: Только входящие
    result = await get_email_activities(direction='incoming', limit=5)
    print(f'Входящие: {result[\"count\"]}')
    
    # Тест 3: Только исходящие
    result = await get_email_activities(direction='outgoing', limit=5)
    print(f'Исходящие: {result[\"count\"]}')

asyncio.run(test())
"
```

**Ожидаемый результат:**
```
Все email: 5 (всего: 987312)
Входящие: 5
Исходящие: 5
```

---

## ✅ Критерии приёмки

- [ ] Файл `src/tools/email_tools.py` создан
- [ ] Функция `get_email_activities()` работает
- [ ] Фильтрация по direction работает
- [ ] Фильтрация по датам работает
- [ ] Код прокомментирован на русском
