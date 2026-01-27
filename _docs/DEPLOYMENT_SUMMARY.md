# Итоговая конфигурация развертывания

## ✅ Что настроено

### 1. PM2 Process Manager

**Статус**: ✅ Активен и работает

- **Процесс**: `mailsort-api` (ID: 10)
- **Порт**: 8000
- **Автозапуск**: Настроен через systemd
- **Конфигурация**: `/home/apps/mailsort.lab/bitrix24-mcp/ecosystem.config.js`

### 2. Автозапуск при перезагрузке

**Статус**: ✅ Настроен

- **Сервис**: `pm2-root.service`
- **Тип**: systemd
- **Проверка**: `systemctl status pm2-root`

### 3. Логирование

**Директория**: `/var/log/mailsort/`

Файлы:
- `pm2-out-10.log` - стандартный вывод
- `pm2-error-10.log` - ошибки
- `pm2-combined-10.log` - все логи

### 4. Управление сервером

**Скрипт**: `/home/apps/mailsort.lab/bitrix24-mcp/scripts/server.sh`

Команды:
```bash
./scripts/server.sh start    # Запуск
./scripts/server.sh stop     # Остановка
./scripts/server.sh restart  # Перезапуск
./scripts/server.sh status   # Статус
./scripts/server.sh logs     # Логи
./scripts/server.sh tail     # Последние 50 строк
```

## Преимущества новой конфигурации

### ✅ Стабильность
- Автоматический перезапуск при падении
- Ограничение памяти (500MB)
- Максимум 10 перезапусков в минуту

### ✅ Надежность
- Автозапуск при перезагрузке системы
- Нет конфликтов с другими процессами
- Корректная обработка сигналов

### ✅ Удобство
- Простые команды управления
- Централизованные логи
- Мониторинг в реальном времени

### ✅ Мониторинг
- `pm2 status` - статус процесса
- `pm2 monit` - использование ресурсов
- `pm2 logs` - логи в реальном времени

## Миграция со старого способа

### Было (nohup)
```bash
# Запуск
nohup uvicorn src.server.app:app --host 127.0.0.1 --port 8000 > /tmp/uvicorn.log 2>&1 &

# Остановка
pkill -f uvicorn

# Логи
tail -f /tmp/uvicorn.log

# Проблемы:
❌ Нет автозапуска
❌ Нет автоматического перезапуска
❌ Неудобное управление
❌ Сложно отслеживать статус
```

### Стало (PM2)
```bash
# Запуск
pm2 start ecosystem.config.js

# Остановка
pm2 stop mailsort-api

# Логи
pm2 logs mailsort-api

# Преимущества:
✅ Автозапуск при перезагрузке
✅ Автоматический перезапуск при падении
✅ Простое управление
✅ Мониторинг ресурсов
✅ Централизованные логи
```

## Проверка работы

```bash
# Статус PM2
pm2 status mailsort-api

# Проверка HTTP
curl http://127.0.0.1:8000/health

# Публичный URL
curl https://mailsort.lab.mbsgroup.ru/health

# Тестовая страница
https://mailsort.lab.mbsgroup.ru/test
```

## Конфликты с автозагрузкой

### ❓ Не будет ли конфликтов?

**Ответ**: Нет, конфликтов не будет.

PM2 использует:
- **systemd** сервис `pm2-root.service`
- Запускается **после** сети (After=network.target)
- Управляет **только** своими процессами
- Не конфликтует с другими менеджерами процессов

### Проверка конфликтов

```bash
# Проверить systemd сервисы на порту 8000
systemctl list-units --type=service | grep 8000

# Проверить что слушает порт 8000
lsof -i :8000

# Должен быть только uvicorn через PM2
```

## Что делать при проблемах

### Сервер не запускается

1. Проверить логи:
   ```bash
   pm2 logs mailsort-api --err
   ```

2. Проверить порт:
   ```bash
   lsof -i :8000
   ```

3. Убить процесс на порту:
   ```bash
   kill -9 $(lsof -t -i:8000)
   pm2 restart mailsort-api
   ```

### Автозапуск не работает

1. Проверить systemd:
   ```bash
   systemctl status pm2-root
   ```

2. Переустановить автозапуск:
   ```bash
   pm2 unstartup systemd
   pm2 startup systemd
   pm2 save
   ```

### Сервер постоянно падает

1. Проверить логи:
   ```bash
   pm2 logs mailsort-api --lines 100
   ```

2. Увеличить лимит памяти в `ecosystem.config.js`:
   ```javascript
   max_memory_restart: '1G'  // было 500M
   ```

3. Перезапустить:
   ```bash
   pm2 delete mailsort-api
   pm2 start ecosystem.config.js
   pm2 save
   ```

## Документация

- **PM2 управление**: `_docs/PM2_MANAGEMENT.md`
- **Быстрый старт**: `QUICK_START.md`
- **API списков**: `_docs/LISTS_API.md`
- **Тестовый endpoint**: `_docs/TEST_ENDPOINT.md`

## Итог

✅ Сервер работает стабильно через PM2  
✅ Автозапуск настроен и не конфликтует  
✅ Удобное управление через скрипты  
✅ Централизованное логирование  
✅ Мониторинг в реальном времени  

**Рекомендация**: Используй `./scripts/server.sh` для всех операций с сервером.
