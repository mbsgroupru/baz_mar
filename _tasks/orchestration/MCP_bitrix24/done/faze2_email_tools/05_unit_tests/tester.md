# Tester: Unit тесты email_tools

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Создать unit тесты для всех функций модуля email_tools.py.

---

## 📁 ФАЙЛЫ ДЛЯ СОЗДАНИЯ

⚠️ **СОЗДАЙ ЭТОТ ФАЙЛ:**

### 1. `bitrix24-mcp/tests/test_email_tools.py` (~100 строк)

```python
"""
Unit тесты для email_tools.py
ЗАЧЕМ: Проверить работоспособность всех инструментов перед интеграцией
"""

import pytest
import asyncio
import sys
import os

# Добавить путь к src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tools.email_tools import (
    get_email_activities,
    get_email_attachments,
    search_email_activities,
    get_email_owner_info,
    enrich_email_with_owner
)


class TestGetEmailActivities:
    """Тесты для get_email_activities()"""
    
    @pytest.mark.asyncio
    async def test_get_all_emails(self):
        """Тест: получение всех email"""
        result = await get_email_activities(limit=5)
        
        assert result['success'] == True
        assert 'activities' in result
        assert result['count'] <= 5
    
    @pytest.mark.asyncio
    async def test_get_incoming_emails(self):
        """Тест: получение входящих email"""
        result = await get_email_activities(direction='incoming', limit=5)
        
        assert result['success'] == True
        # Проверить что все email входящие (DIRECTION=1)
        for email in result['activities']:
            assert email.get('DIRECTION') == '1'
    
    @pytest.mark.asyncio
    async def test_get_outgoing_emails(self):
        """Тест: получение исходящих email"""
        result = await get_email_activities(direction='outgoing', limit=5)
        
        assert result['success'] == True
        # Проверить что все email исходящие (DIRECTION=2)
        for email in result['activities']:
            assert email.get('DIRECTION') == '2'


class TestGetEmailAttachments:
    """Тесты для get_email_attachments()"""
    
    @pytest.mark.asyncio
    async def test_get_attachments(self):
        """Тест: получение вложений email"""
        # Сначала получить ID реального email
        emails = await get_email_activities(limit=1)
        
        if emails['count'] > 0:
            activity_id = int(emails['activities'][0]['ID'])
            result = await get_email_attachments(activity_id)
            
            assert result['success'] == True
            assert result['activity_id'] == activity_id
            assert 'attachments' in result


class TestSearchEmailActivities:
    """Тесты для search_email_activities()"""
    
    @pytest.mark.asyncio
    async def test_search_by_subject(self):
        """Тест: поиск по теме"""
        result = await search_email_activities(subject_contains='счёт', limit=5)
        
        assert result['success'] == True
        assert 'activities' in result
    
    @pytest.mark.asyncio
    async def test_search_by_owner_type(self):
        """Тест: поиск по типу владельца"""
        result = await search_email_activities(owner_type='company', limit=5)
        
        assert result['success'] == True
        # Проверить что все email привязаны к компаниям (OWNER_TYPE_ID=4)
        for email in result['activities']:
            assert email.get('OWNER_TYPE_ID') == '4'


class TestGetEmailOwnerInfo:
    """Тесты для get_email_owner_info()"""
    
    @pytest.mark.asyncio
    async def test_get_company_info(self):
        """Тест: получение информации о компании"""
        # Найти email с компанией
        emails = await search_email_activities(owner_type='company', limit=1)
        
        if emails['count'] > 0:
            owner_id = int(emails['activities'][0]['OWNER_ID'])
            result = await get_email_owner_info(owner_type_id=4, owner_id=owner_id)
            
            assert result['success'] == True
            assert result['owner']['type'] == 'company'
            assert 'title' in result['owner']
    
    @pytest.mark.asyncio
    async def test_invalid_owner_type(self):
        """Тест: неверный тип владельца"""
        result = await get_email_owner_info(owner_type_id=99, owner_id=1)
        
        assert result['success'] == False
        assert 'error' in result


class TestEnrichEmailWithOwner:
    """Тесты для enrich_email_with_owner()"""
    
    @pytest.mark.asyncio
    async def test_enrich_email(self):
        """Тест: обогащение email информацией о владельце"""
        emails = await get_email_activities(limit=1)
        
        if emails['count'] > 0:
            email = emails['activities'][0]
            enriched = await enrich_email_with_owner(email)
            
            if email.get('OWNER_TYPE_ID') and email.get('OWNER_ID'):
                assert 'owner_info' in enriched
```

---

## 🧪 Запуск тестов

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

# Запустить все тесты
pytest tests/test_email_tools.py -v

# Запустить конкретный тест
pytest tests/test_email_tools.py::TestGetEmailActivities::test_get_all_emails -v
```

**Ожидаемый результат:**
```
tests/test_email_tools.py::TestGetEmailActivities::test_get_all_emails PASSED
tests/test_email_tools.py::TestGetEmailActivities::test_get_incoming_emails PASSED
tests/test_email_tools.py::TestGetEmailActivities::test_get_outgoing_emails PASSED
tests/test_email_tools.py::TestGetEmailAttachments::test_get_attachments PASSED
tests/test_email_tools.py::TestSearchEmailActivities::test_search_by_subject PASSED
tests/test_email_tools.py::TestSearchEmailActivities::test_search_by_owner_type PASSED
tests/test_email_tools.py::TestGetEmailOwnerInfo::test_get_company_info PASSED
tests/test_email_tools.py::TestGetEmailOwnerInfo::test_invalid_owner_type PASSED
tests/test_email_tools.py::TestEnrichEmailWithOwner::test_enrich_email PASSED

========================= 9 passed =========================
```

---

## ✅ Критерии приёмки

- [ ] Файл `tests/test_email_tools.py` создан
- [ ] 9 тестов написаны
- [ ] Все тесты проходят
- [ ] Покрытие всех 4 основных функций
