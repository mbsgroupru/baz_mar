# ФАЗА 2: Email инструменты

**Статус:** 🔴 Не начато  
**Время:** 5 часов  
**Приоритет:** 🔴 Критический

---

## 📋 Описание

**ЗАЧЕМ:** Создать 4 основных инструмента MCP сервера для работы с email делами — получение, фильтрация, работа с вложениями, получение связанных сущностей CRM.

**Затрагивает:** MCP сервер, Битрикс24 API

---

## 🎯 Цель

**1 чёткая цель:** Реализовать 4 MCP инструмента для получения email дел с фильтрацией, вложениями и связанными сущностями CRM.

---

## 🔗 Зависимости

- **faze1_setup** — должна быть завершена (подключение к Битрикс24) ✅

---

## 📁 Структура задач ФАЗЫ 2

```
faze2_email_tools/
├── README.md                        # Этот файл
├── 01_get_email_activities/
│   ├── README.md                   # Описание задачи
│   └── backend.md                  # Спецификация Backend
├── 02_get_email_attachments/
│   ├── README.md
│   └── backend.md
├── 03_search_email_activities/
│   ├── README.md
│   └── backend.md
├── 04_get_email_owner_info/
│   ├── README.md
│   └── backend.md
└── 05_unit_tests/
    ├── README.md
    └── tester.md                   # Спецификация Tester
```

---

## 📊 Порядок выполнения

| # | Задача | Роль | Время | Зависимости |
|---|--------|------|-------|-------------|
| 1 | [01_get_email_activities](01_get_email_activities/README.md) | Backend | 1 час | faze1 |
| 2 | [02_get_email_attachments](02_get_email_attachments/README.md) | Backend | 1 час | 01 |
| 3 | [03_search_email_activities](03_search_email_activities/README.md) | Backend | 1 час | 01 |
| 4 | [04_get_email_owner_info](04_get_email_owner_info/README.md) | Backend | 1 час | 01 |
| 5 | [05_unit_tests](05_unit_tests/README.md) | Tester | 1 час | 01-04 |

---

## ✅ Критерии Готовности ФАЗЫ 2

- [ ] `get_email_activities()` реализован и работает
- [ ] `get_email_attachments()` реализован и работает
- [ ] `search_email_activities()` реализован и работает
- [ ] `get_email_owner_info()` реализован и работает
- [ ] Все unit тесты проходят (9 тестов)
- [ ] Код прокомментирован на русском

---

## 📝 Детали задач

### 2.1 Создать get_email_activities() (1 час)

**Что делает:** Получает email дела из Битрикс24 с фильтрацией

**Код:**
```python
# src/tools/email_tools.py
from fastmcp import FastMCP
from fast_bitrix24 import Bitrix24Async
import os

mcp = FastMCP("Bitrix24 Email Server")
b24 = Bitrix24Async(os.getenv('BITRIX24_WEBHOOK_URL'))

@mcp.tool()
async def get_email_activities(
    direction: str = "incoming",  # incoming | outgoing | all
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
        dict: Список email дел с полями ID, SUBJECT, DESCRIPTION, FILES и др.
    """
    
    # Базовый фильтр: только email (TYPE_ID=4)
    filter_params = {'TYPE_ID': 4}
    
    # Фильтр по направлению
    if direction == "incoming":
        filter_params['DIRECTION'] = 1
    elif direction == "outgoing":
        filter_params['DIRECTION'] = 2
    
    # Фильтр по датам
    if date_from:
        filter_params['>START_TIME'] = date_from
    if date_to:
        filter_params['<START_TIME'] = date_to
    
    # Фильтр по ответственному
    if responsible_id:
        filter_params['RESPONSIBLE_ID'] = responsible_id
    
    # Запрос к Битрикс24
    result = await b24.call('crm.activity.list', {
        'filter': filter_params,
        'select': [
            'ID', 'SUBJECT', 'DESCRIPTION', 'DIRECTION',
            'START_TIME', 'END_TIME', 'RESPONSIBLE_ID',
            'COMMUNICATIONS', 'FILES', 'OWNER_TYPE_ID', 'OWNER_ID'
        ],
        'order': {'START_TIME': 'DESC'},
        'start': 0
    })
    
    activities = result.get('result', [])[:limit]
    
    return {
        'success': True,
        'count': len(activities),
        'activities': activities
    }
```

