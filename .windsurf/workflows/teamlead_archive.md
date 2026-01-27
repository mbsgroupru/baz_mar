---
description: Как архивировать выполненную таску (Workflow для Тимлида)
---

# Workflow: Архивация Таски

**Для кого:** Тимлид  
**Когда:** После выполнения таски и проверки отчётов

---

## 📋 Шаги Архивации

### 1. Проверь что таска выполнена

```bash
# Перейди в папку таски
cd tasks/orchestration/_FULL_FINAL/faze5/<task_name>

# Проверь статус в README.md
cat README.md | grep "Статус:"
# Должно быть: **Статус:** ✅ Завершено
```

---

### 2. Прочитай TEST_REPORT.md

```bash
cat TEST_REPORT.md
```

**Что проверять:**
- ✅ Все тесты пройдены?
- ✅ Покрытие ≥ 90%?
- ✅ Вердикт: "ВСЕ ТЕСТЫ ПРОШЛИ"?

---

### 3. Прочитай DOD_AUDIT_REPORT.md

```bash
cat DOD_AUDIT_REPORT.md
```

**Что проверять:**
- ✅ Все проверки пройдены?
- ✅ Оценка ≥ 9/10?
- ✅ Вердикт: "ГОТОВО К АРХИВАЦИИ"?

---

### 4. Проверь чеклист

**Checklist:**
- [ ] README.md: Статус "✅ Завершено"
- [ ] README.md: Все DOD чекбоксы [x]
- [ ] TEST_REPORT.md существует
- [ ] TEST_REPORT.md: Вердикт положительный
- [ ] DOD_AUDIT_REPORT.md существует
- [ ] DOD_AUDIT_REPORT.md: Оценка ≥ 9/10
- [ ] Нет критичных замечаний

---

### 5. Принятие решения

**Если ВСЁ ✅:**

```bash
# Архивируй таску
cd /Users/levon/Downloads/SYN2
mv tasks/orchestration/_FULL_FINAL/faze5/<task_name> \
   tasks/orchestration/_FULL_FINAL/faze5/done/

# Закоммить
git add tasks/orchestration/_FULL_FINAL/faze5/done/<task_name>
git commit -m "docs: Архивирована <task_name>

✅ Проверено Архитектором
✅ Утверждено Тимлидом
📦 Отчёты: TEST_REPORT.md + DOD_AUDIT_REPORT.md"

git push
```

**Если есть замечания:**

1. Сообщи Архитектору о проблемах
2. Укажи что нужно исправить
3. Дождись исправлений
4. Повтори проверку

---

## 📁 Структура После Архивации

```
done/<task_name>/
├── README.md                # ✅ Завершено
├── backend.md
├── TEST_REPORT.md           # История сохранена!
└── DOD_AUDIT_REPORT.md      # История сохранена!
```

**Важно:** Отчёты остаются В ПАПКЕ ТАСКИ!

---

## 🚨 Если возникли проблемы

### Проблема: Отчёты не найдены

```bash
# Проверь наличие отчётов
ls tasks/.../faze5/<task_name>/

# Если TEST_REPORT.md или DOD_AUDIT_REPORT.md отсутствуют:
# 1. Запусти тестирование
python orchestrator/cli.py test <task_name>

# 2. Запусти аудит
python orchestrator/cli.py audit <task_name>
```

---

### Проблема: Аудит не пройден

```bash
# Прочитай замечания аудитора
cat DOD_AUDIT_REPORT.md | grep "❌"

# Сообщи Архитектору о проблемах
# Дождись исправлений
# Запусти аудит снова
python orchestrator/cli.py audit <task_name>
```

---

## 🔗 Интеграция с Оркестратором

### Автоматическая архивация (рекомендуется)

Оркестратор может автоматически архивировать таску после успешного выполнения:

