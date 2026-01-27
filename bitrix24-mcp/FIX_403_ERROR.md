# 🔧 Быстрое исправление ошибки 403

## Проблема
```
403, message='Forbidden', url='https://your-domain.bitrix24.ru/rest/1/your_webhook_key/batch'
```

## Причина
В файле `.env` используется **placeholder URL** вместо реального вебхука Битрикс24.

## Решение (3 шага)

### 1️⃣ Создай вебхук в Битрикс24

1. Открой свой портал Битрикс24
2. **Приложения** → **Вебхуки** → **Входящий вебхук**
3. Нажми **Добавить вебхук**
4. Выбери права:
   - ✅ CRM
   - ✅ Диск
   - ✅ Универсальные списки
5. Скопируй полученный URL (например: `https://portal.bitrix24.ru/rest/1/abc123xyz/`)

### 2️⃣ Обнови .env файл

```bash
nano /home/apps/mailsort.lab/bitrix24-mcp/.env
```

Замени строку:
```bash
# Было
BITRIX24_WEBHOOK_URL=https://your-domain.bitrix24.ru/rest/1/your_webhook_key/

# Стало (вставь свой реальный URL)
BITRIX24_WEBHOOK_URL=https://твой-портал.bitrix24.ru/rest/1/твой-ключ/
```

**ВАЖНО**: URL должен заканчиваться на `/`

Сохрани: `Ctrl+O`, `Enter`, `Ctrl+X`

### 3️⃣ Перезапусти сервер

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp
./scripts/server.sh restart
```

## Проверка

```bash
# Проверь health endpoint
curl http://127.0.0.1:8000/health

# Или открой в браузере
https://mailsort.lab.mbsgroup.ru/test
```

В разделе "Подключение к Битрикс24" должно быть: ✅ OK

## Если не помогло

1. Проверь URL вебхука напрямую:
   ```bash
   curl "https://твой-портал.bitrix24.ru/rest/1/твой-ключ/app.info"
   ```

2. Должен вернуть JSON с данными портала

3. Если ошибка 403 - пересоздай вебхук в Битрикс24

## Помощь

Полная документация: `_docs/BITRIX24_WEBHOOK_SETUP.md`
