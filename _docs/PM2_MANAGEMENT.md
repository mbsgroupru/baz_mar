# Управление сервером через PM2

## Описание

Сервер FastAPI теперь управляется через PM2 для стабильной работы и автозапуска.

## Основные команды

### Статус сервера

```bash
pm2 status mailsort-api
# или
pm2 list
```

### Запуск сервера

```bash
pm2 start ecosystem.config.js
# или если уже был запущен
pm2 restart mailsort-api
```

### Остановка сервера

```bash
pm2 stop mailsort-api
```

### Перезапуск сервера

```bash
pm2 restart mailsort-api
```

### Удаление из PM2

```bash
pm2 delete mailsort-api
```

### Просмотр логов

```bash
# Все логи в реальном времени
pm2 logs mailsort-api

# Последние 50 строк
pm2 logs mailsort-api --lines 50

# Только ошибки
pm2 logs mailsort-api --err

# Без streaming (просто показать и выйти)
pm2 logs mailsort-api --nostream
```

### Мониторинг

```bash
# Детальная информация
pm2 show mailsort-api

# Мониторинг в реальном времени
pm2 monit
```

## Конфигурация

**Файл**: `/home/apps/mailsort.lab/bitrix24-mcp/ecosystem.config.js`

Основные параметры:
- **name**: `mailsort-api` - имя процесса
- **port**: `8000` - порт сервера
- **instances**: `1` - один экземпляр (для Python)
- **autorestart**: `true` - автоматический перезапуск при падении
- **max_memory_restart**: `500M` - перезапуск при превышении памяти

## Логи

Логи хранятся в `/var/log/mailsort/`:
- `pm2-out-10.log` - стандартный вывод
- `pm2-error-10.log` - ошибки
- `pm2-combined-10.log` - объединенные логи

## Автозапуск

PM2 настроен на автозапуск при перезагрузке системы через systemd.

**Проверить статус автозапуска:**
```bash
systemctl status pm2-root
```

**Отключить автозапуск:**
```bash
pm2 unstartup systemd
```

**Включить автозапуск:**
```bash
pm2 startup systemd
pm2 save
```

## Обновление кода

После изменения кода просто перезапусти сервер:

```bash
pm2 restart mailsort-api
```

Или с обновлением переменных окружения:

```bash
pm2 restart mailsort-api --update-env
```

## Изменение конфигурации

После изменения `ecosystem.config.js`:

```bash
pm2 delete mailsort-api
pm2 start ecosystem.config.js
pm2 save
```

## Проверка работы

```bash
# Проверить что сервер отвечает
curl http://127.0.0.1:8000/health

# Или через публичный URL
curl https://mailsort.lab.mbsgroup.ru/health
```

## Troubleshooting

### Сервер не запускается

1. Проверь логи:
   ```bash
   pm2 logs mailsort-api --lines 50
   ```

2. Проверь что порт свободен:
   ```bash
   lsof -i :8000
   ```

3. Проверь что виртуальное окружение активно:
   ```bash
   ls -la /home/apps/mailsort.lab/bitrix24-mcp/venv/bin/uvicorn
   ```

### Сервер постоянно перезапускается

1. Проверь логи ошибок:
   ```bash
   pm2 logs mailsort-api --err
   ```

2. Проверь использование памяти:
   ```bash
   pm2 show mailsort-api
   ```

3. Увеличь `max_memory_restart` в `ecosystem.config.js`

### Порт занят

```bash
# Найти процесс на порту 8000
lsof -i :8000

# Убить процесс
kill -9 <PID>

# Перезапустить PM2
pm2 restart mailsort-api
```

## Преимущества PM2

✅ **Автоматический перезапуск** при падении  
✅ **Автозапуск** при перезагрузке системы  
✅ **Логирование** с ротацией  
✅ **Мониторинг** ресурсов  
✅ **Простое управление** через CLI  
✅ **Нет конфликтов** с systemd или другими менеджерами процессов

## Миграция со старого способа

Старый способ (nohup):
```bash
# Было
nohup uvicorn src.server.app:app --host 127.0.0.1 --port 8000 > /tmp/uvicorn.log 2>&1 &
```

Новый способ (PM2):
```bash
# Стало
pm2 start ecosystem.config.js
```

**Преимущества**: стабильнее, проще управлять, автозапуск, логи, мониторинг.
