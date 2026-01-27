# Bitrix24 MCP Server - Email Tools

**ЗАЧЕМ:** MCP сервер для работы с email делами в Битрикс24 через REST API  
**Затрагивает:** Битрикс24 CRM, email дела, вложения, связанные сущности

---

## 🎯 Возможности

### 4 основных инструмента:

1. **get_email_activities()** - Получение email с фильтрацией
   - По направлению (входящие/исходящие)
   - По датам
   - По ответственному

2. **get_email_attachments()** - Извлечение вложений
   - Метаданные файлов
   - Опционально: содержимое в base64

3. **search_email_activities()** - Поиск email
   - По теме/содержанию
   - По отправителю
   - По связанной сущности CRM

4. **get_email_owner_info()** - Информация о связанной сущности
   - Лиды, сделки, контакты, компании
   - Стадии воронки
   - Детальные данные

---

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
cd bitrix24-mcp
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

### 2. Настройка .env

```bash
cp .env.example .env
```

Отредактировать `.env`:
```env
BITRIX24_WEBHOOK_URL=https://your-domain.bitrix24.com/rest/USER_ID/WEBHOOK_CODE/
```

**Как получить вебхук:**
1. Битрикс24 → Приложения → Вебхуки
2. "Добавить входящий вебхук"
3. Выбрать права: `crm`, `disk`, `activity`
4. Скопировать URL

### 3. Запуск тестов

```bash
# Все тесты
pytest tests/test_email_tools.py -v

# Конкретный тест
pytest tests/test_email_tools.py::test_get_email_activities_incoming -v

# С выводом print
pytest tests/test_email_tools.py -v -s
```

---

## 📊 Примеры использования

### Получить входящие email за сегодня

```python
from src.tools.email_tools import get_email_activities

result = await get_email_activities(
    direction="incoming",
    date_from="2025-12-08",
    limit=10
)

print(f"Найдено: {result['count']} email")
for email in result['activities']:
    print(f"  - {email['SUBJECT']}")
```

### Получить вложения

```python
from src.tools.email_tools import get_email_attachments

result = await get_email_attachments(
    activity_id=1634362,
    download_content=True
)

print(f"Вложений: {result['count']}")
for file in result['attachments']:
    print(f"  - {file['name']} ({file['size']} bytes)")
```

### Поиск email по сделке

```python
from src.tools.email_tools import search_email_activities

result = await search_email_activities(
    owner_type="deal",
    owner_id=180986,
    limit=5
)

print(f"Email по сделке: {result['count']}")
```

### Обогатить email данными о сделке

```python
from src.tools.email_tools import enrich_email_with_owner

email = {'OWNER_TYPE_ID': '2', 'OWNER_ID': '180986', ...}
enriched = await enrich_email_with_owner(email)

print(f"Сделка: {enriched['owner_info']['title']}")
print(f"Стадия: {enriched['owner_info']['stage_id']}")
```

---

## 🧪 Тесты

**9 unit тестов:**

| # | Тест | Описание |
|---|------|----------|
| 1 | test_get_email_activities_incoming | Входящие email |
| 2 | test_get_email_activities_outgoing | Исходящие email |
| 3 | test_get_email_activities_with_date_filter | Фильтр по датам |
| 4 | test_get_email_attachments | Получение вложений |
| 5 | test_get_email_attachments_with_content | Вложения с содержимым |
| 6 | test_search_email_activities_by_subject | Поиск по теме |
| 7 | test_search_email_activities_by_owner | Поиск по сущности |
| 8 | test_get_email_owner_info_deal | Информация о сделке |
| 9 | test_get_email_owner_info_contact | Информация о контакте |
| 10 | test_enrich_email_with_owner | Обогащение данными |

---

## 📁 Структура проекта

```
bitrix24-mcp/
├── src/
│   ├── tools/
│   │   └── email_tools.py       # 4 MCP инструмента
│   └── utils/
│       └── __init__.py
├── tests/
│   └── test_email_tools.py      # 10 unit тестов
├── logs/                        # Логи (создается автоматически)
├── .env                         # Секреты (не в git)
├── .env.example                 # Шаблон конфигурации
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🔧 API Reference

### get_email_activities()

```python
async def get_email_activities(
    direction: str = "incoming",      # incoming | outgoing | all
    date_from: str = None,            # YYYY-MM-DD
    date_to: str = None,              # YYYY-MM-DD
    responsible_id: int = None,       # ID пользователя
    limit: int = 50                   # Макс. количество
) -> dict
```

**Возвращает:**
```json
{
  "success": true,
  "count": 5,
  "activities": [
    {
      "ID": "1634362",
      "SUBJECT": "Заказ шлифовальных кругов",
      "DESCRIPTION": "Текст письма...",
      "DIRECTION": "1",
      "START_TIME": "2025-12-08T10:30:00+03:00",
      "COMMUNICATIONS": [...],
      "FILES": [...],
      "OWNER_TYPE_ID": "2",
      "OWNER_ID": "180986"
    }
  ]
}
```

### get_email_attachments()

```python
async def get_email_attachments(
    activity_id: int,                 # ID email дела
    download_content: bool = False    # Скачать содержимое
) -> dict
```

### search_email_activities()

```python
async def search_email_activities(
    query: str = None,                # Поиск в теме/описании
    sender_email: str = None,         # Email отправителя
    subject_contains: str = None,     # Подстрока в теме
    owner_type: str = None,           # contact | deal | lead | company
    owner_id: int = None,             # ID сущности
    limit: int = 50
) -> dict
```

### get_email_owner_info()

```python
async def get_email_owner_info(
    owner_type_id: int,               # 1=лид, 2=сделка, 3=контакт, 4=компания
    owner_id: int                     # ID сущности
) -> dict
```

---

## ✅ Статус ФАЗЫ 0

**ФАЗА 0: MCP инструменты** - ✅ **ЗАВЕРШЕНА**

| Компонент | Статус |
|-----------|--------|
| Структура проекта | ✅ |
| requirements.txt | ✅ |
| .env.example | ✅ |
| get_email_activities() | ✅ |
| get_email_attachments() | ✅ |
| search_email_activities() | ✅ |
| get_email_owner_info() | ✅ |
| enrich_email_with_owner() | ✅ |
| Unit тесты (10 тестов) | ✅ |

---

## 🔗 Следующие шаги

**ФАЗА 3:** Интеграция с MVP
- Создать EmailProcessor
- Реализовать AI Agent Mock
- Интеграционные тесты
- Настроить логирование

---

## 📚 Документация

- [MVP Архитектура](../_docs/MAR/MVP_АРХИТЕКТУРА_v2.md)
- [План интеграции MCP](../_docs/MCP/ПЛАН_ИНТЕГРАЦИИ_BITRIX24_MCP.md)
- [Битрикс24 REST API](../_docs/MCP/БИТРИКС24_REST_API_ДОКУМЕНТАЦИЯ.md)

---

## 🐛 Troubleshooting

### Ошибка: "BITRIX24_WEBHOOK_URL не найден"
**Решение:** Создать файл `.env` и добавить вебхук URL

### Ошибка: "Ошибка авторизации"
**Решение:** Проверить URL вебхука и права доступа (crm, disk, activity)

### Тесты падают: "Нет email для тестирования"
**Решение:** Убедиться что в Битрикс24 есть email дела (TYPE_ID=4)

---

## 📄 Лицензия

MIT
