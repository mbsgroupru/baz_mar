# Спецификация: Backend

**Роль:** Backend  
**Статус:** 🔴 Не начато

---

## 📋 Что нужно сделать

1. Создать скрипт test_connection.py
2. Запустить тесты подключения
3. Проверить доступ к email делам
4. Убедиться что ФАЗА 1 завершена

---

## 📁 Файлы для создания

- `bitrix24-mcp/test_connection.py` — скрипт тестирования

---

## 🔧 Код test_connection.py

```python
"""
Тест подключения к Битрикс24
ЗАЧЕМ: Проверить что вебхук работает и есть доступ к email делам
"""

import os
import asyncio
from dotenv import load_dotenv
from fast_bitrix24 import Bitrix24Async

load_dotenv()


async def test_connection():
    """Тест 1: Базовое подключение"""
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    
    if not webhook_url:
        print("❌ BITRIX24_WEBHOOK_URL не найден в .env")
        return False
    
    print(f"🔗 Подключение к Битрикс24...")
    
    try:
        b24 = Bitrix24Async(webhook_url)
        app_info = await b24.call('app.info')
        result = app_info.get('result', {})
        
        print(f"✅ Подключение успешно!")
        print(f"   Права: {result.get('SCOPE', [])}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


async def test_email_activities():
    """Тест 2: Доступ к email делам"""
    webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')
    b24 = Bitrix24Async(webhook_url)
    
    print(f"\n📧 Проверка email дел...")
    
    try:
        activities = await b24.call('crm.activity.list', {
            'filter': {'TYPE_ID': 4},
            'select': ['ID', 'SUBJECT', 'DIRECTION', 'OWNER_TYPE_ID', 'OWNER_ID'],
            'order': {'ID': 'DESC'},
            'start': 0
        })
        
        emails = activities.get('result', [])
        print(f"✅ Найдено email: {len(emails)}")
        
        if emails:
            for i, email in enumerate(emails[:3]):
                direction = "📥" if email.get('DIRECTION') == '1' else "📤"
                owner_type = {'1': 'Лид', '2': 'Сделка', '3': 'Контакт', '4': 'Компания'}.get(
                    str(email.get('OWNER_TYPE_ID', '')), '?'
                )
                print(f"   {i+1}. {direction} {email.get('SUBJECT', 'Без темы')[:40]}...")
                print(f"      → {owner_type} (ID: {email.get('OWNER_ID')})")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False


async def main():
    print("=" * 50)
    print("🧪 ТЕСТ ПОДКЛЮЧЕНИЯ К БИТРИКС24")
    print("=" * 50)
    
    r1 = await test_connection()
    r2 = await test_email_activities()
    
    print("\n" + "=" * 50)
    if r1 and r2:
        print("🎉 ВСЕ ТЕСТЫ ПРОШЛИ! ФАЗА 1 ЗАВЕРШЕНА!")
        print("➡️ Можно переходить к ФАЗЕ 2")
    else:
        print("⚠️ Есть проблемы. Проверьте настройки.")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🔧 Команды для выполнения

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

# Запустить тест
python test_connection.py
```

---

## ✅ Критерии приёмки

- [ ] test_connection.py создан
- [ ] Тест подключения проходит (✅)
- [ ] Тест email дел проходит (✅)
- [ ] Видны примеры email с привязкой к сущностям

---

## 🧪 Ожидаемый результат

```
==================================================
🧪 ТЕСТ ПОДКЛЮЧЕНИЯ К БИТРИКС24
==================================================
🔗 Подключение к Битрикс24...
✅ Подключение успешно!
   Права: ['crm', 'disk', 'user']

📧 Проверка email дел...
✅ Найдено email: 50
   1. 📥 Re: Заказ №123...
      → Сделка (ID: 456)
   2. 📤 Коммерческое предложение...
      → Контакт (ID: 789)

==================================================
🎉 ВСЕ ТЕСТЫ ПРОШЛИ! ФАЗА 1 ЗАВЕРШЕНА!
➡️ Можно переходить к ФАЗЕ 2
==================================================
```
