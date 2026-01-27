# ФАЗА 3: Интеграция с MVP

**Статус:** 🔴 Не начато  
**Время:** 3.5 часа  
**Приоритет:** 🔴 Критический

---

## 📋 Описание

**ЗАЧЕМ:** Подключить MCP сервер к MVP архитектуре — связать получение email из Битрикс24 с ИИ агентами для классификации.

**Затрагивает:** MCP сервер, ИИ Агент №1, MVP архитектура

---

## 🎯 Цель

**1 чёткая цель:** Запустить полную цепочку: Битрикс24 → MCP → ИИ Агент №1 → Классификация email.

---

## 🔗 Зависимости

- **faze1_setup** — подключение к Битрикс24 ✅
- **faze2_email_tools** — инструменты для email ✅

---

## 📁 Структура задач ФАЗЫ 3

```
faze3_integration/
├── README.md                        # Этот файл
├── 01_email_processor/
│   ├── README.md                   # Описание задачи
│   └── backend.md                  # Спецификация Backend
├── 02_ai_agent_mock/
│   ├── README.md
│   └── backend.md
├── 03_integration_tests/
│   ├── README.md
│   └── tester.md                   # Спецификация Tester
└── 04_logging/
    ├── README.md
    └── backend.md
```

---

## 📊 Порядок выполнения

| # | Задача | Роль | Время | Зависимости |
|---|--------|------|-------|-------------|
| 1 | [01_email_processor](01_email_processor/README.md) | Backend | 1 час | faze2 |
| 2 | [02_ai_agent_mock](02_ai_agent_mock/README.md) | Backend | 1 час | 01 |
| 3 | [03_integration_tests](03_integration_tests/README.md) | Tester | 1 час | 01, 02 |
| 4 | [04_logging](04_logging/README.md) | Backend | 30 мин | 01 |

---

## ✅ Критерии Готовности ФАЗЫ 3

- [ ] `EmailProcessor` реализован и работает
- [ ] `AIAgent1` (заглушка) реализован с категориями MAR
- [ ] Полная цепочка: Битрикс24 → MCP → ИИ функционирует
- [ ] Интеграционные тесты проходят (8 тестов)
- [ ] Логирование настроено
- [ ] Код прокомментирован на русском

---

## 📚 Соответствие MAR документации

| Компонент | Документация | Статус |
|-----------|--------------|--------|
| AIAgent1 | `/_docs/MAR/prompt_agent_1.md` | 3 категории MAR |
| Категории | КЛИЕНТСКИЕ, ГОСУДАРСТВЕННЫЕ, ФИНАНСОВЫЕ | ✅ |
| Формат ответа | category, confidence, reason | ✅ |
| Порог уверенности | < 0.7 → ручная проверка | ✅ |

---

## 📊 Архитектура интеграции

```
┌─────────────────┐
│   Битрикс24     │
│  (Email дела)   │
└────────┬────────┘
         │ REST API (вебхук)
         ▼
┌─────────────────┐
│   MCP Server    │
│ (Python/FastMCP)│
│                 │
│ • get_email_activities()
│ • get_email_attachments()
│ • search_email_activities()
└────────┬────────┘
         │ MCP Protocol
         ▼
┌─────────────────┐
│  ИИ Агент №1    │
│ (Классификация) │
│                 │
│ • Анализ темы   │
│ • Анализ текста │
│ • Анализ вложений
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Результат     │
│ • Категория     │
│ • Приоритет     │
│ • Рекомендации  │
└─────────────────┘
```

---

## 📝 Задачи

### 3.1 Подключить MCP к ИИ Агенту №1 (2 часа)

**Что делает:** Создать интеграционный слой между MCP сервером и ИИ агентом

