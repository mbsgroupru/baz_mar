"""
Система логирования для MCP сервера
ЗАЧЕМ: Отслеживать работу системы, диагностировать проблемы, собирать метрики
Затрагивает: Все компоненты системы (EmailProcessor, AI Agent, API calls)
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional


# Настройка базового логгера
# ЗАЧЕМ: Единая точка конфигурации логирования для всего проекта
def setup_logger(name: str = 'MCP_Bitrix24', level: str = 'INFO') -> logging.Logger:
    """
    Настроить логгер с файловым и консольным выводом
    ЗАЧЕМ: Создать логгер с правильными настройками
    
    Args:
        name: Имя логгера
        level: Уровень логирования (DEBUG, INFO, WARNING, ERROR)
    
    Returns:
        logging.Logger: Настроенный логгер
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Если уже есть обработчики - не добавлять повторно
    if logger.handlers:
        return logger
    
    # Создать директорию для логов
    # ЗАЧЕМ: Убедиться что папка logs существует
    logs_dir = Path(__file__).parent.parent.parent / 'logs'
    logs_dir.mkdir(exist_ok=True)
    
    # Формат логов
    # ЗАЧЕМ: Единый формат для удобного чтения и парсинга
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Файловый обработчик
    # ЗАЧЕМ: Сохранять логи в файл для последующего анализа
    file_handler = logging.FileHandler(
        logs_dir / 'mcp_server.log',
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Консольный обработчик
    # ЗАЧЕМ: Видеть логи в реальном времени при разработке
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


# Глобальный логгер
logger = setup_logger()


def log_email_processed(
    email_id: str,
    category: str,
    confidence: float,
    status: str = 'success'
):
    """
    Логировать обработку email
    ЗАЧЕМ: Отслеживать каждый обработанный email для аудита
    
    Args:
        email_id: ID email дела
        category: Определенная категория
        confidence: Уверенность классификации
        status: Статус обработки (success/failed)
    """
    logger.info(
        f"EMAIL_PROCESSED | ID={email_id} | Category={category} | "
        f"Confidence={confidence:.2f} | Status={status}"
    )


def log_error(context: str, error: str, email_id: Optional[str] = None):
    """
    Логировать ошибку
    ЗАЧЕМ: Отслеживать проблемы для быстрой диагностики
    
    Args:
        context: Контекст ошибки (где произошла)
        error: Текст ошибки
        email_id: ID email (если применимо)
    """
    email_info = f"| EmailID={email_id} " if email_id else ""
    logger.error(f"ERROR | Context={context} {email_info}| Error={error}")


def log_api_call(
    method: str,
    params: Dict[str, Any],
    duration_ms: float,
    success: bool = True
):
    """
    Логировать вызов API Битрикс24
    ЗАЧЕМ: Отслеживать производительность и проблемы с API
    
    Args:
        method: Метод API (crm.activity.list, etc.)
        params: Параметры запроса
        duration_ms: Длительность запроса в миллисекундах
        success: Успешность запроса
    """
    status = "SUCCESS" if success else "FAILED"
    logger.debug(
        f"API_CALL | Method={method} | Duration={duration_ms:.0f}ms | Status={status}"
    )


def log_classification_result(result: Dict[str, Any]):
    """
    Логировать результат классификации
    ЗАЧЕМ: Сохранить детальную информацию о классификации для анализа
    
    Args:
        result: Результат обработки email с классификацией
    """
    if result.get('status') == 'processed':
        classification = result.get('classification', {})
        logger.info(
            f"CLASSIFICATION | EmailID={result.get('email_id')} | "
            f"Subject='{result.get('subject', '')[:50]}' | "
            f"Category={classification.get('category')} | "
            f"Confidence={classification.get('confidence', 0):.2f} | "
            f"ManualReview={classification.get('needs_manual_review', False)}"
        )
    else:
        logger.warning(
            f"CLASSIFICATION_FAILED | EmailID={result.get('email_id')} | "
            f"Error={result.get('error', 'Unknown')}"
        )


class ClassificationLogger:
    """
    Специализированный логгер для сохранения результатов классификации в JSON
    ЗАЧЕМ: Сохранять структурированные данные для анализа и обучения
    """
    
    def __init__(self, log_dir: Optional[Path] = None):
        """
        Инициализация логгера классификации
        
        Args:
            log_dir: Директория для сохранения JSON логов
        """
        if log_dir is None:
            log_dir = Path(__file__).parent.parent.parent / 'logs' / 'classifications'
        
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def log_classification(self, result: Dict[str, Any]):
        """
        Сохранить результат классификации в JSON файл
        ЗАЧЕМ: Структурированное хранение для последующего анализа
        
        Args:
            result: Результат классификации email
        """
        # Имя файла по дате
        # ЗАЧЕМ: Группировать логи по дням для удобства
        date_str = datetime.now().strftime('%Y-%m-%d')
        log_file = self.log_dir / f'classifications_{date_str}.jsonl'
        
        # Добавить timestamp
        # ЗАЧЕМ: Точное время обработки для анализа
        result['timestamp'] = datetime.now().isoformat()
        
        # Записать в файл (JSON Lines формат)
        # ЗАЧЕМ: Каждая строка - отдельный JSON для удобного парсинга
        with open(log_file, 'a', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False)
            f.write('\n')
    
    def get_daily_stats(self, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Получить статистику за день
        ЗАЧЕМ: Анализ работы системы за период
        
        Args:
            date: Дата в формате YYYY-MM-DD (по умолчанию сегодня)
        
        Returns:
            Dict: Статистика (total, by_category, avg_confidence)
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        log_file = self.log_dir / f'classifications_{date}.jsonl'
        
        if not log_file.exists():
            return {'error': f'Нет данных за {date}'}
        
        # Прочитать все записи
        stats = {
            'date': date,
            'total': 0,
            'successful': 0,
            'failed': 0,
            'by_category': {},
            'total_confidence': 0.0
        }
        
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    record = json.loads(line)
                    stats['total'] += 1
                    
                    if record.get('status') == 'processed':
                        stats['successful'] += 1
                        classification = record.get('classification', {})
                        category = classification.get('category', 'UNKNOWN')
                        stats['by_category'][category] = stats['by_category'].get(category, 0) + 1
                        stats['total_confidence'] += classification.get('confidence', 0)
                    else:
                        stats['failed'] += 1
                        
                except json.JSONDecodeError:
                    continue
        
        # Вычислить среднюю уверенность
        if stats['successful'] > 0:
            stats['avg_confidence'] = round(stats['total_confidence'] / stats['successful'], 2)
        else:
            stats['avg_confidence'] = 0.0
        
        del stats['total_confidence']  # Удалить промежуточное значение
        
        return stats


# Создать глобальный экземпляр логгера классификации
classification_logger = ClassificationLogger()


def log_batch_processing_start(count: int):
    """
    Логировать начало пакетной обработки
    ЗАЧЕМ: Отметить начало обработки группы email
    """
    logger.info(f"BATCH_START | Count={count} email to process")


def log_batch_processing_end(stats: Dict[str, Any]):
    """
    Логировать завершение пакетной обработки
    ЗАЧЕМ: Вывести итоговую статистику обработки
    """
    logger.info(
        f"BATCH_END | Total={stats.get('total', 0)} | "
        f"Successful={stats.get('successful', 0)} | "
        f"Failed={stats.get('failed', 0)} | "
        f"SuccessRate={stats.get('success_rate', 0):.1f}%"
    )
