# Backend: AIAgent1 (заглушка для MVP)

**Статус:** 🔴 Не начато  
**Время:** 1 час

---

## 📋 Описание

Создать ИИ агент-заглушку для первичной классификации email по документации MAR.

**Соответствие:** `/_docs/MAR/prompt_agent_1.md`

---

## 📁 ФАЙЛЫ ДЛЯ СОЗДАНИЯ

⚠️ **СОЗДАЙ ЭТОТ ФАЙЛ:**

### 1. `bitrix24-mcp/src/agents/ai_agent.py` (~150 строк)

```python
"""
ИИ Агент №1 для первичной классификации email
ЗАЧЕМ: Быстрая фильтрация на 3 основные категории (по MAR архитектуре)
Затрагивает: EmailProcessor, результаты классификации
Документация: /_docs/MAR/prompt_agent_1.md

ВАЖНО: Это заглушка для MVP. Позже заменить на реальный ИИ (GPT-4, Claude)
"""

from typing import Dict, List


class AIAgent1:
    """
    ИИ Агент №1 для первичной классификации email (MVP версия)
    ЗАЧЕМ: Классификация по 3 категориям из MAR документации
    
    Категории (из prompt_agent_1.md):
    1. КЛИЕНТСКИЕ_ОБРАЩЕНИЯ — заказы, КП, претензии, запросы клиентов
    2. ГОСУДАРСТВЕННЫЕ_И_ОФИЦИАЛЬНЫЕ — госорганы, суды, официальные запросы
    3. ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ — счета, акты, договоры, бухгалтерия
    """
    
    # Ключевые слова для категорий (из MAR документации)
    # ЗАЧЕМ: Соответствие реальным категориям бизнес-процессов
    CATEGORY_KEYWORDS = {
        'КЛИЕНТСКИЕ_ОБРАЩЕНИЯ': [
            # Заказы и запросы
            'заказ', 'заказываем', 'просим поставить', 'заявка', 'запрос',
            'прошу выставить', 'требуется', 'нужно', 'закупка',
            # Коммерческие предложения
            'коммерческое предложение', 'кп', 'предлагаем', 'цена', 'прайс',
            # Претензии и жалобы
            'претензия', 'жалоба', 'рекламация', 'брак', 'некачественн',
            # Гарантия
            'гарантия', 'гарантийн', 'возврат',
            # Анкеты
            'анкета', 'опрос', 'оцените'
        ],
        'ГОСУДАРСТВЕННЫЕ_И_ОФИЦИАЛЬНЫЕ': [
            # Госорганы
            'фнс', 'налоговая', 'роструд', 'прокуратур', 'росприроднадзор',
            'ростехнадзор', 'роспотребнадзор', 'пенсионн', 'фсс',
            # Суды
            'суд', 'судебн', 'арбитраж', 'иск', 'заседание', 'определение',
            # Официальные
            'запрос документов', 'требование', 'предписание', 'проверка',
            'телефонограмма', 'приглашаем на', 'уведомление'
        ],
        'ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ': [
            # Счета
            'счет', 'счёт', 'invoice', 'к оплате', 'оплат', 'платеж',
            # Бухгалтерия
            'акт сверки', 'взаиморасчет', 'сальдо', 'дебитор', 'кредитор',
            # Договоры
            'договор', 'контракт', 'соглашение', 'доп.соглашение',
            'спецификация', 'подписан'
        ]
    }
    
    # Признаки госорганов в отправителе
    GOV_SENDERS = [
        'nalog', 'fns', 'gov', 'судеб', 'суд', 'прокурат', 'росприрод',
        'ростехнадзор', 'роспотреб', 'пенсион', 'администрац'
    ]
    
    # Ключевые слова для высокого приоритета
    HIGH_PRIORITY_KEYWORDS = [
        'срочно', 'urgent', 'asap', 'важно', 'important',
        'сегодня', 'немедленно', 'критично', 'горит', 'до конца дня'
    ]
    
    async def classify_email(self, email_data: Dict) -> Dict:
        """
        Первичная классификация email (Агент №1)
        ЗАЧЕМ: Быстрая фильтрация на 3 категории для дальнейшей обработки
        
        Args:
            email_data: Данные email (subject, body, sender, owner_info)
        
        Returns:
            Dict: {category, confidence, reason, sender_type, keywords_found}
        """
        subject = email_data.get('subject', '').lower()
        body = email_data.get('body', '').lower()
        sender = email_data.get('sender', '').lower()
        owner_info = email_data.get('owner_info', {})
        
        full_text = f"{subject} {body}"
        
        # 1. Проверить отправителя на госорган
        # ЗАЧЕМ: Госорганы имеют приоритет в классификации
        sender_type = self._detect_sender_type(sender)
        if sender_type == 'госорган':
            return self._make_result(
                category='ГОСУДАРСТВЕННЫЕ_И_ОФИЦИАЛЬНЫЕ',
                confidence=0.95,
                reason='Письмо от государственного органа',
                sender_type=sender_type,
                keywords_found=['госорган']
            )
        
        # 2. Определить категорию по ключевым словам
        category, keywords_found = self._detect_category(full_text)
        
        # 3. Рассчитать уверенность
        confidence = self._calculate_confidence(keywords_found)
        
        # 4. Сформировать причину
        reason = self._generate_reason(category, keywords_found, sender_type)
        
        # 5. Проверить нужна ли ручная проверка
        if confidence < 0.7:
            category = 'НУЖНА_РУЧНАЯ_ПРОВЕРКА'
            reason = f'Низкая уверенность ({confidence:.0%}). Найдено: {keywords_found}'
        
        return self._make_result(category, confidence, reason, sender_type, keywords_found)
    
    def _make_result(self, category, confidence, reason, sender_type, keywords_found) -> Dict:
        """Сформировать результат в формате JSON"""
        return {
            'category': category,
            'confidence': confidence,
            'reason': reason,
            'sender_type': sender_type,
            'keywords_found': keywords_found
        }
    
    def _detect_sender_type(self, sender: str) -> str:
        """Определить тип отправителя"""
        for gov_word in self.GOV_SENDERS:
            if gov_word in sender:
                return 'госорган'
        return 'клиент'
    
    def _detect_category(self, text: str) -> tuple:
        """Определить категорию по ключевым словам"""
        max_matches = 0
        detected_category = 'КЛИЕНТСКИЕ_ОБРАЩЕНИЯ'  # По умолчанию
        found_keywords = []
        
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            matches = [kw for kw in keywords if kw in text]
            if len(matches) > max_matches:
                max_matches = len(matches)
                detected_category = category
                found_keywords = matches
        
        return detected_category, found_keywords
    
    def _calculate_confidence(self, keywords_found: List[str]) -> float:
        """Рассчитать уверенность классификации"""
        if len(keywords_found) >= 3:
            return 0.95
        elif len(keywords_found) == 2:
            return 0.85
        elif len(keywords_found) == 1:
            return 0.75
        else:
            return 0.50
    
    def _generate_reason(self, category: str, keywords: List[str], sender_type: str) -> str:
        """Сформировать причину классификации"""
        category_names = {
            'КЛИЕНТСКИЕ_ОБРАЩЕНИЯ': 'клиентское обращение',
            'ГОСУДАРСТВЕННЫЕ_И_ОФИЦИАЛЬНЫЕ': 'официальное письмо',
            'ФИНАНСОВЫЕ_И_ДОГОВОРНЫЕ': 'финансовый/договорной документ'
        }
        
        name = category_names.get(category, category)
        kw_str = ', '.join(keywords[:3]) if keywords else 'нет'
        
        return f"Определено как {name}. Ключевые слова: {kw_str}. Отправитель: {sender_type}"
```

