# Таска 1.5: Тест подключения к Битрикс24

**Статус:** 🔴 Не начато  
**Время:** 30 мин  
**Приоритет:** 🔴 Критический  
**Роль:** Backend

---

## 📋 Описание

**ЗАЧЕМ:** Проверить что MCP сервер успешно подключается к Битрикс24 и может получать данные — финальная проверка ФАЗЫ 1.

**Затрагивает:** MCP сервер, Битрикс24 API

---

## 🎯 Цель

**1 чёткая цель:** Убедиться, что подключение к Битрикс24 работает и можно получить email дела.

---

## 🔗 Зависимости

- **04_setup_env** — .env должен быть настроен

---

## 📝 Требования

### 1. Создать скрипт тестирования

**Файл:** `test_connection.py`

```python
"""
Тест подключения к Битрикс24
ЗАЧЕМ: Проверить что вебхук работает и есть доступ к email делам
"""

import os
import asyncio
from dotenv import load_dotenv
from fast_bitrix24 import Bitrix24Async

# Загрузить переменные окружения
load_dotenv()


async def test_connection():
    """
    Тест 1: Базовое подключение
    ЗАЧЕМ: Проверить что вебхук валидный
    """
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    
    if not webhook_url:
        print("❌ ОШИБКА: BITRIX24_WEBHOOK_URL не найден в .env")
        return False
    
    print(f"🔗 Подключение к Битрикс24...")
    print(f"   URL: {webhook_url.split('/rest/')[0]}...")
    
    try:
        b24 = Bitrix24Async(webhook_url)
        
        # Тест app.info
        app_info = await b24.call('app.info')
        result = app_info.get('result', {})
        
        print(f"✅ Подключение успешно!")
        print(f"   Статус: {result.get('STATUS', 'unknown')}")
        print(f"   Права: {result.get('SCOPE', [])}")
        
        return True
        
    except Exception as e:
        print(f"❌ ОШИБКА подключения: {e}")
        return False


async def test_crm_access():
    """
    Тест 2: Доступ к CRM
    ЗАЧЕМ: Проверить права на чтение CRM данных
    """
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    b24 = Bitrix24Async(webhook_url)
    
    print(f"\n📊 Проверка доступа к CRM...")
    
    try:
        # Получить количество сделок
        deals = await b24.call('crm.deal.list', {
            'select': ['ID'],
            'start': 0
        })
        deal_count = len(deals.get('result', []))
        print(f"✅ Доступ к сделкам: {deal_count} найдено")
        
        # Получить количество контактов
        contacts = await b24.call('crm.contact.list', {
            'select': ['ID'],
            'start': 0
        })
        contact_count = len(contacts.get('result', []))
        print(f"✅ Доступ к контактам: {contact_count} найдено")
        
        return True
        
    except Exception as e:
        print(f"❌ ОШИБКА доступа к CRM: {e}")
        return False


async def test_email_activities():
    """
    Тест 3: Доступ к email делам
    ЗАЧЕМ: Проверить что можем получать email (TYPE_ID=4)
    """
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    b24 = Bitrix24Async(webhook_url)
    
    print(f"\n📧 Проверка доступа к email делам...")
    
    try:
        # Получить email дела (TYPE_ID=4)
        activities = await b24.call('crm.activity.list', {
            'filter': {'TYPE_ID': 4},  # Только email
            'select': ['ID', 'SUBJECT', 'DIRECTION', 'OWNER_TYPE_ID', 'OWNER_ID'],
            'order': {'ID': 'DESC'},
            'start': 0
        })
        
        emails = activities.get('result', [])
        total = activities.get('total', len(emails))
        
        print(f"✅ Доступ к email делам: {len(emails)} получено (всего: {total})")
        
        # Показать первые 3 email
        if emails:
            print(f"\n📋 Примеры email:")
            for i, email in enumerate(emails[:3]):
                direction = "📥 Входящий" if email.get('DIRECTION') == '1' else "📤 Исходящий"
                subject = email.get('SUBJECT', 'Без темы')[:50]
                owner_type = {
                    '1': 'Лид',
                    '2': 'Сделка', 
                    '3': 'Контакт',
                    '4': 'Компания'
                }.get(str(email.get('OWNER_TYPE_ID', '')), 'Неизвестно')
                
                print(f"   {i+1}. {direction} | {subject}...")
                print(f"      Привязан к: {owner_type} (ID: {email.get('OWNER_ID')})")
        else:
            print(f"⚠️ Email дела не найдены. Убедитесь, что в Битрикс24 есть email.")
        
        return True
        
    except Exception as e:
        print(f"❌ ОШИБКА доступа к email: {e}")
        return False


async def test_disk_access():
    """
    Тест 4: Доступ к файлам (для вложений)
    ЗАЧЕМ: Проверить права на чтение файлов
    """
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    b24 = Bitrix24Async(webhook_url)
    
    print(f"\n📁 Проверка доступа к файлам...")
    
    try:
        # Получить информацию о хранилище
        storage = await b24.call('disk.storage.getlist', {})
        storages = storage.get('result', [])
        
        print(f"✅ Доступ к диску: {len(storages)} хранилищ найдено")
        
        return True
        
    except Exception as e:
        print(f"❌ ОШИБКА доступа к диску: {e}")
        return False


async def run_all_tests():
    """Запустить все тесты"""
    print("=" * 60)
    print("🧪 ТЕСТИРОВАНИЕ ПОДКЛЮЧЕНИЯ К БИТРИКС24")
    print("=" * 60)
    
    results = {
        'connection': await test_connection(),
        'crm': await test_crm_access(),
        'email': await test_email_activities(),
        'disk': await test_disk_access()
    }
    
    print("\n" + "=" * 60)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"   {test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("🎉 ВСЕ ТЕСТЫ ПРОШЛИ! ФАЗА 1 ЗАВЕРШЕНА!")
        print("\n➡️ Можно переходить к ФАЗЕ 2: Email инструменты")
    else:
        print("⚠️ Некоторые тесты не прошли. Проверьте:")
        print("   1. URL вебхука в .env")
        print("   2. Права доступа вебхука в Битрикс24")
        print("   3. Наличие данных в CRM")
    
    return all_passed


if __name__ == "__main__":
    asyncio.run(run_all_tests())
```

