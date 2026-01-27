# План интеграции Bitrix24 MCP сервера для работы с email делами

**Статус:** 🔴 Не начато  
**Время:** 3-5 дней  
**Приоритет:** 🔴 Критический

---

## 🎯 Цель

**1 чёткая цель:** Получать входящие email дела с вложениями из Битрикс24 для анализа ИИ агентами.

Создать собственный MCP сервер на базе kartochka/bitrix24-mcp, объединяющий:
- **Высокую производительность** Fast-Bitrix24 (Python)
- **Готовую логику** мониторинга email из gunnit/bitrix24-mcp-server
- **Поддержку Activities** для получения email дел с вложениями
- **Фильтрацию** по направлению, датам, ответственному, теме

---

## 🔌 Точка подключения к порталу

**Когда:** ФАЗА 1, задача 1.3  
**Как:** Создание входящего вебхука в Битрикс24 с правами crm, disk, activity  
**Подробнее:** [tasks/orchestration/MCP_bitrix24/faze1_setup/README.md](/tasks/orchestration/MCP_bitrix24/faze1_setup/README.md)

---

## 🔍 Фильтрация email (ФАЗА 2)

| Фильтр | Описание | Пример |
|--------|----------|--------|
| `TYPE_ID = 4` | Только email | Всегда |
| `DIRECTION = 1` | Входящие | incoming |
| `DIRECTION = 2` | Исходящие | outgoing |
| `>START_TIME` | Дата от | "2025-11-28" |
| `<START_TIME` | Дата до | "2025-11-30" |
| `RESPONSIBLE_ID` | Ответственный | 123 |
| `%SUBJECT` | Поиск в теме | "заказ" |

---

## � Связанные сущности CRM (ФАЗА 2)

**Важно:** Каждый email привязан к сущности CRM. Нужно получать информацию о ней.

### Типы сущностей (OWNER_TYPE_ID):

| OWNER_TYPE_ID | Сущность | API метод |
|---------------|----------|-----------|
| 1 | Лид (Lead) | `crm.lead.get` |
| 2 | Сделка (Deal) | `crm.deal.get` |
| 3 | Контакт (Contact) | `crm.contact.get` |
| 4 | Компания (Company) | `crm.company.get` |

### Что получаем из email:
- `OWNER_TYPE_ID` — тип сущности (1/2/3/4)
- `OWNER_ID` — ID сущности

### Что получаем из сущности:
- `ID` — идентификатор
- `TITLE` / `NAME` — название
- `STAGE_ID` — стадия (для лидов и сделок)
- `STATUS_ID` — статус

### Пример данных:
```json
{
  "email_id": 123,
  "subject": "Заказ №456",
  "owner": {
    "type": "deal",
    "type_id": 2,
    "id": 789,
    "title": "Сделка: Поставка оборудования",
    "stage_id": "C2:NEW",
    "stage_name": "Новая"
  }
}
```

---

## �📊 ФАЗЫ РЕАЛИЗАЦИИ

### 🔴 ФАЗА 1: Подготовка инфраструктуры (День 1)
**Статус:** 🔴 Не начато

| Задача | Время | Статус |
|--------|-------|--------|
| 1.1 Форк kartochka/bitrix24-mcp | 15 мин | ⏳ |
| 1.2 Установка зависимостей (fastmcp, fast-bitrix24) | 15 мин | ⏳ |
| 1.3 Создание вебхука в Битрикс24 | 30 мин | ⏳ |
| 1.4 Настройка .env с BITRIX24_WEBHOOK_URL | 10 мин | ⏳ |
| 1.5 Тест подключения к Битрикс24 | 30 мин | ⏳ |

**Критерии готовности ФАЗЫ 1:**
- [ ] Репозиторий склонирован и настроен
- [ ] Зависимости установлены
- [ ] Вебхук создан с правами: crm, disk, activity
- [ ] Тест подключения успешен

---

### 🔴 ФАЗА 2: Email инструменты (День 2)
**Статус:** 🔴 Не начато

| Задача | Время | Статус |
|--------|-------|--------|
| 2.1 Создать get_email_activities() | 1 час | ⏳ |
| 2.2 Создать get_email_attachments() | 1 час | ⏳ |
| 2.3 Создать search_email_activities() | 1 час | ⏳ |
| 2.4 Unit тесты для инструментов | 1 час | ⏳ |

**Критерии готовности ФАЗЫ 2:**
- [ ] 3 инструмента реализованы
- [ ] Получение email дел работает
- [ ] Получение вложений работает
- [ ] Поиск по email работает
- [ ] Тесты проходят

