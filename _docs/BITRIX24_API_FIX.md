# Исправление ошибки Bitrix24 API

## Проблема

**Ошибка**: `BitrixAsync.call() missing 1 required positional argument: 'items'`

**Причина**: В библиотеке `fast-bitrix24` версии 1.4.0 метод `call()` требует два обязательных аргумента:
1. Название метода API
2. Параметры (dict)

## Неправильно ❌

```python
# Это вызывает ошибку
result = await b24.call('app.info')
```

## Правильно ✅

```python
# Для методов без параметров передаём пустой dict
result = await b24.call('app.info', {})

# Для методов с параметрами
result = await b24.call('crm.activity.list', {
    'filter': {'TYPE_ID': 4},
    'select': ['ID', 'SUBJECT']
})
```

## Что было исправлено

### 1. `/src/server/routes/api.py`

**Строка 51** (health check):
```python
# Было
result = await b24.call('app.info')

# Стало
result = await b24.call('app.info', {})
```

**Строка 231** (тестовый endpoint):
```python
# Было
result = await b24.call('app.info')

# Стало
result = await b24.call('app.info', {})
```

### 2. Тест универсальных списков

Временно отключен тест списков в `/test` endpoint, так как нет реального IBLOCK_ID:

```python
# Пропускаем тест списков если нет реального списка
lists_result = {'success': False, 'error': 'Тест пропущен - укажите реальный IBLOCK_ID'}
```

## Проверка исправления

### 1. Проверить health endpoint

```bash
curl http://127.0.0.1:8000/health
```

Должен вернуть:
```json
{
  "status": "healthy" или "unhealthy",
  "version": "1.0.0",
  "bitrix24_connected": true,
  "ai_agent_ready": true
}
```

### 2. Проверить тестовую страницу

Открой в браузере:
```
https://mailsort.lab.mbsgroup.ru/test
```

Раздел "Подключение к Битрикс24" должен показывать:
- ✅ OK - если подключение работает
- ❌ FAIL - если есть проблемы с вебхуком

### 3. Проверить логи

```bash
./scripts/server.sh tail
```

Не должно быть ошибок `missing 1 required positional argument: 'items'`

## Общее правило для fast-bitrix24

**Всегда передавай второй аргумент в `b24.call()`:**

```python
# Метод без параметров
await b24.call('method.name', {})

# Метод с параметрами
await b24.call('method.name', {'param': 'value'})

# Метод с фильтрами
await b24.call('crm.activity.list', {
    'filter': {'TYPE_ID': 4},
    'select': ['ID', 'NAME'],
    'order': {'ID': 'DESC'}
})
```

## Другие файлы с правильными вызовами

Эти файлы уже используют правильный синтаксис:

✅ `/src/tools/email_activities.py` - правильно  
✅ `/src/tools/email_attachments.py` - правильно  
✅ `/src/tools/email_owner.py` - правильно  
✅ `/src/tools/lists_tools.py` - правильно  

## Если ошибка повторяется

1. Проверь все вызовы `b24.call()` в коде:
   ```bash
   grep -r "b24.call(" src/
   ```

2. Убедись что везде передаётся второй аргумент (dict)

3. Перезапусти сервер:
   ```bash
   ./scripts/server.sh restart
   ```

## Версия библиотеки

```
fast-bitrix24==1.4.0
```

Если обновляешь библиотеку, проверь документацию на изменения в API.