### 2. Запустить тесты

```bash
cd bitrix24-mcp
source venv/bin/activate
python test_connection.py
```

### 3. Ожидаемый результат

```
============================================================
🧪 ТЕСТИРОВАНИЕ ПОДКЛЮЧЕНИЯ К БИТРИКС24
============================================================
🔗 Подключение к Битрикс24...
   URL: https://your-domain.bitrix24.com...
✅ Подключение успешно!
   Статус: L
   Права: ['crm', 'disk', 'user']

📊 Проверка доступа к CRM...
✅ Доступ к сделкам: 50 найдено
✅ Доступ к контактам: 50 найдено

📧 Проверка доступа к email делам...
✅ Доступ к email делам: 50 получено (всего: 234)

📋 Примеры email:
   1. 📥 Входящий | Re: Заказ №123...
      Привязан к: Сделка (ID: 456)
   2. 📤 Исходящий | Коммерческое предложение...
      Привязан к: Контакт (ID: 789)

📁 Проверка доступа к файлам...
✅ Доступ к диску: 3 хранилищ найдено

============================================================
📊 РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ
============================================================
   connection: ✅ PASSED
   crm: ✅ PASSED
   email: ✅ PASSED
   disk: ✅ PASSED
============================================================
🎉 ВСЕ ТЕСТЫ ПРОШЛИ! ФАЗА 1 ЗАВЕРШЕНА!

➡️ Можно переходить к ФАЗЕ 2: Email инструменты
```

---

## 🚨 Возможные проблемы

### Проблема: "BITRIX24_WEBHOOK_URL не найден"
**Решение:** Проверить файл .env и наличие переменной

### Проблема: "Ошибка авторизации"
**Решение:** 
- Проверить URL вебхука
- Проверить что вебхук не удалён в Битрикс24

### Проблема: "Нет доступа к CRM"
**Решение:** Добавить права `crm` в вебхук

### Проблема: "Email дела не найдены"
**Решение:** 
- Убедиться что в Битрикс24 есть email дела
- Проверить права `crm.activity`

---

## ✅ Критерии готовности (Definition of Done)

- [ ] Скрипт test_connection.py создан
- [ ] Тест подключения (connection) проходит
- [ ] Тест доступа к CRM проходит
- [ ] Тест доступа к email делам проходит
- [ ] Тест доступа к файлам проходит
- [ ] Все 4 теста показывают ✅ PASSED

---

## 🧪 Карта тестирования

### Integration (4 шт)
1. **test_connection** — базовое подключение
2. **test_crm_access** — доступ к CRM
3. **test_email_activities** — доступ к email делам
4. **test_disk_access** — доступ к файлам

### Manual (1 шт)
1. **Визуальная проверка**
   - Что: Запустить test_connection.py
   - Ожидаем: Все тесты ✅ PASSED

---

## 🎉 Завершение ФАЗЫ 1

После успешного прохождения всех тестов:

1. ✅ ФАЗА 1 завершена
2. ➡️ Переходим к [ФАЗА 2: Email инструменты](../../faze2_email_tools/README.md)

---

## 📚 Связанные файлы

- `test_connection.py` — скрипт тестирования
- `.env` — конфигурация
- `requirements.txt` — зависимости