---

### 🔴 ФАЗА 3: Интеграция с MVP (День 3)
**Статус:** 🔴 Не начато

| Задача | Время | Статус |
|--------|-------|--------|
| 3.1 Подключить MCP к ИИ Агенту №1 | 2 часа | ⏳ |
| 3.2 Тест полной цепочки | 1 час | ⏳ |
| 3.3 Обработка ошибок и логирование | 1 час | ⏳ |

**Критерии готовности ФАЗЫ 3:**
- [ ] MCP сервер интегрирован с MVP архитектурой
- [ ] Цепочка: Битрикс24 → MCP → ИИ работает
- [ ] Ошибки обрабатываются корректно
- [ ] Логи записываются

---

### 🟡 ФАЗА 4: Оптимизация (День 4-5, опционально)
**Статус:** 🔴 Не начато

| Задача | Время | Статус |
|--------|-------|--------|
| 4.1 Оптимизация batch запросов | 2 часа | ⏳ |
| 4.2 Кэширование результатов | 2 часа | ⏳ |
| 4.3 Документация | 2 часа | ⏳ |
| 4.4 Комплексное тестирование | 2 часа | ⏳ |

**Критерии готовности ФАЗЫ 4:**
- [ ] Производительность оптимизирована
- [ ] Документация готова
- [ ] Все тесты проходят

---

## ⏰ Общая оценка времени

| Фаза | Время | Обязательно |
|------|-------|-------------|
| ФАЗА 1: Подготовка | 2 часа | ✅ Да |
| ФАЗА 2: Email инструменты | 4 часа | ✅ Да |
| ФАЗА 3: Интеграция | 4 часа | ✅ Да |
| ФАЗА 4: Оптимизация | 8 часов | 🟡 Опционально |
| **ИТОГО (минимум)** | **~2-3 дня** | |
| **ИТОГО (полный)** | **~5 дней** | |

---

## 🎯 Что и откуда берем:

### **Основа:** kartochka/bitrix24-mcp (Python)
✅ **Fast-Bitrix24** - тысячи элементов/секунду  
✅ **FastMCP** - современный Python MCP фреймворк  
✅ **Автоматическая пакетная обработка**  
✅ **Async поддержка**  

### **Добавляем из:** gunnit/bitrix24-mcp-server (TypeScript)  
✅ **`bitrix24_monitor_user_activities`** - логика мониторинга email  
✅ **Опыт работы с Activities** - переносим в Python  
✅ **Структура инструментов** - адаптируем под FastMCP  

---

## 🔧 Детальный план реализации

### День 1: Подготовка и форк
```bash
# 1. Форк репозитория
git clone https://github.com/kartochka/bitrix24-mcp.git
cd bitrix24-mcp

# 2. Установка зависимостей  
pip install fastmcp fast-bitrix24

# 3. Настройка вебхука Битрикс24
# Создать .env с BITRIX24_WEBHOOK_URL
```

### День 2: Добавление email инструментов
```python
# src/tools/email_tools.py
@mcp.tool()
async def get_email_activities(date_from: str = None, limit: int = 50):
    """Получить email дела из Битрикс24 с фильтрацией"""
    
@mcp.tool() 
async def get_email_attachments(activity_id: int):
    """Получить вложения для конкретного email дела"""
    
@mcp.tool()
async def search_email_activities(query: str, filters: dict = {}):
    """Поиск email дел по содержанию, теме, отправителю"""
```

### День 3: Тестирование и интеграция
```bash
# 1. Тест подключения к Битрикс24
python test_connection.py

# 2. Тест получения email с вложениями
python test_email_activities.py

# 3. Интеграция с MVP архитектурой
# Bitrix24 → MCP Server → ИИ Агенты → Классификация
```

## 🛠️ План расширения функциональности

### Этап 1: Форк и базовая настройка (День 1)
```bash
git clone https://github.com/kartochka/bitrix24-mcp.git
cd bitrix24-mcp
npm install  # или pip install для Python
cp .env.example .env
# Настроить BITRIX24_WEBHOOK_URL
```

### Этап 2: Добавление новых инструментов

#### 2.1 Получение email дел
```typescript
// src/tools/index.ts
export const bitrix24_get_email_activities: Tool = {
  name: 'bitrix24_get_email_activities',
  description: 'Get email activities with filtering options',
  inputSchema: {
    type: 'object',
    properties: {
      userId: { type: 'string', description: 'Filter by responsible user ID' },
      dateFrom: { type: 'string', description: 'Start date (YYYY-MM-DD)' },
      dateTo: { type: 'string', description: 'End date (YYYY-MM-DD)' },
      type: { type: 'string', enum: ['incoming', 'outgoing'], description: 'Email direction' },
      limit: { type: 'number', default: 50, description: 'Max results' }
    }
  }
};
```

