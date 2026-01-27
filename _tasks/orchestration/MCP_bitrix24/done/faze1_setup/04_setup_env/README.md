# Таска 1.4: Настройка .env файла

**Статус:** 🔴 Не начато  
**Время:** 10 мин  
**Приоритет:** 🔴 Критический  
**Роль:** Backend

---

## 📋 Описание

**ЗАЧЕМ:** Настроить конфигурацию MCP сервера через переменные окружения — безопасное хранение URL вебхука и других настроек.

**Затрагивает:** .env, .gitignore

---

## 🎯 Цель

**1 чёткая цель:** Создать .env файл с URL вебхука и убедиться, что он не попадёт в git.

---

## 🔗 Зависимости

- **03_create_webhook** — вебхук должен быть создан

---

## 📝 Требования

### 1. Создать .env файл

```bash
cd bitrix24-mcp
touch .env
```

### 2. Заполнить .env

```env
# ===================================
# Битрикс24 MCP Server Configuration
# ===================================

# URL вебхука Битрикс24 (ОБЯЗАТЕЛЬНО)
# Формат: https://domain.bitrix24.com/rest/USER_ID/WEBHOOK_CODE/
BITRIX24_WEBHOOK_URL=https://your-domain.bitrix24.com/rest/1/abc123def456/

# Настройки логирования
LOG_LEVEL=INFO
LOG_FILE=logs/mcp_server.log

# Настройки MCP сервера
MCP_SERVER_NAME=Bitrix24 Email Server
MCP_SERVER_VERSION=1.0.0

# Опционально: таймауты
REQUEST_TIMEOUT=30
BATCH_SIZE=50
```

### 3. Создать .env.example

```bash
cp .env .env.example
```

**Отредактировать .env.example** (убрать реальные данные):

```env
# ===================================
# Битрикс24 MCP Server Configuration
# ===================================

# URL вебхука Битрикс24 (ОБЯЗАТЕЛЬНО)
# Получить: Битрикс24 → Приложения → Вебхуки → Добавить входящий вебхук
BITRIX24_WEBHOOK_URL=https://YOUR_DOMAIN.bitrix24.com/rest/USER_ID/WEBHOOK_CODE/

# Настройки логирования
LOG_LEVEL=INFO
LOG_FILE=logs/mcp_server.log

# Настройки MCP сервера
MCP_SERVER_NAME=Bitrix24 Email Server
MCP_SERVER_VERSION=1.0.0
```

### 4. Добавить .env в .gitignore

```bash
echo ".env" >> .gitignore
echo "!.env.example" >> .gitignore
```

**Проверить .gitignore:**
```
# Secrets
.env
!.env.example

# Python
__pycache__/
*.pyc
venv/

# Logs
logs/
*.log
```

### 5. Проверить загрузку .env

```python
# test_env.py
from dotenv import load_dotenv
import os

load_dotenv()

webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')

if webhook_url:
    # Показать только домен (безопасно)
    domain = webhook_url.split('/rest/')[0] if '/rest/' in webhook_url else 'unknown'
    print(f"✅ BITRIX24_WEBHOOK_URL загружен")
    print(f"   Домен: {domain}")
else:
    print("❌ BITRIX24_WEBHOOK_URL не найден!")
    print("   Проверьте файл .env")
```

```bash
python test_env.py
```

**Ожидаемый результат:**
```
✅ BITRIX24_WEBHOOK_URL загружен
   Домен: https://your-domain.bitrix24.com
```

---

## ⚠️ Безопасность

### ❌ ЗАПРЕЩЕНО:
- Коммитить .env в git
- Публиковать URL вебхука
- Хардкодить URL в коде

### ✅ ПРАВИЛЬНО:
- Хранить секреты только в .env
- Использовать .env.example для документации
- Загружать через `os.getenv()`

---

## ✅ Критерии готовности (Definition of Done)

- [ ] Файл .env создан
- [ ] BITRIX24_WEBHOOK_URL заполнен реальным URL
- [ ] Файл .env.example создан (без секретов)
- [ ] .env добавлен в .gitignore
- [ ] Тест загрузки .env проходит
- [ ] `git status` НЕ показывает .env

---

## 🧪 Карта тестирования

### Unit (1 шт)
1. **test_env.py**
   - Что: Загрузка и проверка переменных окружения
   - Ожидаем: ✅ BITRIX24_WEBHOOK_URL загружен

### Manual (1 шт)
1. **Проверка .gitignore**
   - Что: `git status` после создания .env
   - Ожидаем: .env НЕ в списке изменений

---

## ➡️ Следующая задача

После завершения → [05_test_connection](../05_test_connection/README.md)
