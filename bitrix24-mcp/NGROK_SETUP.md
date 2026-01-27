# Настройка ngrok и webhook Битрикс24

## 🎯 Цель
Настроить туннель ngrok для приема webhook от Битрикс24 на локальный сервер.

---

## 📋 Шаг 1: Установка ngrok

### Linux/Mac:
```bash
# Скачать ngrok
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz
tar -xvzf ngrok-v3-stable-linux-amd64.tgz
sudo mv ngrok /usr/local/bin/

# Проверить установку
ngrok version
```

### Регистрация (бесплатно):
1. Зарегистрироваться на https://ngrok.com/
2. Получить authtoken
3. Настроить:
```bash
ngrok config add-authtoken YOUR_AUTH_TOKEN
```

---

## 🚀 Шаг 2: Запуск сервера и ngrok

### Терминал 1: Запустить FastAPI сервер
```bash
cd bitrix24-mcp
./run_server.sh
```

Сервер запустится на `http://localhost:8000`

### Терминал 2: Запустить ngrok туннель
```bash
ngrok http 8000
```

**Вывод ngrok:**
```
Session Status                online
Account                       your@email.com
Version                       3.x.x
Region                        Europe (eu)
Latency                       -
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123.ngrok.io -> http://localhost:8000
```

**Важно:** Скопируйте URL `https://abc123.ngrok.io` - это ваш публичный адрес!

---

## 🔧 Шаг 3: Настройка webhook в Битрикс24

### 3.1 Открыть настройки webhook

1. Войти в Битрикс24
2. Перейти: **Настройки → Разработчикам → Другое → Исходящий вебхук**
3. Нажать **Создать webhook**

### 3.2 Настроить параметры

**Обработчик:**
```
https://abc123.ngrok.io/webhook/bitrix24
```
(Замените `abc123.ngrok.io` на ваш ngrok URL)

**События для отслеживания:**
- ✅ `ONCRMACTIVITYADD` - Создание дела

**Права доступа:**
- ✅ CRM - чтение
- ✅ CRM - запись (для будущих функций)

### 3.3 Сохранить webhook

Нажать **Сохранить**

---

## ✅ Шаг 4: Проверка работы

### 4.1 Тест webhook endpoint
```bash
curl https://abc123.ngrok.io/webhook/test
```

**Ожидаемый ответ:**
```json
{
  "status": "ok",
  "message": "Webhook endpoint работает",
  "auto_process": true
}
```

### 4.2 Создать тестовое email дело в Битрикс24

1. Перейти в **CRM → Дела**
2. Создать новое дело типа **Email**
3. Заполнить тему и описание
4. Сохранить

### 4.3 Проверить логи сервера

В терминале с FastAPI сервером должно появиться:
```
📨 Получен webhook: ONCRMACTIVITYADD
📧 Email дело ID: 1634362, TYPE_ID: 4
⏳ Email 1634362 добавлен в очередь обработки
📧 Начало обработки email ID: 1634362
✅ Email 1634362 обработан: КЛИЕНТСКИЕ ОБРАЩЕНИЯ (confidence: 85%)
```

### 4.4 Проверить ngrok dashboard

Открыть http://127.0.0.1:4040 - увидите все HTTP запросы

---

## 🔍 Шаг 5: Проверка результатов

### Через API:
```bash
# Получить статистику за сегодня
curl http://localhost:8000/stats

# Обработать конкретный email вручную
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"email_id": 1634362}'
```

### Через Swagger UI:
Открыть http://localhost:8000/docs

---

## 📊 Мониторинг

### Логи сервера
```bash
tail -f logs/mcp_server.log
```

### Логи классификации
```bash
tail -f logs/classifications/classifications_$(date +%Y-%m-%d).jsonl
```

### Health check
```bash
curl http://localhost:8000/health
```

---

## ⚠️ Важные замечания

### 1. Безопасность
- ngrok URL меняется при каждом перезапуске (бесплатная версия)
- Для продакшена используйте постоянный домен или платный ngrok
- Добавьте `WEBHOOK_SECRET` в `.env` для дополнительной защиты

### 2. Ограничения ngrok (бесплатно)
- 40 запросов/минуту
- Сессия живет 2 часа
- URL меняется при перезапуске

### 3. Продакшен
Для продакшена вместо ngrok используйте:
- VPS с белым IP
- Cloudflare Tunnel
- Платный ngrok с постоянным доменом

---

## 🐛 Troubleshooting

### Webhook не приходит
1. Проверить что ngrok запущен: `curl https://abc123.ngrok.io/webhook/test`
2. Проверить URL в настройках Битрикс24
3. Проверить что событие `ONCRMACTIVITYADD` включено
4. Посмотреть логи ngrok: http://127.0.0.1:4040

### Ошибка 502 Bad Gateway
- Проверить что FastAPI сервер запущен
- Проверить порт 8000 свободен: `lsof -i :8000`

### Webhook приходит, но не обрабатывается
- Проверить логи сервера
- Проверить `.env` файл (BITRIX24_WEBHOOK_URL)
- Убедиться что `auto_process_emails=true` в config

---

## 📚 Полезные команды

```bash
# Запустить сервер
./run_server.sh

# Запустить ngrok
ngrok http 8000

# Тесты FastAPI
pytest tests/test_fastapi.py -v

# Проверить health
curl http://localhost:8000/health

# Обработать email вручную
python main.py --limit 5

# Статистика
python main.py --stats $(date +%Y-%m-%d)
```

---

## 🎉 Готово!

Теперь при создании email дела в Битрикс24:
1. Битрикс24 отправляет webhook → ngrok
2. ngrok перенаправляет → FastAPI сервер
3. Сервер обрабатывает → EmailProcessor
4. EmailProcessor → AI Agent
5. Результат сохраняется в логи

**Автоматическая классификация работает! 🚀**