```bash
# Запустить таску с автоматической архивацией
python orchestrator/cli.py run <task_name> --auto-archive

# Оркестратор:
# 1. Выполнит таску
# 2. Создаст TEST_REPORT.md
# 3. Создаст DOD_AUDIT_REPORT.md
# 4. Проверит оба отчёта
# 5. Если всё OK → автоматически переместит в done/
# 6. Создаст коммит
```

### Ручная архивация (если нужна проверка)

Если хочешь сначала проверить отчёты:

```bash
# 1. Запустить таску БЕЗ автоматической архивации
python orchestrator/cli.py run <task_name>

# 2. Проверить отчёты (следуй шагам выше)

# 3. Архивировать вручную
python orchestrator/cli.py archive <task_name>
```

---

## 💡 Best Practices

### Перед архивацией

1. **Всегда проверяй оба отчёта:**
   - TEST_REPORT.md — результаты тестирования
   - DOD_AUDIT_REPORT.md — проверка Definition of Done

2. **Убедись что статус в README:**
   ```markdown
   **Статус:** ✅ Завершено
   ```

3. **Проверь что все файлы на месте:**
   ```bash
   ls -la tasks/orchestration/_FULL_FINAL/faze5/<task_name>/
   ```

### После архивации

1. **Обнови журнал:**
   ```bash
   echo "- ✅ <task_name> архивирована" >> docs/journal.md
   ```

2. **Сообщи команде:**
   - Архитектору: таска готова
   - Разработчикам: можно использовать результаты

3. **Проверь что коммит прошёл:**
   ```bash
   git log --oneline -1
   ```

---

## 📊 Пример Полного Процесса

### Сценарий: Архивируем таску faze5_10_database_setup

```bash
# 1. Перейти в папку таски
cd /Users/levon/Downloads/SYN2/tasks/orchestration/_FULL_FINAL/faze5/faze5_10_database_setup

# 2. Проверить статус
grep "Статус:" README.md
# Вывод: **Статус:** ✅ Завершено

# 3. Проверить TEST_REPORT
grep "Вердикт:" TEST_REPORT.md
# Вывод: **Вердикт:** ✅ ВСЕ ТЕСТЫ ПРОШЛИ

# 4. Проверить DOD_AUDIT_REPORT
grep "Оценка:" DOD_AUDIT_REPORT.md
# Вывод: **Оценка:** 9.5/10 ✅

# 5. Архивировать
cd /Users/levon/Downloads/SYN2
mv tasks/orchestration/_FULL_FINAL/faze5/faze5_10_database_setup \
   tasks/orchestration/_FULL_FINAL/faze5/done/

# 6. Закоммить
git add tasks/orchestration/_FULL_FINAL/faze5/done/faze5_10_database_setup
git commit -m "docs: Архивирована faze5_10_database_setup

✅ Проверено Архитектором
✅ Утверждено Тимлидом
📦 Отчёты: TEST_REPORT.md + DOD_AUDIT_REPORT.md

Тест: 100% пройдены
Аудит: 9.5/10"

# 7. Запушить
git push
```

---

## ❌ Типичные Ошибки

| Ошибка | Решение |
|--------|----------|
| "TEST_REPORT.md не найден" | Запусти `python orchestrator/cli.py test <task_name>` |
| "Оценка аудита < 9/10" | Сообщи Архитектору, попроси исправить |
| "Циклическая зависимость" | Проверь секцию "Зависимости" в README |
| "Коммит не прошёл" | Проверь что git настроен: `git config user.name` |

---

## 📖 Полная Документация

- 📋 **Процесс выполнения:** `docs/processes/TASK_EXECUTION_WORKFLOW.md`
- 📚 **Правила Тимлида:** `.windsurf/rules/roles/teamlead.md`
- 🧰 **Планирование фич:** `.windsurf/workflows/teamlead_planfeature.md`
- 🔗 **Управление зависимостями:** `docs/orchestration/prompts/teamlead.md`