**Код:**
```python
# src/integration/email_processor.py
"""
Интеграция MCP сервера с ИИ Агентом №1
ЗАЧЕМ: Связать получение email из Битрикс24 с классификацией ИИ
"""

import asyncio
from typing import List, Dict, Any
from src.tools.email_tools import (
    get_email_activities,
    get_email_attachments
)

class EmailProcessor:
    """
    Процессор email для интеграции с ИИ агентами
    ЗАЧЕМ: Получает email из Битрикс24 и подготавливает для анализа ИИ
    """
    
    def __init__(self, ai_agent):
        """
        Args:
            ai_agent: Экземпляр ИИ Агента №1 для классификации
        """
        self.ai_agent = ai_agent
    
    async def process_new_emails(
        self,
        date_from: str = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Обработать новые входящие email
        ЗАЧЕМ: Основной метод для получения и классификации email
        
        Args:
            date_from: Дата начала периода
            limit: Максимальное количество email
        
        Returns:
            List[Dict]: Результаты классификации для каждого email
        """
        results = []
        
        # 1. Получить входящие email
        emails_response = await get_email_activities(
            direction="incoming",
            date_from=date_from,
            limit=limit
        )
        
        if not emails_response['success']:
            return [{'error': 'Не удалось получить email'}]
        
        emails = emails_response['activities']
        
        # 2. Обработать каждый email
        for email in emails:
            try:
                # Получить вложения
                attachments_response = await get_email_attachments(
                    activity_id=int(email['ID']),
                    download_content=True
                )
                
                # Подготовить данные для ИИ
                email_data = {
                    'id': email['ID'],
                    'subject': email.get('SUBJECT', ''),
                    'description': email.get('DESCRIPTION', ''),
                    'sender': self._extract_sender(email),
                    'date': email.get('START_TIME', ''),
                    'attachments': attachments_response.get('attachments', [])
                }
                
                # 3. Отправить в ИИ Агент для классификации
                classification = await self.ai_agent.classify_email(email_data)
                
                results.append({
                    'email_id': email['ID'],
                    'subject': email.get('SUBJECT', ''),
                    'classification': classification,
                    'status': 'processed'
                })
                
            except Exception as e:
                results.append({
                    'email_id': email['ID'],
                    'error': str(e),
                    'status': 'failed'
                })
        
        return results
    
    def _extract_sender(self, email: Dict) -> str:
        """Извлечь email отправителя из COMMUNICATIONS"""
        communications = email.get('COMMUNICATIONS', [])
        for comm in communications:
            if comm.get('TYPE') == 'EMAIL':
                return comm.get('VALUE', '')
        return ''


# Пример использования с ИИ Агентом
class AIAgent1:
    """
    ИИ Агент №1 для классификации email
    ЗАЧЕМ: Анализирует email и определяет категорию, приоритет
    """
    
    async def classify_email(self, email_data: Dict) -> Dict:
        """
        Классифицировать email
        
        Args:
            email_data: Данные email (тема, текст, вложения)
        
        Returns:
            Dict: Результат классификации
        """
        # TODO: Интеграция с реальным ИИ (GPT, Claude и т.д.)
        # Пока заглушка для тестирования
        
        subject = email_data.get('subject', '').lower()
        
        # Простая логика классификации для MVP
        if 'заказ' in subject or 'order' in subject:
            category = 'orders'
            priority = 'high'
        elif 'вопрос' in subject or 'question' in subject:
            category = 'support'
            priority = 'medium'
        elif 'счет' in subject or 'invoice' in subject:
            category = 'finance'
            priority = 'high'
        else:
            category = 'general'
            priority = 'low'
        
        return {
            'category': category,
            'priority': priority,
            'confidence': 0.85,
            'recommendations': [
                f'Категория: {category}',
                f'Приоритет: {priority}'
            ]
        }
```

---

### 3.2 Тест полной цепочки (1 час)

**Файл:** `tests/test_integration.py`

