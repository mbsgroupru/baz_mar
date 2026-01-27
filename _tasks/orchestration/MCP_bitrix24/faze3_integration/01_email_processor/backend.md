# Backend: EmailProcessor

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Создать класс для обработки email и интеграции с ИИ агентом.

---

## 📁 ФАЙЛЫ ДЛЯ СОЗДАНИЯ

⚠️ **СОЗДАЙ ЭТОТ ФАЙЛ:**

### 1. `bitrix24-mcp/src/integration/email_processor.py` (~120 строк)

```python
"""
Интеграция MCP сервера с ИИ Агентом
ЗАЧЕМ: Связать получение email из Битрикс24 с классификацией ИИ
Затрагивает: email_tools.py, ИИ агент
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import List, Dict, Any, Protocol
from tools.email_tools import (
    get_email_activities,
    get_email_attachments,
    get_email_owner_info,
    enrich_email_with_owner
)


class AIAgentProtocol(Protocol):
    """
    Протокол для ИИ агента
    ЗАЧЕМ: Определить интерфейс для любого ИИ агента
    """
    async def classify_email(self, email_data: Dict) -> Dict:
        """Классифицировать email"""
        ...


class EmailProcessor:
    """
    Процессор email для интеграции с ИИ агентами
    ЗАЧЕМ: Получает email из Битрикс24 и подготавливает для анализа ИИ
    """
    
    def __init__(self, ai_agent: AIAgentProtocol):
        """
        Args:
            ai_agent: Экземпляр ИИ агента для классификации
        """
        self.ai_agent = ai_agent
    
    async def process_new_emails(
        self,
        direction: str = "incoming",
        date_from: str = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Обработать новые email
        ЗАЧЕМ: Основной метод для получения и классификации email
        
        Args:
            direction: Направление (incoming/outgoing/all)
            date_from: Дата начала периода (YYYY-MM-DD)
            limit: Максимальное количество email
        
        Returns:
            List[Dict]: Результаты классификации для каждого email
        """
        results = []
        
        # 1. Получить email из Битрикс24
        # ЗАЧЕМ: Получить список email для обработки
        emails_response = await get_email_activities(
            direction=direction,
            date_from=date_from,
            limit=limit
        )
        
        if not emails_response['success']:
            return [{'error': emails_response.get('error', 'Не удалось получить email')}]
        
        emails = emails_response['activities']
        
        # 2. Обработать каждый email
        for email in emails:
            result = await self._process_single_email(email)
            results.append(result)
        
        return results
    
    async def _process_single_email(self, email: Dict) -> Dict:
        """
        Обработать один email
        ЗАЧЕМ: Собрать всю информацию и отправить в ИИ
        """
        email_id = email.get('ID', 'unknown')
        
        try:
            # 1. Обогатить информацией о владельце
            # ЗАЧЕМ: Добавить контекст о связанной сделке/компании
            enriched_email = await enrich_email_with_owner(email)
            
            # 2. Получить вложения
            # ЗАЧЕМ: Вложения могут содержать важную информацию
            attachments_response = await get_email_attachments(int(email_id))
            
            # 3. Подготовить данные для ИИ
            # ЗАЧЕМ: Унифицированный формат для классификации
            email_data = {
                'id': email_id,
                'subject': email.get('SUBJECT', ''),
                'body': email.get('DESCRIPTION', ''),
                'direction': 'incoming' if email.get('DIRECTION') == '1' else 'outgoing',
                'date': email.get('START_TIME', ''),
                'responsible_id': email.get('RESPONSIBLE_ID'),
                'owner_info': enriched_email.get('owner_info', {}),
                'attachments_count': attachments_response.get('count', 0),
                'attachments': attachments_response.get('attachments', [])
            }
            
            # 4. Отправить в ИИ агент для классификации
            # ЗАЧЕМ: Получить категорию и приоритет
            classification = await self.ai_agent.classify_email(email_data)
            
            return {
                'email_id': email_id,
                'subject': email.get('SUBJECT', ''),
                'classification': classification,
                'status': 'processed'
            }
            
        except Exception as e:
            return {
                'email_id': email_id,
                'error': str(e),
                'status': 'failed'
            }
```

### 2. `bitrix24-mcp/src/integration/__init__.py`

```python
"""
Интеграционный слой MCP сервера
ЗАЧЕМ: Экспорт классов интеграции
"""

from .email_processor import EmailProcessor

__all__ = ['EmailProcessor']
```

---

## 🧪 Проверка

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

python -c "
import asyncio
import sys
sys.path.insert(0, 'src')
from integration.email_processor import EmailProcessor

# Простой мок ИИ агента
class MockAI:
    async def classify_email(self, data):
        return {'category': 'test', 'priority': 'medium'}

async def test():
    processor = EmailProcessor(MockAI())
    results = await processor.process_new_emails(limit=2)
    print(f'Обработано: {len(results)}')
    for r in results:
        print(f'  {r[\"status\"]}: {r.get(\"subject\", \"\")[:40]}...')

asyncio.run(test())
"
```

---

## ✅ Критерии приёмки

- [ ] Файл `src/integration/email_processor.py` создан
- [ ] Класс `EmailProcessor` работает
- [ ] Метод `process_new_emails()` возвращает результаты
- [ ] Код прокомментирован на русском
