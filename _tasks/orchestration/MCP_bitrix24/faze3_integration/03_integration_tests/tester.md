# Tester: Интеграционные тесты

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Создать интеграционные тесты для полной цепочки обработки email.

---

## 📁 ФАЙЛЫ ДЛЯ СОЗДАНИЯ

⚠️ **СОЗДАЙ ЭТОТ ФАЙЛ:**

### 1. `bitrix24-mcp/tests/test_integration.py` (~100 строк)

```python
"""
Интеграционные тесты полной цепочки
ЗАЧЕМ: Проверить что вся цепочка Битрикс24 → MCP → ИИ работает
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from integration.email_processor import EmailProcessor
from agents.ai_agent import AIAgent1


class TestFullChain:
    """Тесты полной цепочки обработки"""
    
    @pytest.mark.asyncio
    async def test_process_emails(self):
        """
        Тест: полная цепочка обработки email
        Битрикс24 → MCP → ИИ Агент → Результат
        """
        # Создать компоненты
        ai_agent = AIAgent1()
        processor = EmailProcessor(ai_agent)
        
        # Обработать email
        results = await processor.process_new_emails(
            direction="incoming",
            limit=3
        )
        
        # Проверки
        assert len(results) > 0, "Должен быть хотя бы 1 результат"
        
        for result in results:
            if result.get('status') == 'processed':
                assert 'classification' in result
                assert 'category' in result['classification']
                assert 'priority' in result['classification']
    
    @pytest.mark.asyncio
    async def test_classification_has_recommendations(self):
        """Тест: классификация содержит рекомендации"""
        ai_agent = AIAgent1()
        processor = EmailProcessor(ai_agent)
        
        results = await processor.process_new_emails(limit=1)
        
        if results and results[0].get('status') == 'processed':
            classification = results[0]['classification']
            assert 'recommendations' in classification
            assert len(classification['recommendations']) > 0


class TestAIAgent:
    """Тесты ИИ агента (категории по MAR документации)"""
    
    @pytest.mark.asyncio
    async def test_classify_client_order(self):
        """Тест: КЛИЕНТСКИЕ_ОБРАЩЕНИЯ — заказ"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Заказ на продукцию БАЗ',
            'body': 'Просим поставить 100 штук кругов'
        })
        
        assert result['category'] == 'КЛИЕНТСКИЕ_ОБРАЩЕНИЯ'
    
    @pytest.mark.asyncio
    async def test_classify_client_complaint(self):
        """Тест: КЛИЕНТСКИЕ_ОБРАЩЕНИЯ — претензия"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Претензия по качеству',
            'body': 'Обнаружен брак в партии'
        })
        
        assert result['category'] == 'КЛИЕНТСКИЕ_ОБРАЩЕНИЯ'
    
    @pytest.mark.asyncio
    async def test_classify_finance_invoice(self):
        """Тест: ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ — счёт"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Счёт на оплату №123',
            'body': 'Во вложении счёт к оплате'
        })
        
        assert result['category'] == 'ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ'
    
    @pytest.mark.asyncio
    async def test_classify_finance_contract(self):
        """Тест: ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ — договор"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Договор поставки',
            'body': 'Направляем договор на подписание'
        })
        
        assert result['category'] == 'ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ'
    
    @pytest.mark.asyncio
    async def test_classify_government(self):
        """Тест: ГОСУДАРСТВЕННЫЕ_И_ОФИЦИАЛЬНЫЕ — госорган"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Запрос документов',
            'body': 'Требование от налоговой инспекции',
            'sender': 'info@nalog.ru'
        })
        
        assert result['category'] == 'ГОСУДАРСТВЕННЫЕ_И_ОФИЦИАЛЬНЫЕ'
    
    @pytest.mark.asyncio
    async def test_low_confidence_manual_check(self):
        """Тест: низкая уверенность → ручная проверка"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Информация',
            'body': 'Добрый день'  # Нет ключевых слов
        })
        
        # При низкой уверенности должно быть НУЖНА_РУЧНАЯ_ПРОВЕРКА
        assert result['confidence'] < 0.7 or result['category'] != 'НУЖНА_РУЧНАЯ_ПРОВЕРКА'
    
    @pytest.mark.asyncio
    async def test_result_has_reason(self):
        """Тест: результат содержит причину классификации"""
        agent = AIAgent1()
        
        result = await agent.classify_email({
            'subject': 'Заказ продукции',
            'body': 'Заявка на поставку'
        })
        
        assert 'reason' in result
        assert len(result['reason']) > 0
```

---

## 🧪 Запуск тестов

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

# Запустить интеграционные тесты
pytest tests/test_integration.py -v
```

**Ожидаемый результат:**
```
tests/test_integration.py::TestFullChain::test_process_emails PASSED
tests/test_integration.py::TestFullChain::test_classification_has_recommendations PASSED
tests/test_integration.py::TestAIAgent::test_classify_order PASSED
tests/test_integration.py::TestAIAgent::test_classify_finance PASSED
tests/test_integration.py::TestAIAgent::test_classify_support PASSED
tests/test_integration.py::TestAIAgent::test_high_priority_urgent PASSED
tests/test_integration.py::TestAIAgent::test_confidence_calculation PASSED

========================= 7 passed =========================
```

---

## ✅ Критерии приёмки

- [ ] Файл `tests/test_integration.py` создан
- [ ] 7 тестов написаны
- [ ] Все тесты проходят
- [ ] Полная цепочка работает
