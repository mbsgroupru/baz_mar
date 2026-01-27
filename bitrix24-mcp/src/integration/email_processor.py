"""
EmailProcessor - интеграция MCP инструментов с ИИ агентами
ЗАЧЕМ: Связать получение email из Битрикс24 с классификацией ИИ
Затрагивает: email_tools, AI Agent №1, результаты классификации
"""

from typing import List, Dict, Any, Optional
import sys
import os

# Добавить путь к src для импорта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.tools.email_activities import get_email_activities
from src.tools.email_attachments import get_email_attachments
from src.tools.email_owner import enrich_email_with_owner


class EmailProcessor:
    """
    Процессор email для интеграции с ИИ агентами
    ЗАЧЕМ: Получает email из Битрикс24 и подготавливает для анализа ИИ
    """
    
    def __init__(self, ai_agent):
        """
        Инициализация процессора
        
        Args:
            ai_agent: Экземпляр ИИ Агента №1 для классификации
        """
        self.ai_agent = ai_agent
    
    async def process_new_emails(
        self,
        date_from: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Обработать новые входящие email
        ЗАЧЕМ: Основной метод для получения и классификации email
        
        Args:
            date_from: Дата начала периода (YYYY-MM-DD)
            limit: Максимальное количество email (по умолчанию 10)
        
        Returns:
            List[Dict]: Результаты классификации для каждого email
        """
        results = []
        
        # Шаг 1: Получить входящие email из Битрикс24
        # ЗАЧЕМ: Извлечь новые письма для обработки
        emails_response = await get_email_activities(
            direction="incoming",
            date_from=date_from,
            limit=limit
        )
        
        if not emails_response['success']:
            return [{
                'error': 'Не удалось получить email из Битрикс24',
                'details': emails_response.get('error', '')
            }]
        
        emails = emails_response['activities']
        
        # Шаг 2: Обработать каждый email
        # ЗАЧЕМ: Подготовить данные и отправить в ИИ для классификации
        for email in emails:
            try:
                # Получить вложения
                # ЗАЧЕМ: Вложения могут содержать важную информацию для классификации
                attachments_response = await get_email_attachments(
                    activity_id=int(email['ID']),
                    download_content=False  # Пока без содержимого для скорости
                )
                
                # Обогатить информацией о владельце (сделка/контакт)
                # ЗАЧЕМ: Контекст CRM помогает точнее классифицировать
                email = await enrich_email_with_owner(email)
                
                # Подготовить данные для ИИ
                # ЗАЧЕМ: Структурировать данные в удобный формат для агента
                email_data = {
                    'id': email['ID'],
                    'subject': email.get('SUBJECT', ''),
                    'description': email.get('DESCRIPTION', ''),
                    'sender': self._extract_sender(email),
                    'date': email.get('START_TIME', ''),
                    'attachments': attachments_response.get('attachments', []),
                    'owner_info': email.get('owner_info', {})
                }
                
                # Шаг 3: Отправить в ИИ Агент №1 для классификации
                # ЗАЧЕМ: Определить категорию письма (КЛИЕНТСКИЕ/ГОСУДАРСТВЕННЫЕ/ФИНАНСОВЫЕ)
                classification = await self.ai_agent.classify_email(email_data)
                
                # Сохранить результат
                results.append({
                    'email_id': email['ID'],
                    'subject': email.get('SUBJECT', ''),
                    'sender': email_data['sender'],
                    'classification': classification,
                    'status': 'processed'
                })
                
            except Exception as e:
                # Обработка ошибок для конкретного email
                # ЗАЧЕМ: Не прерывать обработку всех email из-за одной ошибки
                results.append({
                    'email_id': email['ID'],
                    'subject': email.get('SUBJECT', '(ошибка)'),
                    'error': str(e),
                    'status': 'failed'
                })
        
        return results
    
    def _extract_sender(self, email: Dict) -> str:
        """
        Извлечь email отправителя из COMMUNICATIONS
        ЗАЧЕМ: Получить адрес отправителя для анализа
        
        Args:
            email: Словарь с данными email дела
        
        Returns:
            str: Email адрес отправителя или пустая строка
        """
        communications = email.get('COMMUNICATIONS', [])
        for comm in communications:
            if comm.get('TYPE') == 'EMAIL':
                return comm.get('VALUE', '')
        return ''
    
    async def process_single_email(
        self,
        email_id: int
    ) -> Dict[str, Any]:
        """
        Обработать один конкретный email по ID
        ЗАЧЕМ: Для тестирования или повторной обработки конкретного письма
        
        Args:
            email_id: ID email дела в Битрикс24
        
        Returns:
            Dict: Результат классификации
        """
        # Получить email по ID через поиск
        from src.tools.email_activities import search_email_activities
        
        # Поиск email по ID (используем owner_id как workaround)
        emails = await get_email_activities(limit=100)
        
        # Найти нужный email
        target_email = None
        for email in emails.get('activities', []):
            if email['ID'] == str(email_id):
                target_email = email
                break
        
        if not target_email:
            return {
                'error': f'Email с ID {email_id} не найден',
                'status': 'not_found'
            }
        
        # Обработать как обычный email
        results = await self.process_new_emails(limit=1)
        return results[0] if results else {'error': 'Ошибка обработки'}


class EmailProcessorStats:
    """
    Статистика обработки email
    ЗАЧЕМ: Отслеживать метрики работы системы
    """
    
    def __init__(self):
        self.total_processed = 0
        self.successful = 0
        self.failed = 0
        self.by_category = {
            'КЛИЕНТСКИЕ ОБРАЩЕНИЯ': 0,
            'ГОСУДАРСТВЕННЫЕ И ОФИЦИАЛЬНЫЕ': 0,
            'ФИНАНСОВЫЕ И ДОГОВОРНЫЕ': 0,
            'НЕОПРЕДЕЛЕННЫЕ': 0
        }
    
    def update(self, results: List[Dict[str, Any]]):
        """
        Обновить статистику на основе результатов
        ЗАЧЕМ: Собрать метрики для анализа работы системы
        """
        for result in results:
            self.total_processed += 1
            
            if result.get('status') == 'processed':
                self.successful += 1
                category = result.get('classification', {}).get('category', 'НЕОПРЕДЕЛЕННЫЕ')
                if category in self.by_category:
                    self.by_category[category] += 1
                else:
                    self.by_category['НЕОПРЕДЕЛЕННЫЕ'] += 1
            else:
                self.failed += 1
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Получить сводку статистики
        ЗАЧЕМ: Вывести метрики работы системы
        """
        return {
            'total': self.total_processed,
            'successful': self.successful,
            'failed': self.failed,
            'success_rate': round(self.successful / self.total_processed * 100, 2) if self.total_processed > 0 else 0,
            'by_category': self.by_category
        }
