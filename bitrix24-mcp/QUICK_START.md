# Quick Start - Управление сервером

## Быстрые команды

### Через скрипт (рекомендуется)

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp

# Запустить сервер
./scripts/server.sh start

# Остановить сервер
./scripts/server.sh stop

# Перезапустить сервер
./scripts/server.sh restart

# Статус сервера
./scripts/server.sh status

# Логи (последние 50 строк)
./scripts/server.sh tail

# Логи в реальном времени
./scripts/server.sh logs

# Мониторинг
./scripts/server.sh monitor
```

### Через PM2 напрямую

```bash
# Статус
pm2 status mailsort-api

# Перезапуск
pm2 restart mailsort-api

# Логи
pm2 logs mailsort-api

# Остановка
pm2 stop mailsort-api
```

## Проверка работы

```bash
# Локально
curl http://127.0.0.1:8000/health

# Публично
curl https://mailsort.lab.mbsgroup.ru/health

# Тестовая страница
https://mailsort.lab.mbsgroup.ru/test
```

## После изменения кода

```bash
./scripts/server.sh restart
```

## Автозапуск

✅ Сервер автоматически запускается при перезагрузке системы через PM2 + systemd

## Документация

- **PM2 управление**: `_docs/PM2_MANAGEMENT.md`
- **API списков**: `_docs/LISTS_API.md`
- **Тестовый endpoint**: `_docs/TEST_ENDPOINT.md`

## Логи

```bash
# Через PM2
pm2 logs mailsort-api

# Файлы логов
/var/log/mailsort/pm2-out-10.log
/var/log/mailsort/pm2-error-10.log
```

## Troubleshooting

**Сервер не отвечает:**
```bash
./scripts/server.sh status
./scripts/server.sh tail
```

**Перезапустить:**
```bash
./scripts/server.sh restart
```

**Порт занят:**
```bash
lsof -i :8000
kill -9 <PID>
./scripts/server.sh restart
```
