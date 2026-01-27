"""
Email Processor - основной сервис обработки писем
ЗАЧЕМ: Координация всех компонентов для автоматической обработки писем
Затрагивает: EmailFetcher, CategoryManager, YandexGPT, ResultWriter
"""

import logging
import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from src.services.email_fetcher import EmailFetcher
from src.services.category_manager import CategoryManager
from src.services.result_writer import ResultWriter
from src.services.client_classifier import ClientClassifier
from src.services.responsible_assigner import ResponsibleAssigner
from src.agents.yandex_gpt import YandexGPTClient
from src.config import get_processing_config

logger = logging.getLogger(__name__)


class EmailProcessingStats:
    """
    Статистика обработки писем
    ЗАЧЕМ: Отслеживание метрик работы сервиса
    """
    
    def __init__(self):
        self.total_processed = 0
        self.successful = 0
        self.failed = 0
        self.skipped = 0
        self.start_time = None
        self.last_run_time = None
        self.errors: List[Dict[str, Any]] = []
        self.processed_emails: List[Dict[str, Any]] = []
    
    def reset(self):
        """Сбросить статистику"""
        self.__init__()
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразовать в словарь"""
        return {
            'total_processed': self.total_processed,
            'successful': self.successful,
            'failed': self.failed,
            'skipped': self.skipped,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'last_run_time': self.last_run_time.isoformat() if self.last_run_time else None,
            'errors': self.errors[-10:],  # Последние 10 ошибок
            'recent_emails': self.processed_emails[-20:]  # Последние 20 писем
        }


class EmailProcessor:
    """
    Основной сервис обработки писем
    ЗАЧЕМ: Координация всего процесса от получения до записи результатов
    """
    
    def __init__(self):
        """Инициализация всех компонентов"""
        self.config = get_processing_config()
        
        # Инициализируем компоненты
        self.email_fetcher = EmailFetcher()
        self.category_manager = CategoryManager()
        self.result_writer = ResultWriter()
        self.client_classifier = ClientClassifier()
        self.responsible_assigner = ResponsibleAssigner()
        self.yandex_gpt = YandexGPTClient()
        
        # Статистика
        self.stats = EmailProcessingStats()
        
        # Флаг работы
        self.is_running = False
        
        logger.info("EmailProcessor инициализирован")
    
    async def initialize(self) -> bool:
        """
        Инициализировать сервис
        ЗАЧЕМ: Загрузить категории и подготовить к работе
        
        Returns:
            bool: True если успешно
        """
        logger.info("Инициализация EmailProcessor...")
        
        # Загружаем категории
        if not await self.category_manager.load_categories():
            logger.error("❌ Не удалось загрузить категории")
            return False
        
        categories = self.category_manager.get_categories()
        logger.info(f"✅ Загружено {len(categories)} категорий")
        
        return True
    
    async def process_batch(
        self,
        batch_size: Optional[int] = None,
        force: bool = False
    ) -> Dict[str, Any]:
        """
        Обработать батч писем
        ЗАЧЕМ: Основной метод для обработки порции писем
        
        Args:
            batch_size: Количество писем (если None - из конфига)
            force: Обработать даже уже обработанные письма
        
        Returns:
            Dict: Результаты обработки
        """
        if self.is_running:
            logger.warning("Обработка уже запущена")
            return {
                'success': False,
                'error': 'Processing already running'
            }
        
        self.is_running = True
        self.stats.start_time = datetime.now()
        
        try:
            logger.info("="*80)
            logger.info("НАЧАЛО ОБРАБОТКИ БАТЧА ПИСЕМ")
            logger.info("="*80)
            
            # Получаем необработанные письма
            processed_ids = [] if force else await self.email_fetcher.get_processed_email_ids()
            
            emails = await self.email_fetcher.get_unprocessed_emails(
                batch_size=batch_size,
                processed_ids=processed_ids
            )
            
            if not emails:
                logger.info("📭 Нет писем для обработки")
                return {
                    'success': True,
                    'processed': 0,
                    'message': 'No emails to process'
                }
            
            logger.info(f"📬 Найдено {len(emails)} писем для обработки")
            
            # Обрабатываем каждое письмо
            results = []
            for i, email_brief in enumerate(emails, 1):
                email_id = email_brief.get('ID')
                logger.info(f"\n--- Письмо {i}/{len(emails)}: ID={email_id} ---")
                
                result = await self._process_single_email(email_id)
                results.append(result)
                
                # Обновляем статистику
                self.stats.total_processed += 1
                if result.get('success'):
                    self.stats.successful += 1
                else:
                    self.stats.failed += 1
                    self.stats.errors.append({
                        'email_id': email_id,
                        'error': result.get('error'),
                        'timestamp': datetime.now().isoformat()
                    })
                
                self.stats.processed_emails.append({
                    'email_id': email_id,
                    'success': result.get('success'),
                    'category': result.get('category'),
                    'timestamp': datetime.now().isoformat()
                })
            
            self.stats.last_run_time = datetime.now()
            
            logger.info("="*80)
            logger.info("ЗАВЕРШЕНИЕ ОБРАБОТКИ БАТЧА")
            logger.info(f"✅ Успешно: {self.stats.successful}")
            logger.info(f"❌ Ошибок: {self.stats.failed}")
            logger.info("="*80)
            
            return {
                'success': True,
                'processed': len(emails),
                'successful': self.stats.successful,
                'failed': self.stats.failed,
                'results': results
            }
        
        except Exception as e:
            logger.error(f"Критическая ошибка обработки батча: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
        
        finally:
            self.is_running = False
    
    async def _process_single_email(self, email_id: int) -> Dict[str, Any]:
        """
        Обработать одно письмо
        ЗАЧЕМ: Полный цикл обработки: получение -> анализ -> запись
        
        Args:
            email_id: ID письма
        
        Returns:
            Dict: Результат обработки
        """
        try:
            # 1. Получаем детали письма
            logger.info(f"1️⃣ Получение деталей письма...")
            email_data = await self.email_fetcher.get_email_details(email_id)
            
            if not email_data:
                return {
                    'success': False,
                    'email_id': email_id,
                    'error': 'Failed to fetch email details'
                }
            
            logger.info(f"   Тема: {email_data['subject']}")
            logger.info(f"   Вложений: {len(email_data.get('attachments', []))}")
            
            # 2. Проверяем не обработано ли уже
            if await self.result_writer.check_if_processed(email_id):
                logger.info(f"⏭️  Письмо уже обработано, пропускаем")
                self.stats.skipped += 1
                return {
                    'success': True,
                    'email_id': email_id,
                    'skipped': True,
                    'reason': 'Already processed'
                }
            
            # 3. Формируем промпт с категориями
            logger.info(f"2️⃣ Формирование промпта...")
            categories_prompt = self.category_manager.build_categories_prompt()
            
            # 4. Отправляем в Yandex GPT
            logger.info(f"3️⃣ Анализ через Yandex GPT...")
            analysis_response = await self.yandex_gpt.analyze_email(
                subject=email_data['subject'],
                description=email_data['description'],
                attachments=email_data.get('attachments'),
                custom_prompt=categories_prompt
            )
            
            if not analysis_response.get('success'):
                return {
                    'success': False,
                    'email_id': email_id,
                    'error': f"AI analysis failed: {analysis_response.get('error')}"
                }
            
            # 5. Парсим JSON ответ
            logger.info(f"4️⃣ Парсинг ответа ИИ...")
            analysis_result = self._parse_ai_response(analysis_response.get('response', ''))
            
            if not analysis_result:
                return {
                    'success': False,
                    'email_id': email_id,
                    'error': 'Failed to parse AI response'
                }
            
            category_name = analysis_result.get('category', '')
            confidence = analysis_result.get('confidence', 0)
            logger.info(f"   Категория: {category_name}")
            logger.info(f"   Уверенность: {confidence}%")
            
            # 6. Находим категорию в УС
            logger.info(f"5️⃣ Поиск категории в УС...")
            category = self.category_manager.find_category_by_name(category_name)
            
            if category:
                logger.info(f"   ✅ Найдена: {category['name']} (ID={category['id']})")
            else:
                logger.warning(f"   ⚠️  Категория '{category_name}' не найдена в УС")
            
            # 7. Классификация клиента (для потока CRM)
            logger.info(f"6️⃣ Классификация клиента...")
            classification_result = None
            
            client_data = analysis_result.get('client_data', {})
            dealer_info = analysis_result.get('dealer_info', {})
            
            if client_data or dealer_info:
                classification_result = await self.client_classifier.classify_client(
                    client_data=client_data,
                    dealer_info=dealer_info,
                    category_name=category_name
                )
                
                if classification_result.get('classification'):
                    classification_map = {
                        '2803': 'Действующий клиент',
                        '2804': 'Недействующий клиент',
                        '2805': 'Дилер'
                    }
                    classification_name = classification_map.get(
                        classification_result['classification'],
                        'Неизвестно'
                    )
                    logger.info(f"   ✅ Классификация: {classification_name}")
                    
                    if classification_result.get('dealer_id'):
                        logger.info(f"   📌 ID Дилера: {classification_result['dealer_id']}")
                else:
                    logger.debug(f"   ⏭️  Классификация не требуется для категории '{category_name}'")
            
            # 8. Назначение ответственного (для определенных категорий)
            logger.info(f"7️⃣ Назначение ответственного...")
            responsible_id = None
            
            responsible_id = await self.responsible_assigner.assign_responsible(
                category_name=category_name,
                email_subject=email_data['subject'],
                email_description=email_data['description']
            )
            
            if responsible_id:
                logger.info(f"   ✅ Назначен ответственный: ID={responsible_id}")
            else:
                logger.debug(f"   ⏭️  Ответственный не назначен")
            
            # 9. Записываем результат в УС
            logger.info(f"8️⃣ Запись результата в УС...")
            write_result = await self.result_writer.write_analysis_result(
                email_data=email_data,
                analysis_result=analysis_result,
                category=category,
                classification_result=classification_result,
                responsible_id=responsible_id
            )
            
            if write_result.get('success'):
                logger.info(f"   ✅ Записано: element_id={write_result.get('element_id')}")
            else:
                logger.error(f"   ❌ Ошибка записи: {write_result.get('error')}")
            
            # Формируем итоговый результат
            return {
                'success': write_result.get('success'),
                'email_id': email_id,
                'subject': email_data['subject'],
                'category': category_name,
                'category_id': category['id'] if category else None,
                'confidence': confidence,
                'element_id': write_result.get('element_id'),
                'error': write_result.get('error')
            }
        
        except Exception as e:
            logger.error(f"Ошибка обработки письма ID={email_id}: {e}", exc_info=True)
            return {
                'success': False,
                'email_id': email_id,
                'error': str(e)
            }
    
    def _parse_ai_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Распарсить JSON ответ от ИИ
        ЗАЧЕМ: Извлечь структурированные данные из ответа
        
        Args:
            response_text: Текст ответа от Yandex GPT
        
        Returns:
            Dict: Распарсенный результат или None
        """
        try:
            # Убираем markdown блоки если есть
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0]
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0]
            
            # Пытаемся найти JSON в тексте
            # Ищем между { и }
            start = response_text.find('{')
            end = response_text.rfind('}')
            
            if start == -1 or end == -1:
                logger.error("JSON не найден в ответе")
                logger.debug(f"Ответ: {response_text[:500]}")
                return None
            
            json_text = response_text[start:end+1]
            
            # Очищаем JSON от некорректных значений
            import re
            
            # 1. Заменяем числа с текстом на строки (например: 11500 руб. -> "11500 руб.")
            json_text = re.sub(r':\s*(\d+[\d\s,\.]*)\s+(руб\.|USD|EUR|₽)', r': "\1 \2"', json_text)
            
            # 2. Удаляем лишние запятые перед закрывающими скобками
            json_text = re.sub(r',\s*}', '}', json_text)
            json_text = re.sub(r',\s*]', ']', json_text)
            
            # Пытаемся исправить обрезанный JSON
            # Если JSON обрезан - добавляем закрывающие скобки
            try:
                result = json.loads(json_text)
            except json.JSONDecodeError:
                # Пробуем добавить закрывающие скобки для вложенных объектов
                json_text = json_text.rstrip(',') + '}}}'
                try:
                    result = json.loads(json_text)
                except:
                    # Если не помогло - возвращаем None
                    raise
            
            logger.debug(f"JSON успешно распарсен")
            return result
        
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка парсинга JSON: {e}")
            logger.debug(f"Текст: {json_text[:500] if 'json_text' in locals() else response_text[:500]}")
            return None
        
        except Exception as e:
            logger.error(f"Неожиданная ошибка парсинга: {e}")
            return None
    
    async def process_single_email_by_id(self, email_id: int) -> Dict[str, Any]:
        """
        Обработать одно конкретное письмо по ID
        ЗАЧЕМ: Ручная обработка конкретного письма
        
        Args:
            email_id: ID письма
        
        Returns:
            Dict: Результат обработки
        """
        logger.info(f"Обработка письма ID={email_id}")
        
        # Проверяем что категории загружены
        if not self.category_manager.categories_loaded:
            await self.initialize()
        
        return await self._process_single_email(email_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Получить статистику обработки
        ЗАЧЕМ: Мониторинг работы сервиса
        
        Returns:
            Dict: Статистика
        """
        return self.stats.to_dict()
    
    def get_status(self) -> Dict[str, Any]:
        """
        Получить статус сервиса
        ЗАЧЕМ: Проверка состояния сервиса
        
        Returns:
            Dict: Статус
        """
        return {
            'is_running': self.is_running,
            'categories_loaded': self.category_manager.categories_loaded,
            'categories_count': len(self.category_manager.get_categories()),
            'stats': self.stats.to_dict()
        }
    
    async def reload_categories(self) -> bool:
        """
        Перезагрузить категории
        ЗАЧЕМ: Обновить категории без перезапуска
        
        Returns:
            bool: True если успешно
        """
        logger.info("Перезагрузка категорий...")
        return await self.category_manager.reload_categories()


# Глобальный экземпляр
# ЗАЧЕМ: Единая точка доступа к сервису
email_processor = EmailProcessor()


async def initialize_processor() -> bool:
    """
    Инициализировать процессор
    ЗАЧЕМ: Подготовка к работе
    
    Returns:
        bool: True если успешно
    """
    return await email_processor.initialize()


async def process_emails(
    batch_size: Optional[int] = None,
    force: bool = False
) -> Dict[str, Any]:
    """
    Обработать батч писем
    ЗАЧЕМ: Упрощенный API для обработки
    
    Args:
        batch_size: Количество писем
        force: Обработать даже обработанные
    
    Returns:
        Dict: Результаты
    """
    return await email_processor.process_batch(batch_size, force)


async def process_single_email(email_id: int) -> Dict[str, Any]:
    """
    Обработать одно письмо
    ЗАЧЕМ: Упрощенный API для одного письма
    
    Args:
        email_id: ID письма
    
    Returns:
        Dict: Результат
    """
    return await email_processor.process_single_email_by_id(email_id)


def get_processor_stats() -> Dict[str, Any]:
    """
    Получить статистику
    ЗАЧЕМ: Упрощенный доступ к статистике
    
    Returns:
        Dict: Статистика
    """
    return email_processor.get_stats()


def get_processor_status() -> Dict[str, Any]:
    """
    Получить статус
    ЗАЧЕМ: Упрощенный доступ к статусу
    
    Returns:
        Dict: Статус
    """
    return email_processor.get_status()
