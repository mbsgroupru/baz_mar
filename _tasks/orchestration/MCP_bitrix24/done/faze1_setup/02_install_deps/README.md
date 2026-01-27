# Таска 1.2: Установка зависимостей

**Статус:** 🔴 Не начато  
**Время:** 15 мин  
**Приоритет:** 🔴 Критический  
**Роль:** Backend

---

## 📋 Описание

**ЗАЧЕМ:** Установить все необходимые Python библиотеки для работы MCP сервера с Битрикс24.

**Затрагивает:** Python окружение, requirements.txt

---

## 🎯 Цель

**1 чёткая цель:** Установить fastmcp, fast-bitrix24 и другие зависимости в виртуальное окружение.

---

## 🔗 Зависимости

- **01_fork_repo** — репозиторий должен быть склонирован

---

## 📝 Требования

### 1. Создать виртуальное окружение

```bash
cd bitrix24-mcp

# Создать venv
python -m venv venv

# Активировать (macOS/Linux)
source venv/bin/activate

# Активировать (Windows)
# venv\Scripts\activate
```

### 2. Установить основные зависимости

```bash
# Основные библиотеки
pip install fastmcp fast-bitrix24 python-dotenv

# Для тестирования
pip install pytest pytest-asyncio

# Для логирования
pip install loguru
```

### 3. Сохранить зависимости

```bash
pip freeze > requirements.txt
```

### 4. Проверить установку

```python
# test_imports.py
try:
    from fastmcp import FastMCP
    print("✅ fastmcp установлен")
except ImportError:
    print("❌ fastmcp НЕ установлен")

try:
    from fast_bitrix24 import Bitrix24Async
    print("✅ fast-bitrix24 установлен")
except ImportError:
    print("❌ fast-bitrix24 НЕ установлен")

try:
    from dotenv import load_dotenv
    print("✅ python-dotenv установлен")
except ImportError:
    print("❌ python-dotenv НЕ установлен")
```

```bash
python test_imports.py
```

---

## 📦 Список зависимостей

| Библиотека | Версия | Назначение |
|------------|--------|------------|
| fastmcp | latest | MCP фреймворк |
| fast-bitrix24 | latest | Быстрая работа с Битрикс24 API |
| python-dotenv | latest | Загрузка .env файлов |
| pytest | latest | Тестирование |
| pytest-asyncio | latest | Async тесты |
| loguru | latest | Логирование |

---

## ✅ Критерии готовности (Definition of Done)

- [ ] Виртуальное окружение создано и активировано
- [ ] fastmcp установлен
- [ ] fast-bitrix24 установлен
- [ ] python-dotenv установлен
- [ ] pytest установлен
- [ ] requirements.txt обновлен
- [ ] Тест импортов проходит

---

## 🧪 Карта тестирования

### Unit (1 шт)
1. **test_imports.py**
   - Что: Проверка импорта всех библиотек
   - Ожидаем: Все ✅

### Manual (1 шт)
1. **Проверка pip list**
   - Что: `pip list | grep -E "fastmcp|fast-bitrix24|dotenv"`
   - Ожидаем: Все библиотеки в списке

---

## ➡️ Следующая задача

После завершения → [03_create_webhook](../03_create_webhook/README.md)