```python
# tests/test_integration.py
"""
Интеграционные тесты полной цепочки
ЗАЧЕМ: Проверить что вся цепочка Битрикс24 → MCP → ИИ работает
"""

import pytest
import asyncio
from src.integration.email_processor import EmailProcessor, AIAgent1

@pytest.mark.asyncio
async def test_full_chain():
    """
    Тест: полная цепочка обработки email
    Битрикс24 → MCP → ИИ Агент → Результат
    """
    # Создать ИИ агента
    ai_agent = AIAgent1()
    
    # Создать процессор
    processor = EmailProcessor(ai_agent)
    
    # Обработать email
    results = await processor.process_new_emails(
        date_from="2025-11-01",
        limit=3
    )
    
    # Проверки
    assert len(results) > 0, "Должен быть хотя бы 1 результат"
    
    for result in results:
        if result.get('status') == 'processed':
            assert 'classification' in result
            assert 'category' in result['classification']
            assert 'priority' in result['classification']
            print(f"✅ Email {result['email_id']}: {result['classification']['category']}")
        else:
            print(f"⚠️ Email {result.get('email_id')}: {result.get('error')}")

@pytest.mark.asyncio
async def test_email_with_attachments():
    """
    Тест: обработка email с вложениями
    """
    ai_agent = AIAgent1()
    processor = EmailProcessor(ai_agent)
    
    # Получить email с вложениями
    from src.tools.email_tools import get_email_activities, get_email_attachments
    
    emails = await get_email_activities(direction="incoming", limit=5)
    
    # Найти email с вложениями
    for email in emails.get('activities', []):
        if email.get('FILES'):
            attachments = await get_email_attachments(int(email['ID']))
            
            assert attachments['success'] == True
            print(f"✅ Email {email['ID']} имеет {attachments['count']} вложений")
            break
```

**Запуск:**
```bash
pytest tests/test_integration.py -v
```

---

### 3.3 Обработка ошибок и логирование (1 час)

**Файл:** `src/utils/logger.py`

```python
# src/utils/logger.py
"""
Логирование для MCP сервера
ЗАЧЕМ: Отслеживать работу системы и диагностировать проблемы
"""

import logging
from datetime import datetime

# Настройка логгера
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('logs/mcp_server.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('MCP_Bitrix24')

def log_email_processed(email_id: str, category: str, status: str):
    """Логировать обработку email"""
    logger.info(f"EMAIL_PROCESSED | ID={email_id} | Category={category} | Status={status}")

def log_error(context: str, error: str):
    """Логировать ошибку"""
    logger.error(f"ERROR | Context={context} | Error={error}")

def log_api_call(method: str, params: dict, duration_ms: float):
    """Логировать вызов API Битрикс24"""
    logger.debug(f"API_CALL | Method={method} | Duration={duration_ms}ms")
```

**Обновить EmailProcessor:**
```python
from src.utils.logger import log_email_processed, log_error

# В методе process_new_emails:
try:
    classification = await self.ai_agent.classify_email(email_data)
    log_email_processed(
        email['ID'],
        classification['category'],
        'success'
    )
except Exception as e:
    log_error(f"process_email_{email['ID']}", str(e))
```

---

## ✅ Критерии готовности ФАЗЫ 3

- [ ] `EmailProcessor` реализован и работает
- [ ] Интеграция с `AIAgent1` работает
- [ ] Полная цепочка: Битрикс24 → MCP → ИИ функционирует
- [ ] Интеграционные тесты проходят
- [ ] Логирование настроено
- [ ] Ошибки обрабатываются корректно
- [ ] Документация обновлена

---

## 🎯 Результат ФАЗЫ 3

После завершения этой фазы система будет:

1. **Получать** входящие email из Битрикс24 по фильтрам
2. **Извлекать** вложения из email
3. **Передавать** данные в ИИ Агент №1
4. **Классифицировать** email по категориям и приоритетам
5. **Логировать** все операции

---

## 🚀 Пример запуска

```python
# main.py
import asyncio
from src.integration.email_processor import EmailProcessor, AIAgent1

async def main():
    """Запуск обработки email"""
    
    # Инициализация
    ai_agent = AIAgent1()
    processor = EmailProcessor(ai_agent)
    
    # Обработать новые email за сегодня
    results = await processor.process_new_emails(
        date_from="2025-11-28",
        limit=10
    )
    
    # Вывести результаты
    print(f"\n📧 Обработано email: {len(results)}")
    for r in results:
        if r['status'] == 'processed':
            print(f"  ✅ {r['subject'][:50]}... → {r['classification']['category']}")
        else:
            print(f"  ❌ {r.get('email_id')}: {r.get('error')}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## ➡️ После ФАЗЫ 3

**MVP готов!** Можно:
1. Подключить реальный ИИ (GPT-4, Claude) вместо заглушки
2. Добавить сохранение результатов в Битрикс24
3. Настроить автоматический запуск по расписанию
4. Перейти к ФАЗЕ 4 (оптимизация)
