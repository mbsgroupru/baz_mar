# Спецификация: Tester

**Роль:** Tester  
**Статус:** 🔴 Не начато

---

## 📋 Что нужно проверить

Финальная проверка ФАЗЫ 1 — убедиться что все компоненты работают.

---

## 🧪 Тестовые сценарии

### Тест 1: Репозиторий и окружение

```bash
# Проверить что репозиторий существует
ls bitrix24-mcp/

# Проверить что venv существует
ls bitrix24-mcp/venv/

# Проверить ветку
cd bitrix24-mcp && git branch
```

**Ожидаем:**
- ✅ Папка bitrix24-mcp существует
- ✅ Папка venv существует
- ✅ Ветка feature/email-activities активна

---

### Тест 2: Зависимости

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

python -c "from fastmcp import FastMCP; print('✅ fastmcp')"
python -c "from fast_bitrix24 import Bitrix24Async; print('✅ fast-bitrix24')"
python -c "from dotenv import load_dotenv; print('✅ python-dotenv')"
```

**Ожидаем:** Все 3 импорта успешны

---

### Тест 3: Конфигурация

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp

# Проверить .env
test -f .env && echo "✅ .env существует" || echo "❌ .env не найден"

# Проверить что URL заполнен
grep -q "bitrix24.com" .env && echo "✅ URL заполнен" || echo "❌ URL пустой"

# Проверить .gitignore
grep -q ".env" .gitignore && echo "✅ .env в gitignore" || echo "❌ .env не в gitignore"
```

**Ожидаем:** Все 3 проверки ✅

---

### Тест 4: Подключение к Битрикс24

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate
python test_connection.py
```

**Ожидаем:**
- ✅ Подключение успешно
- ✅ Права доступа получены
- ✅ Email дела найдены

---

## ✅ Критерии приёмки ФАЗЫ 1

| # | Проверка | Статус |
|---|----------|--------|
| 1 | Репозиторий склонирован | ⏳ |
| 2 | Ветка feature/email-activities создана | ⏳ |
| 3 | Виртуальное окружение создано | ⏳ |
| 4 | fastmcp установлен | ⏳ |
| 5 | fast-bitrix24 установлен | ⏳ |
| 6 | python-dotenv установлен | ⏳ |
| 7 | Вебхук создан в Битрикс24 | ⏳ |
| 8 | .env настроен с URL вебхука | ⏳ |
| 9 | .env в .gitignore | ⏳ |
| 10 | Тест подключения проходит | ⏳ |
| 11 | Email дела получены | ⏳ |

**Все 11 пунктов должны быть ✅ для завершения ФАЗЫ 1**

---

## 📊 Итоговый отчёт

После прохождения всех тестов:

```
ФАЗА 1: ПОДГОТОВКА ИНФРАСТРУКТУРЫ
=================================
Статус: 🟢 ЗАВЕРШЕНА

Результаты:
✅ Репозиторий: bitrix24-mcp
✅ Ветка: feature/email-activities
✅ Зависимости: fastmcp, fast-bitrix24, python-dotenv
✅ Вебхук: настроен с правами crm, disk, user
✅ Подключение: работает
✅ Email дела: доступны

➡️ Готово к ФАЗЕ 2: Email инструменты
```