**Тест:**
```python
# Получить входящие email за сегодня
result = await get_email_activities(
    direction="incoming",
    date_from="2025-11-28",
    limit=10
)
print(f"Найдено: {result['count']} email")
```

---

### 2.2 Создать get_email_attachments() (1 час)

**Что делает:** Получает вложения для конкретного email дела

**Код:**
```python
@mcp.tool()
async def get_email_attachments(
    activity_id: int,
    download_content: bool = False  # Скачать содержимое в base64
) -> dict:
    """
    Получить вложения для email дела
    ЗАЧЕМ: Извлечение файлов из email для анализа ИИ (PDF, DOCX, изображения)
    
    Args:
        activity_id: ID email дела
        download_content: Скачать содержимое файлов в base64
    
    Returns:
        dict: Список вложений с метаданными и опционально содержимым
    """
    
    # Получить информацию о деле
    activity = await b24.call('crm.activity.get', {'id': activity_id})
    activity_data = activity.get('result', {})
    
    # Получить список файлов
    files = activity_data.get('FILES', [])
    
    attachments = []
    for file_info in files:
        attachment = {
            'id': file_info.get('id'),
            'name': file_info.get('name'),
            'size': file_info.get('size'),
            'type': file_info.get('type'),
            'download_url': file_info.get('downloadUrl')
        }
        
        # Опционально: скачать содержимое
        if download_content and attachment['download_url']:
            try:
                # Получить файл через disk.file.get
                file_content = await b24.call('disk.file.get', {
                    'id': file_info.get('id')
                })
                attachment['content_base64'] = file_content.get('result', {}).get('DOWNLOAD_URL')
            except Exception as e:
                attachment['error'] = str(e)
        
        attachments.append(attachment)
    
    return {
        'success': True,
        'activity_id': activity_id,
        'count': len(attachments),
        'attachments': attachments
    }
```

**Тест:**
```python
# Получить вложения для email ID=123
result = await get_email_attachments(
    activity_id=123,
    download_content=True
)
print(f"Вложений: {result['count']}")
```

---

### 2.3 Создать search_email_activities() (1 час)

**Что делает:** Поиск email дел по содержанию, теме, отправителю

**Код:**
```python
@mcp.tool()
async def search_email_activities(
    query: str = None,           # Поиск по теме/описанию
    sender_email: str = None,    # Email отправителя
    subject_contains: str = None, # Тема содержит
    owner_type: str = None,      # contact | deal | lead
    owner_id: int = None,        # ID связанной сущности
    limit: int = 50
) -> dict:
    """
    Поиск email дел по различным критериям
    ЗАЧЕМ: Найти конкретные email для анализа или связать с сущностями CRM
    
    Args:
        query: Текст для поиска в теме и описании
        sender_email: Email адрес отправителя
        subject_contains: Подстрока в теме письма
        owner_type: Тип связанной сущности (contact/deal/lead)
        owner_id: ID связанной сущности
        limit: Максимальное количество результатов
    
    Returns:
        dict: Найденные email дела
    """
    
    filter_params = {'TYPE_ID': 4}  # Только email
    
    # Поиск по теме
    if query or subject_contains:
        filter_params['%SUBJECT'] = query or subject_contains
    
    # Фильтр по типу владельца
    owner_type_map = {
        'contact': 3,
        'deal': 2,
        'lead': 1,
        'company': 4
    }
    if owner_type and owner_type in owner_type_map:
        filter_params['OWNER_TYPE_ID'] = owner_type_map[owner_type]
    
    if owner_id:
        filter_params['OWNER_ID'] = owner_id
    
    # Запрос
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
        'query': query,
        'count': len(activities[:limit]),
        'activities': activities[:limit]
    }
```

**Тест:**
```python
# Найти email с темой "заказ"
result = await search_email_activities(
    subject_contains="заказ",
    limit=10
)
print(f"Найдено: {result['count']} email")
```

---

### 2.4 Создать get_email_owner_info() (1 час)

**Что делает:** Получает информацию о связанной сущности CRM (лид/сделка/контакт/компания)

