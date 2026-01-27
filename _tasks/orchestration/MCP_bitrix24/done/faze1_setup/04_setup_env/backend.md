# Спецификация: Backend

**Роль:** Backend  
**Статус:** 🔴 Не начато

---

## 📋 Что нужно сделать

1. Создать файл .env с URL вебхука
2. Создать .env.example (без секретов)
3. Добавить .env в .gitignore
4. Проверить загрузку переменных

---

## 📁 Файлы для создания/изменения

- `bitrix24-mcp/.env` — конфигурация (секреты)
- `bitrix24-mcp/.env.example` — шаблон (без секретов)
- `bitrix24-mcp/.gitignore` — исключения git

---

## 🔧 Содержимое файлов

### .env (с реальным URL)

```env
# ===================================
# Битрикс24 MCP Server Configuration
# ===================================

# URL вебхука Битрикс24 (ОБЯЗАТЕЛЬНО)
BITRIX24_WEBHOOK_URL=https://YOUR_DOMAIN.bitrix24.com/rest/USER_ID/WEBHOOK_CODE/

# Настройки логирования
LOG_LEVEL=INFO
LOG_FILE=logs/mcp_server.log

# Настройки MCP сервера
MCP_SERVER_NAME=Bitrix24 Email Server
MCP_SERVER_VERSION=1.0.0
```

### .env.example (без секретов)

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

### Добавить в .gitignore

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

# IDE
.idea/
.vscode/
```

---

## 🔧 Команды для выполнения

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp

# 1. Создать .env
cat > .env << 'EOF'
# Битрикс24 MCP Server Configuration
BITRIX24_WEBHOOK_URL=ВСТАВИТЬ_URL_ВЕБХУКА_СЮДА
LOG_LEVEL=INFO
MCP_SERVER_NAME=Bitrix24 Email Server
EOF

# 2. Создать .env.example
cat > .env.example << 'EOF'
# Битрикс24 MCP Server Configuration
# Получить URL: Битрикс24 → Приложения → Вебхуки
BITRIX24_WEBHOOK_URL=https://YOUR_DOMAIN.bitrix24.com/rest/USER_ID/WEBHOOK_CODE/
LOG_LEVEL=INFO
MCP_SERVER_NAME=Bitrix24 Email Server
EOF

# 3. Добавить в .gitignore
echo ".env" >> .gitignore
echo "!.env.example" >> .gitignore
```

---

## ✅ Критерии приёмки

- [ ] Файл .env создан
- [ ] BITRIX24_WEBHOOK_URL заполнен реальным URL
- [ ] Файл .env.example создан (без реального URL)
- [ ] .env добавлен в .gitignore
- [ ] `git status` НЕ показывает .env

---

## 🧪 Проверка

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

# Проверить загрузку .env
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
url = os.getenv('BITRIX24_WEBHOOK_URL')
if url and 'bitrix24' in url:
    print('✅ BITRIX24_WEBHOOK_URL загружен')
    print(f'   Домен: {url.split(\"/rest/\")[0]}')
else:
    print('❌ BITRIX24_WEBHOOK_URL не найден или некорректен')
"

# Проверить что .env не в git
git status | grep -q ".env" && echo "❌ .env в git!" || echo "✅ .env скрыт от git"
```
