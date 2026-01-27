# 📝 Шаблоны Задач

**Версия:** 2.0 | **Дата:** 2025-12-03

---

## README.md — Главный файл

```markdown
# Название Задачи

**Статус:** 🔴 Не начато  
**Роли:** Backend, Tester  
**Время:** ~2 часа

## 📋 Описание

Краткое описание (1-2 предложения).

**ЗАЧЕМ:** Бизнес-ценность  
**Затрагивает:** `backend/app/api/`, `tests/`

## 🎯 Цель

Одна конкретная цель (проверяемая).

## ✅ Критерии Готовности (DOD)

- [ ] Эндпоинт создан и работает
- [ ] Тесты написаны и проходят
- [ ] Код прокомментирован
- [ ] Документация обновлена

## Зависимости

- task_01_database (если есть)
```

---

## backend.md — Для Backend

```markdown
# Backend: Название

**Статус:** 🔴 Не начато

## 📋 Что сделать

1. Создать эндпоинт POST /api/resource
2. Добавить валидацию
3. Написать тесты

## 📁 Файлы для создания

### 1. `backend/app/api/resource.py`

```python
"""
API для работы с ресурсами
ЗАЧЕМ: Предоставить CRUD операции для фронтенда
"""

from fastapi import APIRouter

router = APIRouter()

@router.post("/resource")
async def create_resource(data: ResourceCreate):
    """Создание нового ресурса"""
    # Валидация входных данных
    # ЗАЧЕМ: Безопасность и корректность
    pass
```

## 🧪 Тесты

- test_create_resource_success
- test_create_resource_invalid_data
- test_create_resource_duplicate

## ✅ Критерии

- [ ] Эндпоинт возвращает 201 при успехе
- [ ] Эндпоинт возвращает 400 при ошибке
- [ ] Покрытие ≥ 90%
```

---

## frontend.md — Для Frontend

```markdown
# Frontend: Название

**Статус:** 🔴 Не начато

## 📋 Что сделать

1. Создать компонент ResourceForm
2. Интегрировать с API
3. Добавить валидацию на клиенте

## 📁 Файлы для создания

### 1. `client/src/components/ResourceForm.tsx`

```typescript
/**
 * Форма создания ресурса
 * ЗАЧЕМ: UI для пользователя
 */

interface Props {
  onSubmit: (data: Resource) => void
}

export const ResourceForm: React.FC<Props> = ({ onSubmit }) => {
  // Состояние формы
  const [data, setData] = useState<Resource>()
  
  return (
    <form onSubmit={() => onSubmit(data)}>
      {/* Поля формы */}
    </form>
  )
}
```

## ✅ Критерии

- [ ] Форма отправляет данные
- [ ] Показывается ошибка при невалидных данных
- [ ] UI соответствует дизайну
```

---

## logic.md — Для бизнес-логики

```markdown
# Logic: Название

**Статус:** 🔴 Не начато

## 📋 Что сделать

1. Реализовать функцию расчёта
2. Добавить валидацию
3. Написать unit-тесты

## 📁 Файлы для создания

### 1. `core/calculations.py`

```python
"""
Расчёты для опционных стратегий
ЗАЧЕМ: Бизнес-логика без side effects
"""

def calculate_pnl(price: float, strike: float, premium: float) -> float:
    """
    Расчёт P&L для опциона
    ЗАЧЕМ: Визуализация прибыли/убытка
    """
    # Pure function - без side effects
    return max(0, price - strike) - premium
```

## ✅ Критерии

- [ ] Функции pure (без side effects)
- [ ] Все входы типизированы
- [ ] Покрытие ≥ 90%
```

---

## tester.md — Для тестирования

```markdown
# Tester: Название

**Статус:** 🔴 Не начато

## 🧪 План тестирования

### Unit тесты
1. test_calculation_positive
2. test_calculation_negative
3. test_calculation_edge_cases

### Integration тесты
1. test_api_endpoint_success
2. test_api_endpoint_error

### Manual тесты
1. Проверить UI в браузере
2. Проверить обработку ошибок

## ✅ Критерии приёмки

- [ ] Все тесты проходят
- [ ] Покрытие ≥ 90%
- [ ] Нет критичных багов
- [ ] E2E сценарий работает
```

---

**Подробнее:** `tasks/TASK_TEMPLATE.md`
