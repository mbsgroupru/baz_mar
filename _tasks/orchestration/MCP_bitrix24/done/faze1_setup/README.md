# ФАЗА 1: Подготовка инфраструктуры

**Статус:** 🔴 Не начато  
**Время:** 2 часа  
**Приоритет:** 🔴 Критический

---

## 📋 Описание

**ЗАЧЕМ:** Подготовить базовую инфраструктуру для MCP сервера — форк репозитория, установка зависимостей, создание вебхука в Битрикс24 и проверка подключения.

**Затрагивает:** Локальное окружение, Битрикс24 портал

---

## 🎯 Цель

**1 чёткая цель:** Настроить рабочее окружение и подключиться к Битрикс24 через вебхук.

---

## 📁 Структура задач ФАЗЫ 1

```
faze1_setup/
├── README.md                    # Этот файл
├── 01_fork_repo/
│   └── README.md               # Форк репозитория (15 мин)
├── 02_install_deps/
│   └── README.md               # Установка зависимостей (15 мин)
├── 03_create_webhook/
│   └── README.md               # Создание вебхука (30 мин) ⚡
├── 04_setup_env/
│   └── README.md               # Настройка .env (10 мин)
└── 05_test_connection/
    └── README.md               # Тест подключения (30 мин)
```

---

## 📊 Порядок выполнения

| # | Задача | Время | Зависимости |
|---|--------|-------|-------------|
| 1 | [01_fork_repo](01_fork_repo/README.md) | 15 мин | — |
| 2 | [02_install_deps](02_install_deps/README.md) | 15 мин | 01 |
| 3 | [03_create_webhook](03_create_webhook/README.md) | 30 мин | 02 |
| 4 | [04_setup_env](04_setup_env/README.md) | 10 мин | 03 |
| 5 | [05_test_connection](05_test_connection/README.md) | 30 мин | 04 |

---

## 📝 Задачи

### 1.1 Форк репозитория (15 мин)
```bash
# Клонировать базовый MCP сервер
git clone https://github.com/kartochka/bitrix24-mcp.git
cd bitrix24-mcp

# Или создать свой репозиторий на базе
```

**Результат:** Локальная копия репозитория готова

---

### 1.2 Установка зависимостей (15 мин)
```bash
# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # macOS/Linux

# Установить зависимости
pip install fastmcp fast-bitrix24 python-dotenv
```

**Результат:** Все зависимости установлены

---

### 1.3 Создание вебхука в Битрикс24 (30 мин) ⚡ ТОЧКА ПОДКЛЮЧЕНИЯ

**Шаги:**
1. Войти в Битрикс24 портал
2. Перейти: **Приложения → Вебхуки**
3. Нажать **"Добавить входящий вебхук"**
4. Выбрать права:
   - ✅ `crm` — доступ к CRM (контакты, сделки, дела)
   - ✅ `disk` — доступ к файлам (вложения)
   - ✅ `activity` — доступ к делам (email)
5. Сохранить и скопировать URL вебхука

**Формат URL:**
```
https://your-domain.bitrix24.com/rest/USER_ID/WEBHOOK_CODE/
```

**Результат:** Вебхук создан с необходимыми правами

---

### 1.4 Настройка .env (10 мин)
```bash
# Создать файл .env
touch .env
```

**Содержимое .env:**
```env
# Битрикс24 вебхук URL
BITRIX24_WEBHOOK_URL=https://your-domain.bitrix24.com/rest/123/abc123def456/

# Опционально: настройки логирования
LOG_LEVEL=INFO
```

**⚠️ ВАЖНО:** Файл `.env` должен быть в `.gitignore`!

**Результат:** Конфигурация готова

---

### 1.5 Тест подключения (30 мин)
```python
# test_connection.py
import os
import asyncio
from dotenv import load_dotenv
from fast_bitrix24 import Bitrix24Async

load_dotenv()

async def test_connection():
    """Тест подключения к Битрикс24"""
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    
    if not webhook_url:
        print("❌ BITRIX24_WEBHOOK_URL не найден в .env")
        return False
    
    try:
        b24 = Bitrix24Async(webhook_url)
        
        # Тест 1: Получить информацию о приложении
        app_info = await b24.call('app.info')
        print(f"✅ Подключение успешно!")
        print(f"   Портал: {app_info.get('result', {})}")
        
        # Тест 2: Получить 1 email дело
        activities = await b24.call('crm.activity.list', {
            'filter': {'TYPE_ID': 4},  # Только email
            'select': ['ID', 'SUBJECT', 'DIRECTION'],
            'start': 0
        })
        
        count = len(activities.get('result', []))
        print(f"✅ Найдено email дел: {count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_connection())
```

**Запуск:**
```bash
python test_connection.py
```

**Ожидаемый результат:**
```
✅ Подключение успешно!
   Портал: {...}
✅ Найдено email дел: N
```

---

## ✅ Критерии готовности ФАЗЫ 1

- [ ] Репозиторий склонирован локально
- [ ] Виртуальное окружение создано
- [ ] Зависимости установлены (fastmcp, fast-bitrix24)
- [ ] Вебхук создан в Битрикс24 с правами: crm, disk, activity
- [ ] Файл .env настроен с BITRIX24_WEBHOOK_URL
- [ ] Тест подключения успешен (test_connection.py)
- [ ] Получен хотя бы 1 email из Битрикс24

---

## 🚨 Возможные проблемы

### Проблема: "Ошибка авторизации"
**Решение:** Проверить URL вебхука, права доступа

### Проблема: "Нет email дел"
**Решение:** Убедиться что в Битрикс24 есть email дела (TYPE_ID=4)

### Проблема: "fast-bitrix24 не устанавливается"
**Решение:** `pip install --upgrade pip` и повторить

---

## 🔗 Зависимости

- Нет (первая фаза)

---

## ➡️ Следующая фаза

После завершения ФАЗЫ 1 → переходим к [ФАЗА 2: Email инструменты](../faze2_email_tools/README.md)
