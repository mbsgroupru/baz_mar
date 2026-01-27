"""
Scheduler - планировщик автоматической обработки писем
ЗАЧЕМ: Периодический запуск обработки в разных режимах
Затрагивает: EmailProcessor
"""

import logging
import asyncio
from typing import Optional
from datetime import datetime

from src.services.email_processor import EmailProcessor
from src.config import get_processing_config

logger = logging.getLogger(__name__)


class EmailScheduler:
    """
    Планировщик обработки писем
    ЗАЧЕМ: Автоматический запуск обработки по расписанию
    """
    
    def __init__(self):
        """Инициализация планировщика"""
        self.config = get_processing_config()
        self.processor = EmailProcessor()
        
        self.is_running = False
        self.should_stop = False
        self.current_task: Optional[asyncio.Task] = None
        
        logger.info("EmailScheduler инициализирован")
    
    async def start(self, mode: Optional[str] = None) -> bool:
        """
        Запустить планировщик
        ЗАЧЕМ: Начать автоматическую обработку
        
        Args:
            mode: Режим работы (manual, cron, continuous) или None для режима из конфига
        
        Returns:
            bool: True если успешно запущен
        """
        if self.is_running:
            logger.warning("Планировщик уже запущен")
            return False
        
        # Определяем режим
        if mode is None:
            mode = self.config.service.mode
        
        logger.info(f"Запуск планировщика в режиме: {mode}")
        
        # Инициализируем процессор
        if not await self.processor.initialize():
            logger.error("❌ Не удалось инициализировать процессор")
            return False
        
        self.is_running = True
        self.should_stop = False
        
        # Запускаем в зависимости от режима
        if mode == 'continuous':
            self.current_task = asyncio.create_task(self._run_continuous())
        elif mode == 'cron':
            self.current_task = asyncio.create_task(self._run_cron())
        elif mode == 'manual':
            logger.info("Режим manual - запуск только по API")
            return True
        else:
            logger.error(f"Неизвестный режим: {mode}")
            self.is_running = False
            return False
        
        logger.info(f"✅ Планировщик запущен в режиме {mode}")
        return True
    
    async def stop(self) -> bool:
        """
        Остановить планировщик
        ЗАЧЕМ: Корректное завершение работы
        
        Returns:
            bool: True если успешно остановлен
        """
        if not self.is_running:
            logger.warning("Планировщик не запущен")
            return False
        
        logger.info("Остановка планировщика...")
        self.should_stop = True
        
        # Ждем завершения текущей задачи
        if self.current_task:
            try:
                await asyncio.wait_for(self.current_task, timeout=30)
            except asyncio.TimeoutError:
                logger.warning("Таймаут ожидания завершения задачи")
                self.current_task.cancel()
        
        self.is_running = False
        logger.info("✅ Планировщик остановлен")
        return True
    
    async def _run_continuous(self):
        """
        Непрерывный режим работы
        ЗАЧЕМ: Постоянная обработка с паузами между батчами
        """
        logger.info("Запуск в непрерывном режиме")
        
        interval = self.config.processing.interval_seconds
        batch_size = self.config.processing.batch_size
        
        while not self.should_stop:
            try:
                logger.info(f"\n{'='*80}")
                logger.info(f"НЕПРЕРЫВНЫЙ РЕЖИМ - Новый цикл")
                logger.info(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"{'='*80}")
                
                # Обрабатываем батч
                result = await self.processor.process_batch(batch_size=batch_size)
                
                if result.get('success'):
                    processed = result.get('processed', 0)
                    successful = result.get('successful', 0)
                    failed = result.get('failed', 0)
                    
                    logger.info(f"Обработано: {processed}, Успешно: {successful}, Ошибок: {failed}")
                else:
                    logger.error(f"Ошибка обработки: {result.get('error')}")
                
                # Пауза перед следующим циклом
                if not self.should_stop:
                    logger.info(f"⏸️  Пауза {interval} секунд до следующего цикла...")
                    await asyncio.sleep(interval)
            
            except Exception as e:
                logger.error(f"Ошибка в непрерывном режиме: {e}", exc_info=True)
                # Пауза перед повторной попыткой
                await asyncio.sleep(60)
        
        logger.info("Непрерывный режим завершен")
    
    async def _run_cron(self):
        """
        Cron режим работы
        ЗАЧЕМ: Периодический запуск по расписанию
        """
        logger.info("Запуск в cron режиме")
        
        interval = self.config.processing.interval_seconds
        batch_size = self.config.processing.batch_size
        
        while not self.should_stop:
            try:
                logger.info(f"\n{'='*80}")
                logger.info(f"CRON РЕЖИМ - Запланированный запуск")
                logger.info(f"Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"{'='*80}")
                
                # Обрабатываем батч
                result = await self.processor.process_batch(batch_size=batch_size)
                
                if result.get('success'):
                    processed = result.get('processed', 0)
                    successful = result.get('successful', 0)
                    failed = result.get('failed', 0)
                    
                    logger.info(f"Обработано: {processed}, Успешно: {successful}, Ошибок: {failed}")
                    
                    # Если писем не было - увеличиваем интервал
                    if processed == 0:
                        logger.info("Писем нет, следующая проверка через стандартный интервал")
                else:
                    logger.error(f"Ошибка обработки: {result.get('error')}")
                
                # Ждем до следующего запуска
                if not self.should_stop:
                    next_run = datetime.now().timestamp() + interval
                    next_run_time = datetime.fromtimestamp(next_run).strftime('%Y-%m-%d %H:%M:%S')
                    logger.info(f"⏰ Следующий запуск: {next_run_time} (через {interval} сек)")
                    await asyncio.sleep(interval)
            
            except Exception as e:
                logger.error(f"Ошибка в cron режиме: {e}", exc_info=True)
                # Пауза перед повторной попыткой
                await asyncio.sleep(60)
        
        logger.info("Cron режим завершен")
    
    async def run_once(self, batch_size: Optional[int] = None) -> dict:
        """
        Разовый запуск обработки
        ЗАЧЕМ: Ручной запуск для manual режима
        
        Args:
            batch_size: Количество писем (если None - из конфига)
        
        Returns:
            dict: Результат обработки
        """
        logger.info("Разовый запуск обработки")
        
        # Проверяем что процессор инициализирован
        if not self.processor.category_manager.categories_loaded:
            logger.info("Инициализация процессора...")
            if not await self.processor.initialize():
                return {
                    'success': False,
                    'error': 'Failed to initialize processor'
                }
        
        # Запускаем обработку
        return await self.processor.process_batch(batch_size=batch_size)
    
    def get_status(self) -> dict:
        """
        Получить статус планировщика
        ЗАЧЕМ: Мониторинг состояния
        
        Returns:
            dict: Статус планировщика
        """
        return {
            'is_running': self.is_running,
            'mode': self.config.service.mode,
            'interval_seconds': self.config.processing.interval_seconds,
            'batch_size': self.config.processing.batch_size,
            'processor_status': self.processor.get_status()
        }


# Глобальный экземпляр
# ЗАЧЕМ: Единая точка доступа к планировщику
email_scheduler = EmailScheduler()


async def start_scheduler(mode: Optional[str] = None) -> bool:
    """
    Запустить планировщик
    ЗАЧЕМ: Упрощенный API для запуска
    
    Args:
        mode: Режим работы (manual, cron, continuous)
    
    Returns:
        bool: True если успешно
    """
    return await email_scheduler.start(mode)


async def stop_scheduler() -> bool:
    """
    Остановить планировщик
    ЗАЧЕМ: Упрощенный API для остановки
    
    Returns:
        bool: True если успешно
    """
    return await email_scheduler.stop()


async def run_once(batch_size: Optional[int] = None) -> dict:
    """
    Разовый запуск обработки
    ЗАЧЕМ: Упрощенный API для ручного запуска
    
    Args:
        batch_size: Количество писем
    
    Returns:
        dict: Результат обработки
    """
    return await email_scheduler.run_once(batch_size)


def get_scheduler_status() -> dict:
    """
    Получить статус планировщика
    ЗАЧЕМ: Упрощенный доступ к статусу
    
    Returns:
        dict: Статус
    """
    return email_scheduler.get_status()
