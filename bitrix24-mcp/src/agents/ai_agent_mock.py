"""
AI Agent Mock - заглушка ИИ Агента №1 для классификации email
ЗАЧЕМ: Тестирование интеграции без реального ИИ (GPT/Claude)
Затрагивает: Классификация по 3 категориям MAR, правила из prompt_agent_1.md
"""

from typing import Dict, Any
import re


class AIAgent1Mock:
    """
    Заглушка ИИ Агента №1 для первичной классификации
    ЗАЧЕМ: Классифицировать email по 3 категориям без использования реального ИИ
    
    Категории (из prompt_agent_1.md):
    1. КЛИЕНТСКИЕ ОБРАЩЕНИЯ
    2. ГОСУДАРСТВЕННЫЕ И ОФИЦИАЛЬНЫЕ  
    3. ФИНАНСОВЫЕ И ДОГОВОРНЫЕ
    """
    
    def __init__(self):
        """
        Инициализация агента с правилами классификации
        ЗАЧЕМ: Подготовить словари ключевых слов для каждой категории
        """
        # Ключевые слова для категории КЛИЕНТСКИЕ ОБРАЩЕНИЯ
        # ЗАЧЕМ: Определить признаки клиентских писем
        self.client_keywords = [
            'заказ', 'order', 'коммерческое предложение', 'кп',
            'запрос', 'информация', 'товар', 'услуга', 'продукция',
            'претензия', 'жалоба', 'гарантия', 'анкета',
            'клиент', 'покупатель', 'поставка', 'доставка'
        ]
        
        # Ключевые слова для категории ГОСУДАРСТВЕННЫЕ
        # ЗАЧЕМ: Определить признаки официальных писем от госорганов
        self.government_keywords = [
            'фнс', 'налоговая', 'суд', 'судебн', 'прокуратура',
            'госорган', 'министерство', 'администрация', 'мвд',
            'требование', 'предписание', 'проверка', 'инспекция',
            'официальн', 'телефонограмма', 'уведомление'
        ]
        
        # Ключевые слова для категории ФИНАНСОВЫЕ
        # ЗАЧЕМ: Определить признаки финансовых и договорных документов
        self.finance_keywords = [
            'счет', 'invoice', 'оплата', 'payment', 'акт сверки',
            'договор', 'contract', 'соглашение', 'контракт',
            'возврат', 'refund', 'бухгалтерия', 'поставщик',
            'накладная', 'счет-фактура', 'платеж'
        ]
    
    async def classify_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Классифицировать email по категориям MAR
        ЗАЧЕМ: Определить к какой из 3 категорий относится письмо
        
        Args:
            email_data: Данные email (subject, description, sender, attachments)
        
        Returns:
            Dict: {
                'category': str - категория,
                'confidence': float - уверенность (0-1),
                'reason': str - причина классификации,
                'sender_type': str - тип отправителя,
                'keywords_found': List[str] - найденные ключевые слова
            }
        """
        subject = email_data.get('subject', '').lower()
        description = email_data.get('description', '').lower()
        sender = email_data.get('sender', '').lower()
        
        # Объединить текст для анализа
        # ЗАЧЕМ: Анализировать и тему и содержание письма
        full_text = f"{subject} {description}"
        
        # Подсчитать совпадения ключевых слов для каждой категории
        # ЗАЧЕМ: Определить наиболее вероятную категорию
        client_score = self._count_keywords(full_text, self.client_keywords)
        government_score = self._count_keywords(full_text, self.government_keywords)
        finance_score = self._count_keywords(full_text, self.finance_keywords)
        
        # Дополнительные проверки по отправителю
        # ЗАЧЕМ: Отправитель - важный признак для классификации
        if any(gov in sender for gov in ['gov.ru', 'nalog.ru', 'sudrf.ru']):
            government_score += 5
        
        # Определить категорию с максимальным score
        # ЗАЧЕМ: Выбрать наиболее подходящую категорию
        scores = {
            'КЛИЕНТСКИЕ ОБРАЩЕНИЯ': client_score,
            'ГОСУДАРСТВЕННЫЕ И ОФИЦИАЛЬНЫЕ': government_score,
            'ФИНАНСОВЫЕ И ДОГОВОРНЫЕ': finance_score
        }
        
        category = max(scores, key=scores.get)
        max_score = scores[category]
        
        # Вычислить уверенность (confidence)
        # ЗАЧЕМ: Определить насколько мы уверены в классификации
        total_score = sum(scores.values())
        if total_score == 0:
            confidence = 0.5  # Низкая уверенность если нет ключевых слов
            category = 'КЛИЕНТСКИЕ ОБРАЩЕНИЯ'  # По умолчанию
        else:
            confidence = round(max_score / total_score, 2)
        
        # Найти конкретные ключевые слова
        # ЗАЧЕМ: Объяснить почему выбрана эта категория
        keywords_found = self._find_keywords(full_text, category)
        
        # Определить тип отправителя
        # ЗАЧЕМ: Дополнительная информация для контекста
        sender_type = self._determine_sender_type(sender, category)
        
        # Сформировать причину классификации
        # ЗАЧЕМ: Объяснить решение агента
        reason = self._generate_reason(
            category, 
            keywords_found, 
            subject, 
            sender_type
        )
        
        return {
            'category': category,
            'confidence': confidence,
            'reason': reason,
            'sender_type': sender_type,
            'keywords_found': keywords_found,
            'needs_manual_review': confidence < 0.7  # Флаг для ручной проверки
        }
    
    def _count_keywords(self, text: str, keywords: list) -> int:
        """
        Подсчитать количество найденных ключевых слов
        ЗАЧЕМ: Оценить релевантность текста к категории
        """
        count = 0
        for keyword in keywords:
            if keyword in text:
                count += 1
        return count
    
    def _find_keywords(self, text: str, category: str) -> list:
        """
        Найти конкретные ключевые слова для категории
        ЗАЧЕМ: Вернуть список найденных слов для объяснения
        """
        if category == 'КЛИЕНТСКИЕ ОБРАЩЕНИЯ':
            keywords = self.client_keywords
        elif category == 'ГОСУДАРСТВЕННЫЕ И ОФИЦИАЛЬНЫЕ':
            keywords = self.government_keywords
        else:
            keywords = self.finance_keywords
        
        found = []
        for keyword in keywords:
            if keyword in text:
                found.append(keyword)
        
        return found[:5]  # Вернуть первые 5
    
    def _determine_sender_type(self, sender: str, category: str) -> str:
        """
        Определить тип отправителя
        ЗАЧЕМ: Классифицировать отправителя для контекста
        """
        if 'gov.ru' in sender or 'nalog' in sender:
            return 'госорган'
        elif category == 'ФИНАНСОВЫЕ И ДОГОВОРНЫЕ':
            return 'поставщик'
        else:
            return 'клиент'
    
    def _generate_reason(
        self, 
        category: str, 
        keywords: list, 
        subject: str, 
        sender_type: str
    ) -> str:
        """
        Сгенерировать текстовое объяснение классификации
        ЗАЧЕМ: Предоставить понятное объяснение решения
        """
        if not keywords:
            return f"Письмо отнесено к категории '{category}' по умолчанию (недостаточно ключевых слов)"
        
        keywords_str = ', '.join(keywords)
        return f"Письмо от {sender_type} содержит ключевые слова: {keywords_str}. Тема указывает на {category.lower()}."


class AIAgent1Real:
    """
    Реальный ИИ Агент №1 с использованием GPT/Claude
    ЗАЧЕМ: Для продакшена - использовать настоящий ИИ
    
    TODO: Реализовать после тестирования mock версии
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        """
        Инициализация с API ключом
        
        Args:
            api_key: API ключ для OpenAI/Anthropic
            model: Модель ИИ (gpt-4, claude-3, etc.)
        """
        self.api_key = api_key
        self.model = model
        # TODO: Инициализировать клиент OpenAI/Anthropic
    
    async def classify_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Классификация через реальный ИИ
        TODO: Реализовать вызов API
        """
        # TODO: Отправить промпт в GPT/Claude
        # TODO: Парсить JSON ответ
        # TODO: Валидировать результат
        pass
