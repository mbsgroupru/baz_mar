# ✅ Production Setup - Завершено!

**Дата:** 2025-12-08  
**Домен:** https://mailsort.lab.mbsgroup.ru  
**Статус:** 🟢 Работает

---

## 🎉 Что настроено

### 1. **Nginx Reverse Proxy**
- Конфигурация: `/etc/nginx/sites-available/mailsort.lab.mbsgroup.ru`
- SSL сертификат: Let's Encrypt (автообновление)
- Проксирование: `https://mailsort.lab.mbsgroup.ru` → `http://127.0.0.1:8000`

### 2. **Systemd Service**
- Сервис: `mailsort-api.service`
- Автозапуск: ✅ Включен
- Логи: `/home/apps/mailsort.lab/bitrix24-mcp/logs/service.log`

### 3. **FastAPI Сервер**
- Порт: 8000 (localhost)
- Статус: ✅ Running
- Версия: 1.0.0

---

## 🔗 Доступные URL

| URL | Описание |
|-----|----------|
| https://mailsort.lab.mbsgroup.ru | Главная страница |
| https://mailsort.lab.mbsgroup.ru/health | Health check |
| https://mailsort.lab.mbsgroup.ru/docs | Swagger UI документация |
| https://mailsort.lab.mbsgroup.ru/webhook/bitrix24 | **Webhook endpoint для Битрикс24** |
| https://mailsort.lab.mbsgroup.ru/webhook/test | Тест webhook |

---

## 📋 Настройка webhook в Битрикс24

### Шаг 1: Открыть настройки webhook

1. Войти в Битрикс24
2. Перейти: **Настройки → Разработчикам → Другое → Исходящий вебхук**
3. Нажать **Создать webhook**

### Шаг 2: Настроить параметры

**Обработчик:**
```
https://mailsort.lab.mbsgroup.ru/webhook/bitrix24
```

**События для отслеживания:**
- ✅ `ONCRMACTIVITYADD` - Создание дела

**Права доступа:**
- ✅ CRM - чтение
- ✅ CRM - запись (для будущих функций)

### Шаг 3: Сохранить

Нажать **Сохранить**

---

## ✅ Проверка работы

### 1. Проверить доступность API

```bash
curl https://mailsort.lab.mbsgroup.ru/health
```

**Ожидаемый ответ:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "bitrix24_connected": true,
  "ai_agent_ready": true
}
```

### 2. Создать тестовое email дело

1. В Битрикс24: **CRM → Дела → Создать**
2. Тип: **Email**
3. Заполнить тему и описание
4. Сохранить

### 3. Проверить логи

```bash
# Логи сервиса
sudo journalctl -u mailsort-api.service -f

# Логи приложения
tail -f /home/apps/mailsort.lab/bitrix24-mcp/logs/mcp_server.log

# Логи классификации
tail -f /home/apps/mailsort.lab/bitrix24-mcp/logs/classifications/*.jsonl
```

---

## 🔧 Управление сервисом

### Основные команды

```bash
# Статус
sudo systemctl status mailsort-api.service

# Перезапуск
sudo systemctl restart mailsort-api.service

# Остановка
sudo systemctl stop mailsort-api.service

# Запуск
sudo systemctl start mailsort-api.service

# Логи в реальном времени
sudo journalctl -u mailsort-api.service -f

# Отключить автозапуск
sudo systemctl disable mailsort-api.service

# Включить автозапуск
sudo systemctl enable mailsort-api.service
```

### Обновление кода

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp

# Обновить код (git pull, etc.)
# ...

# Перезапустить сервис
sudo systemctl restart mailsort-api.service
```

---

## 📊 Мониторинг

### Логи Nginx

```bash
# Access log
tail -f /var/log/nginx/mailsort.lab.mbsgroup.ru.access.log

# Error log
tail -f /var/log/nginx/mailsort.lab.mbsgroup.ru.error.log
```

### Логи приложения

```bash
# Основной лог
tail -f /home/apps/mailsort.lab/bitrix24-mcp/logs/mcp_server.log

# Лог сервиса
tail -f /home/apps/mailsort.lab/bitrix24-mcp/logs/service.log

# Ошибки сервиса
tail -f /home/apps/mailsort.lab/bitrix24-mcp/logs/service.error.log
```

### Статистика

```bash
# Через API
curl https://mailsort.lab.mbsgroup.ru/stats

# Через CLI
cd /home/apps/mailsort.lab/bitrix24-mcp
source venv/bin/activate
python main.py --stats $(date +%Y-%m-%d)
```

---

## 🔒 Безопасность

### SSL сертификат

- Провайдер: Let's Encrypt
- Автообновление: ✅ Настроено через Certbot
- Срок действия: До 2026-03-08
- Проверка: `certbot certificates`

### Firewall

Убедитесь что открыты порты:
- 80 (HTTP → HTTPS redirect)
- 443 (HTTPS)

```bash
sudo ufw status
```

---

## 🐛 Troubleshooting

### Сервис не запускается

```bash
# Проверить статус
sudo systemctl status mailsort-api.service

# Посмотреть ошибки
sudo journalctl -u mailsort-api.service -n 50

# Проверить конфигурацию
cd /home/apps/mailsort.lab/bitrix24-mcp
source venv/bin/activate
python -c "from src.server.app import app; print('OK')"
```

### Webhook не приходит

1. Проверить URL в Битрикс24
2. Проверить логи Nginx: `tail -f /var/log/nginx/mailsort.lab.mbsgroup.ru.access.log`
3. Проверить логи приложения: `tail -f logs/mcp_server.log`
4. Тест webhook: `curl https://mailsort.lab.mbsgroup.ru/webhook/test`

### 502 Bad Gateway

```bash
# Проверить что сервис запущен
sudo systemctl status mailsort-api.service

# Проверить что порт 8000 слушается
sudo netstat -tlnp | grep 8000

# Перезапустить сервис
sudo systemctl restart mailsort-api.service
```

---

## 📚 Полезные ссылки

- **Swagger UI:** https://mailsort.lab.mbsgroup.ru/docs
- **ReDoc:** https://mailsort.lab.mbsgroup.ru/redoc
- **Health Check:** https://mailsort.lab.mbsgroup.ru/health

---

## 🎯 Следующие шаги

1. ✅ Настроить webhook в Битрикс24
2. ✅ Добавить реальный Bitrix24 webhook URL в `.env`
3. ✅ Создать тестовое email дело
4. ✅ Проверить классификацию
5. ⏳ Добавить реальный ИИ (GPT-4/Claude)
6. ⏳ Настроить отправку результатов обратно в Битрикс24

---

**🎊 Production setup завершен! Система готова к работе!**