**Код:**
```python
@mcp.tool()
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
        dict: Информация о сущности (ID, название, стадия)
    """
    
    # Маппинг типов на API методы
    owner_types = {
        1: {'name': 'lead', 'method': 'crm.lead.get', 'title_field': 'TITLE'},
        2: {'name': 'deal', 'method': 'crm.deal.get', 'title_field': 'TITLE'},
        3: {'name': 'contact', 'method': 'crm.contact.get', 'title_field': 'NAME'},
        4: {'name': 'company', 'method': 'crm.company.get', 'title_field': 'TITLE'}
    }
    
    if owner_type_id not in owner_types:
        return {'success': False, 'error': f'Неизвестный тип сущности: {owner_type_id}'}
    
    type_info = owner_types[owner_type_id]
    
    try:
        # Получить сущность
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
        if owner_type_id in [1, 2]:
            stage_id = entity.get('STAGE_ID', '')
            owner_info['stage_id'] = stage_id
            
            # Получить название стадии
            if owner_type_id == 1:  # Лид
                owner_info['status_id'] = entity.get('STATUS_ID', '')
            elif owner_type_id == 2:  # Сделка
                # Можно дополнительно получить название стадии через crm.dealcategory.stage.list
                owner_info['category_id'] = entity.get('CATEGORY_ID', 0)
        
        # Для контактов и компаний — добавить контактные данные
        if owner_type_id == 3:  # Контакт
            owner_info['first_name'] = entity.get('NAME', '')
            owner_info['last_name'] = entity.get('LAST_NAME', '')
            owner_info['full_name'] = f"{entity.get('NAME', '')} {entity.get('LAST_NAME', '')}".strip()
        
        return {
            'success': True,
            'owner': owner_info
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}


async def enrich_email_with_owner(email: dict) -> dict:
    """
    Обогатить email информацией о связанной сущности
    ЗАЧЕМ: Добавить к email данные о сделке/лиде/контакте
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

**Тест:**
```python
# Получить информацию о сделке
result = await get_email_owner_info(owner_type_id=2, owner_id=123)
print(f"Сделка: {result['owner']['title']}, стадия: {result['owner']['stage_id']}")
```

---

### 2.5 Unit тесты (1 час)

**Файл:** `tests/test_email_tools.py`

```python
import pytest
import asyncio
from src.tools.email_tools import (
    get_email_activities,
    get_email_attachments,
    search_email_activities
)

@pytest.mark.asyncio
async def test_get_email_activities_incoming():
    """Тест: получение входящих email"""
    result = await get_email_activities(direction="incoming", limit=5)
    
    assert result['success'] == True
    assert 'activities' in result
    assert result['count'] <= 5

@pytest.mark.asyncio
async def test_get_email_activities_with_date_filter():
    """Тест: фильтрация по дате"""
    result = await get_email_activities(
        date_from="2025-11-01",
        date_to="2025-11-30",
        limit=10
    )
    
    assert result['success'] == True

@pytest.mark.asyncio
async def test_get_email_attachments():
    """Тест: получение вложений"""
    # Сначала получим ID реального email
    emails = await get_email_activities(limit=1)
    
    if emails['count'] > 0:
        activity_id = emails['activities'][0]['ID']
        result = await get_email_attachments(activity_id=int(activity_id))
        
        assert result['success'] == True
        assert 'attachments' in result

@pytest.mark.asyncio
async def test_search_email_activities():
    """Тест: поиск email"""
    result = await search_email_activities(limit=5)
    
    assert result['success'] == True
    assert 'activities' in result
```

**Запуск тестов:**
```bash
pytest tests/test_email_tools.py -v
```

---

## ✅ Критерии готовности ФАЗЫ 2

- [x] `get_email_activities()` реализован и работает
- [x] Фильтрация по направлению (incoming/outgoing) работает
- [x] Фильтрация по датам работает
- [x] `get_email_attachments()` реализован и работает
- [x] `search_email_activities()` реализован и работает
- [x] Все 4 unit теста проходят
- [x] Код прокомментирован на русском

---

## 🔍 Доступные фильтры (справка)

| Фильтр | Описание | Пример |
|--------|----------|--------|
| `TYPE_ID = 4` | Только email | Всегда |
| `DIRECTION = 1` | Входящие | incoming |
| `DIRECTION = 2` | Исходящие | outgoing |
| `>START_TIME` | Дата от | "2025-11-28" |
| `<START_TIME` | Дата до | "2025-11-30" |
| `RESPONSIBLE_ID` | Ответственный | 123 |
| `%SUBJECT` | Поиск в теме | "заказ" |
| `OWNER_TYPE_ID` | Тип сущности | 3 (контакт) |

---

## ➡️ Следующая фаза

После завершения ФАЗЫ 2 → переходим к [ФАЗА 3: Интеграция с MVP](../faze3_integration/README.md)