### 2. `bitrix24-mcp/src/agents/__init__.py`

```python
"""
ИИ Агенты MCP сервера
ЗАЧЕМ: Экспорт агентов для классификации
"""

from .ai_agent import AIAgent1

__all__ = ['AIAgent1']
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
from agents.ai_agent import AIAgent1

async def test():
    agent = AIAgent1()
    
    # Тест 1: Заказ
    result = await agent.classify_email({
        'subject': 'Заказ на продукцию',
        'body': 'Прошу выставить счет на заказ'
    })
    print(f'Заказ: {result[\"category\"]} ({result[\"priority\"]})')
    
    # Тест 2: Счёт
    result = await agent.classify_email({
        'subject': 'Счёт на оплату',
        'body': 'Во вложении счёт'
    })
    print(f'Счёт: {result[\"category\"]} ({result[\"priority\"]})')
    
    # Тест 3: Срочное
    result = await agent.classify_email({
        'subject': 'СРОЧНО! Проблема с доставкой',
        'body': 'Груз не пришёл'
    })
    print(f'Срочное: {result[\"category\"]} ({result[\"priority\"]})')

asyncio.run(test())
"
```

**Ожидаемый результат:**
```
Заказ: orders (medium)
Счёт: finance (medium)
Срочное: logistics (high)
```

---

## ✅ Критерии приёмки

- [ ] Файл `src/agents/ai_agent.py` создан
- [ ] Класс `AIAgent1` работает
- [ ] Классификация по категориям работает
- [ ] Определение приоритета работает
- [ ] Код прокомментирован на русском