#### 2.2 Поиск по email делам
```typescript
export const bitrix24_search_email_activities: Tool = {
  name: 'bitrix24_search_email_activities',
  description: 'Search email activities by content, subject, sender',
  inputSchema: {
    type: 'object',
    properties: {
      query: { type: 'string', description: 'Search query' },
      subject: { type: 'string', description: 'Filter by subject' },
      sender: { type: 'string', description: 'Filter by sender email' },
      dateFrom: { type: 'string' },
      dateTo: { type: 'string' }
    }
  }
};
```

#### 2.3 Получение вложений
```typescript
export const bitrix24_get_email_attachments: Tool = {
  name: 'bitrix24_get_email_attachments',
  description: 'Get attachments for specific email activity',
  inputSchema: {
    type: 'object',
    properties: {
      activityId: { type: 'string', required: true, description: 'Email activity ID' }
    }
  }
};
```

### Этап 3: Расширение Bitrix24Client

```typescript
// src/bitrix24/client.ts
async getEmailActivities(params: any = {}) {
  return this.call('crm.activity.list', {
    filter: {
      TYPE_ID: 4, // Email type ID
      ...params
    },
    select: ['*', 'COMMUNICATIONS', 'FILES'],
    order: { 'START_TIME': 'DESC' }
  });
}

async searchEmailActivities(query: string, filters: any = {}) {
  return this.call('crm.activity.list', {
    filter: {
      TYPE_ID: 4,
      ...filters,
      SUBJECT: query,
      DESCRIPTION: query
    },
    select: ['*', 'COMMUNICATIONS', 'FILES']
  });
}

async getActivityAttachments(activityId: string) {
  return this.call('disk.file.list', {
    filter: {
      ENTITY_TYPE: 'crm_activity',
      ENTITY_ID: activityId
    }
  });
}
```

### Этап 4: Обработчики в основном сервере

```typescript
case 'bitrix24_get_email_activities':
  const result = await client.getEmailActivities(args);
  return { success: true, data: result };

case 'bitrix24_search_email_activities':
  const searchResult = await client.searchEmailActivities(args.query, args);
  return { success: true, data: searchResult };

case 'bitrix24_get_email_attachments':
  const attachments = await client.getActivityAttachments(args.activityId);
  return { success: true, data: attachments };
```

## 🔄 Интеграция с MVP архитектурой

### Точка входа в систему
```
Bitrix24 Email Activities → MCP Server → ИИ Агент №1 → ИИ Агент №2 → Постпроверщик → Лог → Битрикс24
```

### Пример использования
```typescript
// Получить входящие email за сегодня
const emails = await bitrix24_get_email_activities({
  type: 'incoming',
  dateFrom: '2025-11-28',
  dateTo: '2025-11-28'
});

// Для каждого email получить вложения
for (const email of emails.data) {
  const attachments = await bitrix24_get_email_attachments({
    activityId: email.ID
  });
  
  // Отправить в ИИ агенты для классификации
  const classification = await classifyEmail(email, attachments);
}
```

## 🚀 Преимущества подхода

1. **Использует существующий `bitrix24_monitor_user_activities`** - уже работает с email
2. **Прямой доступ к REST API** Битрикс24 через `crm.activity.list`
3. **Поддержка вложений** через `disk.file.list`
4. **Фильтрация по TYPE_ID = 4** (только email)
5. **Интеграция с Claude Desktop** для естественного взаимодействия

## ⚠️ Требования к вебхуку

При создании вебхука в Битрикс24 нужны права:
- `crm` - доступ к CRM
- `disk` - доступ к файлам (вложения)
- `activity` - доступ к делам

## 📋 Следующие шаги

1. ✅ Создать fork репозитория
2. ⏳ Добавить новые инструменты
3. ⏳ Расширить Bitrix24Client
4. ⏳ Тестировать с реальными данными
5. ⏳ Интегрировать в MVP архитектуру
6. ⏳ Создать документацию использования

## 🔗 Полезные ссылки

- [Оригинальный репозиторий](https://github.com/gunnit/bitrix24-mcp-server)
- [Bitrix24 REST API - Activities](https://apidocs.bitrix24.com/api-reference/crm/timeline/activities/)
- [MCP Protocol Documentation](https://modelcontextprotocol.io/)
