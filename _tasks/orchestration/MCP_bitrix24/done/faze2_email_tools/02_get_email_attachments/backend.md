# Backend: get_email_attachments()

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Добавить функцию для получения вложений email дела.

---

## 📁 ФАЙЛЫ ДЛЯ ИЗМЕНЕНИЯ

⚠️ **ДОБАВЬ В СУЩЕСТВУЮЩИЙ ФАЙЛ:**

### 1. `bitrix24-mcp/src/tools/email_tools.py`

**Добавить функцию после `get_email_activities()`:**

```python
async def get_email_attachments(
    activity_id: int
) -> dict:
    """
    Получить вложения для email дела
    ЗАЧЕМ: Извлечение файлов из email для анализа ИИ (PDF, DOCX, изображения)
    
    Args:
        activity_id: ID email дела
    
    Returns:
        dict: {success: bool, activity_id: int, count: int, attachments: list}
    """
    
    try:
        async with aiohttp.ClientSession() as session:
            # Шаг 1: Получить информацию о деле
            # ЗАЧЕМ: Получить список файлов, привязанных к email
            params = {'id': activity_id}
            async with session.get(f"{WEBHOOK_URL}crm.activity.get", params=params) as resp:
                data = await resp.json()
                activity = data.get('result', {})
            
            # Шаг 2: Извлечь информацию о файлах
            # ЗАЧЕМ: FILES содержит массив вложений email
            files = activity.get('FILES', [])
            
            attachments = []
            for file_info in files:
                attachment = {
                    'id': file_info.get('id'),
                    'name': file_info.get('name', 'unknown'),
                    'size': file_info.get('size', 0),
                    'type': file_info.get('type', 'unknown'),
                    'download_url': file_info.get('downloadUrl', '')
                }
                attachments.append(attachment)
            
            return {
                'success': True,
                'activity_id': activity_id,
                'count': len(attachments),
                'attachments': attachments
            }
            
    except Exception as e:
        return {
            'success': False,
            'activity_id': activity_id,
            'error': str(e),
            'count': 0,
            'attachments': []
        }
```

---

## 🧪 Проверка

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

python -c "
import asyncio
from src.tools.email_tools import get_email_activities, get_email_attachments

async def test():
    # Получить первый email
    emails = await get_email_activities(limit=1)
    if emails['count'] > 0:
        activity_id = int(emails['activities'][0]['ID'])
        print(f'Email ID: {activity_id}')
        
        # Получить вложения
        result = await get_email_attachments(activity_id)
        print(f'Вложений: {result[\"count\"]}')
        for att in result['attachments']:
            print(f'  - {att[\"name\"]} ({att[\"size\"]} bytes)')
    else:
        print('Email не найдены')

asyncio.run(test())
"
```

---

## ✅ Критерии приёмки

- [ ] Функция `get_email_attachments()` добавлена в email_tools.py
- [ ] Получение вложений по activity_id работает
- [ ] Возвращает метаданные файлов (id, name, size, type)
- [ ] Код прокомментирован на русском
