# Спецификация: Backend

**Роль:** Backend  
**Статус:** 🔴 Не начато

---

## 📋 Что нужно сделать

1. Создать виртуальное окружение Python
2. Установить основные зависимости (fastmcp, fast-bitrix24)
3. Установить зависимости для тестирования
4. Сохранить requirements.txt

---

## 📁 Файлы для создания/изменения

- `bitrix24-mcp/venv/` — виртуальное окружение
- `bitrix24-mcp/requirements.txt` — зависимости

---

## 🔧 Команды для выполнения

```bash
# 1. Перейти в папку проекта
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp

# 2. Создать виртуальное окружение
python3 -m venv venv

# 3. Активировать (macOS)
source venv/bin/activate

# 4. Обновить pip
pip install --upgrade pip

# 5. Установить основные зависимости
pip install fastmcp fast-bitrix24 python-dotenv

# 6. Установить зависимости для тестирования
pip install pytest pytest-asyncio

# 7. Установить логирование
pip install loguru

# 8. Сохранить зависимости
pip freeze > requirements.txt
```

---

## 📦 Список зависимостей

| Библиотека | Назначение |
|------------|------------|
| fastmcp | MCP фреймворк для создания серверов |
| fast-bitrix24 | Быстрая работа с Битрикс24 API |
| python-dotenv | Загрузка переменных из .env |
| pytest | Тестирование |
| pytest-asyncio | Async тесты |
| loguru | Логирование |

---

## ✅ Критерии приёмки

- [ ] Виртуальное окружение создано (`venv/`)
- [ ] fastmcp установлен
- [ ] fast-bitrix24 установлен
- [ ] python-dotenv установлен
- [ ] pytest установлен
- [ ] requirements.txt создан и содержит все зависимости

---

## 🧪 Проверка

```bash
# Активировать venv и проверить установку
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

# Проверить импорты
python -c "from fastmcp import FastMCP; print('✅ fastmcp OK')"
python -c "from fast_bitrix24 import Bitrix24Async; print('✅ fast-bitrix24 OK')"
python -c "from dotenv import load_dotenv; print('✅ python-dotenv OK')"
```

**Ожидаемый результат:**
```
✅ fastmcp OK
✅ fast-bitrix24 OK
✅ python-dotenv OK
```
