# API для работы с Универсальными списками Битрикс24

## Описание

Реализованы методы для получения и создания элементов Универсальных списков (Lists) в Битрикс24.

## Модуль: lists_tools.py

Расположение: `/home/apps/mailsort.lab/bitrix24-mcp/src/tools/lists_tools.py`

### Функции

#### 1. get_list_elements()

Получить элементы универсального списка.

**Параметры:**
- `iblock_id` (int, optional) - ID инфоблока (списка)
- `iblock_code` (str, optional) - Символьный код инфоблока
- `iblock_type_id` (str) - Тип инфоблока (по умолчанию "lists")
- `element_id` (int, optional) - ID конкретного элемента
- `filter_params` (dict, optional) - Параметры фильтрации
- `select` (list, optional) - Список полей для выборки
- `limit` (int) - Максимальное количество результатов (по умолчанию 50)

**Возвращает:**
```python
{
    'success': bool,
    'count': int,
    'elements': List[dict]
}
```

**Пример использования:**
```python
from src.tools.lists_tools import get_list_elements

# Получить все элементы списка
result = await get_list_elements(iblock_id=47)

# Получить конкретный элемент
result = await get_list_elements(iblock_id=47, element_id=123)

# Получить с фильтром и выборкой полей
result = await get_list_elements(
    iblock_id=47,
    filter_params={'CREATED_BY': 1},
    select=['ID', 'NAME', 'PROPERTY_951']
)
```

#### 2. add_list_element()

Создать элемент в универсальном списке.

**Параметры:**
- `iblock_id` (int, optional) - ID инфоблока (списка)
- `iblock_code` (str, optional) - Символьный код инфоблока
- `iblock_type_id` (str) - Тип инфоблока (по умолчанию "lists")
- `element_code` (str, required) - Символьный код создаваемого элемента
- `fields` (dict, required) - Поля элемента

**Возвращает:**
```python
{
    'success': bool,
    'element_id': int  # ID созданного элемента
}
```

**Пример использования:**
```python
from src.tools.lists_tools import add_list_element

result = await add_list_element(
    iblock_id=47,
    element_code='new_element_001',
    fields={
        'NAME': 'Тестовый элемент',
        'PROPERTY_951': 'Значение свойства',
        'PROPERTY_1003': '2024-12-31 23:59:59'
    }
)
```

## REST API Endpoints

### 1. GET /lists/{iblock_id}/elements

Получить элементы списка через REST API.

**URL:** `https://mailsort.lab.mbsgroup.ru/lists/{iblock_id}/elements`

**Параметры запроса:**
- `element_id` (int, optional) - ID конкретного элемента
- `limit` (int, optional) - Максимальное количество результатов (по умолчанию 50)

**Пример:**
```bash
# Получить все элементы списка 47
curl https://mailsort.lab.mbsgroup.ru/lists/47/elements

# Получить конкретный элемент
curl https://mailsort.lab.mbsgroup.ru/lists/47/elements?element_id=123

# Ограничить количество результатов
curl https://mailsort.lab.mbsgroup.ru/lists/47/elements?limit=10
```

**Ответ:**
```json
{
    "success": true,
    "count": 3,
    "elements": [
        {
            "ID": "123",
            "NAME": "Элемент 1",
            "PROPERTY_951": "Значение"
        }
    ]
}
```

### 2. POST /lists/{iblock_id}/elements

Создать элемент в списке через REST API.

**URL:** `https://mailsort.lab.mbsgroup.ru/lists/{iblock_id}/elements`

**Тело запроса (JSON):**
```json
{
    "element_code": "new_element_001",
    "fields": {
        "NAME": "Название элемента",
        "PROPERTY_951": "Значение свойства"
    }
}
```

**Пример:**
```bash
curl -X POST https://mailsort.lab.mbsgroup.ru/lists/47/elements \
  -H "Content-Type: application/json" \
  -d '{
    "element_code": "test_element_123",
    "fields": {
        "NAME": "Тестовый элемент",
        "PROPERTY_951": "Значение"
    }
  }'
```

**Ответ:**
```json
{
    "success": true,
    "element_id": 456
}
```

## Тестирование

### Через тестовый endpoint

Открой в браузере:
```
https://mailsort.lab.mbsgroup.ru/test
```

В разделе "Универсальные списки (Lists)" увидишь результат проверки работы с списками.

### Через тестовый скрипт

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp
source venv/bin/activate
python tests/test_lists_tools.py
```

### Через Swagger UI

Открой документацию API:
```
https://mailsort.lab.mbsgroup.ru/docs
```

Найди endpoints:
- `GET /lists/{iblock_id}/elements`
- `POST /lists/{iblock_id}/elements`

## Типы инфоблоков

- `lists` - обычные универсальные списки
- `bitrix_processes` - списки бизнес-процессов
- `lists_socnet` - списки групп соцсети

## Примечания

⚠️ **ВАЖНО:**
- Для работы нужно знать ID инфоблока (списка)
- ID можно получить через метод `lists.get` в Битрикс24
- Для свойств используй формат `PROPERTY_XXX`, где XXX - ID свойства
- ID свойств можно получить через метод `lists.field.get`

## Получение ID списка

Чтобы узнать ID твоего списка:

1. Открой список в Битрикс24
2. Посмотри URL: `/company/lists/list/47/` - здесь 47 это ID
3. Или используй API метод `lists.get`

## Получение ID свойств

Чтобы узнать ID свойств списка:

```python
from src.tools.bitrix_client import b24

result = await b24.call('lists.field.get', {
    'IBLOCK_TYPE_ID': 'lists',
    'IBLOCK_ID': 47
})
```

## Ошибки

Возможные ошибки:
- `Необходимо указать IBLOCK_ID или IBLOCK_CODE` - не указан ID списка
- `Необходимо указать ELEMENT_CODE` - не указан код элемента при создании
- `Необходимо указать FIELDS` - не указаны поля элемента
- `Iblock not found` - список с таким ID не найден
- `Element already exists` - элемент с таким кодом уже существует
