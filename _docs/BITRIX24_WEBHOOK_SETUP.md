# Настройка вебхука Битрикс24

## ❌ Текущая проблема

**Ошибка**: `403, message='Forbidden', url='https://your-domain.bitrix24.ru/rest/1/your_webhook_key/batch'`

**Причина**: В файле `.env` используется placeholder URL вместо реального вебхука.

## ✅ Решение

### Шаг 1: Создать входящий вебхук в Битрикс24

1. Открой свой портал Битрикс24
2. Перейди в **Приложения** → **Вебхуки** → **Входящий вебхук**
3. Нажми **Добавить вебхук**

### Шаг 2: Настроить права доступа

Выбери необходимые права:

**Обязательные:**
- ✅ **CRM** - для работы с email делами
- ✅ **Диск** - для работы с файлами
- ✅ **Универсальные списки** - для работы со списками

**Рекомендуемые:**
- ✅ **Пользователи** - для получения информации о пользователях
- ✅ **Задачи** - если планируется работа с задачами

### Шаг 3: Скопировать URL вебхука

После создания вебхука ты получишь URL вида:
```
https://ваш-портал.bitrix24.ru/rest/1/xxxxxxxxxx/
```

Где:
- `ваш-портал` - название твоего портала
- `xxxxxxxxxx` - уникальный ключ вебхука

### Шаг 4: Обновить .env файл

Отредактируй файл `/home/apps/mailsort.lab/bitrix24-mcp/.env`:

```bash
# Замени placeholder на реальный URL
BITRIX24_WEBHOOK_URL=https://ваш-портал.bitrix24.ru/rest/1/xxxxxxxxxx/
```

**ВАЖНО:**
- URL должен заканчиваться на `/`
- Не добавляй название метода в конец URL
- Сохрани изменения

### Шаг 5: Перезапустить сервер

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp
./scripts/server.sh restart
```

### Шаг 6: Проверить подключение

```bash
# Проверить health endpoint
curl http://127.0.0.1:8000/health

# Или открыть тестовую страницу
https://mailsort.lab.mbsgroup.ru/test
```

## Проверка правильности URL

### ✅ Правильный формат:
```
https://portal.bitrix24.ru/rest/1/abc123def456/
https://company.bitrix24.com/rest/1/xyz789uvw012/
```

### ❌ Неправильный формат:
```
https://your-domain.bitrix24.ru/rest/1/your_webhook_key/  ❌ Placeholder
https://portal.bitrix24.ru/rest/1/abc123def456/app.info   ❌ С методом
https://portal.bitrix24.ru/rest/1/abc123def456            ❌ Без слеша
```

## Тестирование вебхука

### Через curl:

```bash
# Замени URL на свой реальный
curl "https://ваш-портал.bitrix24.ru/rest/1/xxxxxxxxxx/app.info"
```

**Ожидаемый ответ** (если всё правильно):
```json
{
  "result": {
    "ID": "...",
    "CODE": "...",
    "VERSION": "..."
  }
}
```

**Ошибка 403** означает:
- Неправильный ключ вебхука
- Вебхук удален или деактивирован
- Нет прав доступа

### Через Python:

```python
import asyncio
from fast_bitrix24 import BitrixAsync

async def test():
    # Замени на свой URL
    b24 = BitrixAsync('https://ваш-портал.bitrix24.ru/rest/1/xxxxxxxxxx/')
    result = await b24.call('app.info', {})
    print(result)

asyncio.run(test())
```

## Безопасность

⚠️ **ВАЖНО:**
- Не коммить `.env` файл в Git (он в `.gitignore`)
- Не публиковать вебхук URL
- Периодически обновлять вебхук ключ
- Использовать минимально необходимые права

## Альтернатива: OAuth 2.0

Если нужна более безопасная авторизация, используй OAuth 2.0 вместо вебхука:

1. Создай приложение в Битрикс24
2. Получи `client_id` и `client_secret`
3. Реализуй OAuth flow

Документация: https://dev.1c-bitrix.ru/rest_help/oauth/

## Troubleshooting

### Ошибка 403 Forbidden

**Причины:**
1. Неправильный URL вебхука
2. Вебхук удален
3. Нет прав доступа

**Решение:**
1. Проверь URL в `.env`
2. Создай новый вебхук в Битрикс24
3. Обнови URL в `.env`
4. Перезапусти сервер

### Ошибка 401 Unauthorized

**Причины:**
1. Истек срок действия вебхука
2. Неправильный формат URL

**Решение:**
1. Пересоздай вебхук
2. Проверь формат URL (должен заканчиваться на `/`)

### Ошибка 404 Not Found

**Причины:**
1. Неправильный домен портала
2. Неправильный путь в URL

**Решение:**
1. Проверь название портала
2. Убедись что путь `/rest/1/ключ/` правильный

## Пример правильной конфигурации

```bash
# .env файл
BITRIX24_WEBHOOK_URL=https://mycompany.bitrix24.ru/rest/1/abc123xyz789/

# Проверка
curl "https://mycompany.bitrix24.ru/rest/1/abc123xyz789/app.info"

# Должен вернуть JSON с информацией о портале
```

## Следующие шаги

После настройки вебхука:

1. ✅ Проверь `/health` endpoint
2. ✅ Проверь `/test` страницу
3. ✅ Протестируй получение email дел
4. ✅ Настрой права доступа к универсальным спискам

## Полезные ссылки

- [Документация Битрикс24 REST API](https://dev.1c-bitrix.ru/rest_help/)
- [Создание вебхука](https://dev.1c-bitrix.ru/rest_help/general/webhooks.php)
- [Права доступа](https://dev.1c-bitrix.ru/rest_help/general/scopes.php)
