#!/usr/bin/env python3
"""
Главный скрипт для запуска обработки email
ЗАЧЕМ: Запуск полной цепочки Битрикс24 → MCP → ИИ → Результат
Затрагивает: EmailProcessor, AIAgent1Mock, логирование
"""

import asyncio
import sys
from datetime import datetime, timedelta

from src.integration.email_processor import EmailProcessor, EmailProcessorStats
from src.agents.ai_agent_mock import AIAgent1Mock
from src.utils.logger import (
    logger,
    classification_logger,
    log_batch_processing_start,
    log_batch_processing_end
)


async def process_emails(
    date_from: str = None,
    limit: int = 10,
    use_real_ai: bool = False
):
    """
    Обработать email из Битрикс24
    ЗАЧЕМ: Главная функция для запуска обработки
    
    Args:
        date_from: Дата начала периода (YYYY-MM-DD)
        limit: Максимальное количество email
        use_real_ai: Использовать реальный ИИ (GPT/Claude) вместо mock
    """
    logger.info("="*60)
    logger.info("🚀 Запуск обработки email из Битрикс24")
    logger.info("="*60)
    
    # Инициализация ИИ агента
    # ЗАЧЕМ: Выбрать mock или реальный ИИ
    if use_real_ai:
        logger.warning("⚠️  Реальный ИИ пока не реализован, используем mock")
        ai_agent = AIAgent1Mock()
    else:
        logger.info("🤖 Используем Mock AI Agent")
        ai_agent = AIAgent1Mock()
    
    # Создать процессор и статистику
    processor = EmailProcessor(ai_agent)
    stats = EmailProcessorStats()
    
    # Логировать начало обработки
    log_batch_processing_start(limit)
    
    try:
        # Обработать email
        # ЗАЧЕМ: Получить и классифицировать письма
        logger.info(f"📧 Получение email с {date_from or 'начала времен'}, лимит: {limit}")
        results = await processor.process_new_emails(
            date_from=date_from,
            limit=limit
        )
        
        # Обновить статистику
        stats.update(results)
        
        # Вывести результаты
        # ЗАЧЕМ: Показать что было обработано
        logger.info(f"\n{'='*60}")
        logger.info(f"📊 Результаты обработки:")
        logger.info(f"{'='*60}\n")
        
        for i, result in enumerate(results, 1):
            if result.get('status') == 'processed':
                classification = result['classification']
                
                # Сохранить в JSON лог
                classification_logger.log_classification(result)
                
                # Вывести в консоль
                print(f"{i}. ✅ Email ID: {result['email_id']}")
                print(f"   Тема: {result['subject'][:60]}...")
                print(f"   От: {result.get('sender', 'N/A')}")
                print(f"   📂 Категория: {classification['category']}")
                print(f"   🎯 Уверенность: {classification['confidence']:.0%}")
                
                if classification.get('needs_manual_review'):
                    print(f"   ⚠️  ТРЕБУЕТСЯ РУЧНАЯ ПРОВЕРКА")
                
                print(f"   💡 Причина: {classification['reason'][:80]}...")
                print()
                
            else:
                print(f"{i}. ❌ Email ID: {result.get('email_id')}")
                print(f"   Ошибка: {result.get('error')}")
                print()
        
        # Вывести итоговую статистику
        # ЗАЧЕМ: Показать общие метрики обработки
        summary = stats.get_summary()
        
        logger.info(f"{'='*60}")
        logger.info(f"📈 Итоговая статистика:")
        logger.info(f"{'='*60}")
        logger.info(f"Всего обработано: {summary['total']}")
        logger.info(f"Успешно: {summary['successful']}")
        logger.info(f"Ошибок: {summary['failed']}")
        logger.info(f"Success rate: {summary['success_rate']}%")
        logger.info(f"\nПо категориям:")
        for category, count in summary['by_category'].items():
            if count > 0:
                logger.info(f"  • {category}: {count}")
        
        # Логировать завершение
        log_batch_processing_end(summary)
        
        logger.info(f"\n{'='*60}")
        logger.info("✅ Обработка завершена успешно!")
        logger.info(f"{'='*60}\n")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}", exc_info=True)
        raise


async def show_daily_stats(date: str = None):
    """
    Показать статистику за день
    ЗАЧЕМ: Анализ работы системы за период
    
    Args:
        date: Дата в формате YYYY-MM-DD (по умолчанию сегодня)
    """
    if date is None:
        date = datetime.now().strftime('%Y-%m-%d')
    
    logger.info(f"\n📊 Статистика за {date}:")
    logger.info("="*60)
    
    stats = classification_logger.get_daily_stats(date)
    
    if 'error' in stats:
        logger.warning(f"⚠️  {stats['error']}")
        return
    
    logger.info(f"Всего обработано: {stats['total']}")
    logger.info(f"Успешно: {stats['successful']}")
    logger.info(f"Ошибок: {stats['failed']}")
    logger.info(f"Средняя уверенность: {stats['avg_confidence']:.0%}")
    logger.info(f"\nПо категориям:")
    for category, count in stats['by_category'].items():
        logger.info(f"  • {category}: {count}")
    
    logger.info("="*60)


def main():
    """
    Точка входа в приложение
    ЗАЧЕМ: Обработать аргументы командной строки и запустить обработку
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Обработка email из Битрикс24 с классификацией ИИ'
    )
    parser.add_argument(
        '--date-from',
        type=str,
        help='Дата начала периода (YYYY-MM-DD)',
        default=None
    )
    parser.add_argument(
        '--limit',
        type=int,
        help='Максимальное количество email (по умолчанию 10)',
        default=10
    )
    parser.add_argument(
        '--stats',
        type=str,
        help='Показать статистику за дату (YYYY-MM-DD)',
        default=None
    )
    parser.add_argument(
        '--today',
        action='store_true',
        help='Обработать только сегодняшние email'
    )
    parser.add_argument(
        '--real-ai',
        action='store_true',
        help='Использовать реальный ИИ (GPT/Claude)'
    )
    
    args = parser.parse_args()
    
    # Если запрошена статистика
    if args.stats:
        asyncio.run(show_daily_stats(args.stats))
        return
    
    # Определить дату начала
    date_from = args.date_from
    if args.today:
        date_from = datetime.now().strftime('%Y-%m-%d')
    
    # Запустить обработку
    asyncio.run(process_emails(
        date_from=date_from,
        limit=args.limit,
        use_real_ai=args.real_ai
    ))


if __name__ == "__main__":
    main()
