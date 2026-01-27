# 🚀 Быстрый старт - 5 минут

## Шаг 1: Установка (1 минута)

```bash
cd bitrix24-mcp

# Создать виртуальное окружение
python3 -m venv venv

# Активировать
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate     # Windows

# Установить зависимости
pip install -r requirements.txt
```

---

## Шаг 2: Настройка вебхука в Битрикс24 (2 минуты)

1. Откройте ваш портал Битрикс24
2. Перейдите: **Приложения → Вебхуки**
3. Нажмите **"Добавить входящий вебхук"**
4. Выберите права:
   - ✅ **crm** (доступ к CRM)
   - ✅ **disk** (доступ к файлам)
   - ✅ **activity** (доступ к делам)
5. Нажмите **"Сохранить"**
6. Скопируйте URL вебхука (формат: `https://your-domain.bitrix24.com/rest/123/abc123def456/`)

---

## Шаг 3: Настройка .env (30 секунд)

```bash
# Создать .env из шаблона
cp .env.example .env

# Отредактировать .env (вставить ваш вебхук URL)
nano .env
# или
vim .env
# или откройте в любом редакторе
```

Содержимое `.env`:
```env
BITRIX24_WEBHOOK_URL=https://your-domain.bitrix24.com/rest/123/abc123def456/
LOG_LEVEL=INFO
```

**⚠️ ВАЖНО:** Замените URL на ваш реальный вебхук!

---

## Шаг 4: Проверка подключения (30 секунд)

```bash
python test_connection.py
```

**Ожидаемый результат:**
```
🔍 Проверка подключения к Битрикс24...

✅ Вебхук URL найден: https://your-domain.bitrix24.com/rest/...

📡 Тест 1: Подключение к порталу...
✅ Подключение успешно!

📧 Тест 2: Получение email дел...
✅ Найдено email дел: 42

📬 Последние email:
   1. 📥 Входящее | ID: 1634362 | Заказ шлифовальных кругов
   2. 📤 Исходящее | ID: 1634361 | Re: Коммерческое предложение
   3. 📥 Входящее | ID: 1634360 | Вопрос по счету

📎 Тест 3: Проверка прав на файлы...
✅ Доступ к файлам (disk) есть

============================================================
🎉 Все проверки пройдены!
============================================================

✨ Готово к использованию!
📝 Запустите тесты: pytest tests/test_email_tools.py -v
```

---

## Шаг 5: Запуск тестов (1 минута)

```bash
# Все тесты
pytest tests/test_email_tools.py -v

# С выводом print
pytest tests/test_email_tools.py -v -s

# Конкретный тест
pytest tests/test_email_tools.py::test_get_email_activities_incoming -v
```

---

## ✅ Готово!

Теперь можно использовать MCP инструменты:

```python
from src.tools.email_tools import get_email_activities

# Получить входящие email за сегодня
result = await get_email_activities(
    direction="incoming",
    date_from="2025-12-08",
    limit=10
)

print(f"Найдено: {result['count']} email")
```

---

## 🐛 Проблемы?

### ❌ "BITRIX24_WEBHOOK_URL не найден"
→ Создайте файл `.env` и добавьте вебхук URL

### ❌ "Ошибка авторизации"
→ Проверьте правильность URL вебхука и права доступа

### ❌ "Нет email для тестирования"
→ Создайте тестовое email дело в Битрикс24

---

## 📚 Дальше

- [README.md](README.md) - Полная документация
- [tests/test_email_tools.py](tests/test_email_tools.py) - Примеры использования
- [src/tools/email_tools.py](src/tools/email_tools.py) - Исходный код

**Следующий шаг:** ФАЗА 3 - Интеграция с ИИ агентами
