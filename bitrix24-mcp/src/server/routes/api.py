"""
API endpoints для управления и мониторинга
ЗАЧЕМ: REST API для ручной обработки, статистики, health check
Затрагивает: EmailProcessor, статистика, логи
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from typing import List, Dict, Any
import sys
import os
import html

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

from src.server.models import (
    HealthResponse,
    ProcessEmailRequest,
    BatchProcessRequest,
    EmailClassificationResult,
    StatsResponse
)
from src.server.config import settings
# Используем НОВЫЙ процессор с Yandex GPT и классификацией клиентов
from src.services.email_processor import email_processor, initialize_processor
from src.utils.logger import logger, classification_logger
from src.tools.bitrix_client import b24
from src.tools.lists_tools import get_list_elements, add_list_element

# Создать router
router = APIRouter(tags=["api"])

# Инициализируем новый процессор при старте модуля
import asyncio
try:
    asyncio.create_task(initialize_processor())
except RuntimeError:
    # Если event loop еще не запущен, инициализация произойдет при первом запросе
    pass


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint
    ЗАЧЕМ: Проверка работоспособности сервера и подключений
    
    Returns:
        HealthResponse: Статус сервера и компонентов
    """
    # Проверить подключение к Битрикс24
    # ЗАЧЕМ: Убедиться что API доступен
    bitrix24_ok = False
    try:
        # Простой запрос для проверки (user.current работает с вебхуками)
        result = await b24.call('user.current', {})
        bitrix24_ok = bool(result)
    except Exception as e:
        logger.warning(f"⚠️  Битрикс24 недоступен: {e}")
    
    # Проверить процессор
    # ЗАЧЕМ: Убедиться что процессор инициализирован
    processor_ok = email_processor is not None
    
    # Определить общий статус
    # ЗАЧЕМ: Показать работоспособность системы
    status = "healthy" if (bitrix24_ok and processor_ok) else "unhealthy"
    
    return HealthResponse(
        status=status,
        version=settings.app_version,
        bitrix24_connected=bitrix24_ok,
        ai_agent_ready=processor_ok
    )


@router.post("/process", response_model=EmailClassificationResult)
async def process_single_email(request: ProcessEmailRequest):
    """
    Обработать один email по ID
    ЗАЧЕМ: Ручная обработка конкретного email через API
    
    Args:
        request: ID email дела
    
    Returns:
        EmailClassificationResult: Результат классификации
    """
    logger.info(f"📧 API запрос на обработку email ID: {request.email_id}")
    
    try:
        # Инициализируем процессор если еще не инициализирован
        if not email_processor.category_manager.categories_loaded:
            await initialize_processor()
        
        # Обработать email через новый процессор
        result = await email_processor.process_single_email_by_id(request.email_id)
        
        if result.get('success'):
            # Новый формат результата
            return EmailClassificationResult(
                email_id=str(request.email_id),
                subject=result.get('subject', ''),
                sender=result.get('sender', 'Unknown'),
                category=result.get('category', 'Unknown'),
                confidence=result.get('confidence', 0) / 100.0,  # Конвертируем в 0-1
                reason=f"Classified with {result.get('confidence', 0)}% confidence",
                sender_type='Unknown',
                keywords_found=[],
                needs_manual_review=result.get('confidence', 0) < 80
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Ошибка обработки: {result.get('error', 'Unknown')}"
            )
            
    except Exception as e:
        logger.error(f"❌ Ошибка API обработки: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/batch", response_model=List[EmailClassificationResult])
async def process_batch_emails(request: BatchProcessRequest):
    """
    Пакетная обработка email
    ЗАЧЕМ: Обработать несколько email за один запрос
    
    Args:
        request: Параметры пакетной обработки
    
    Returns:
        List[EmailClassificationResult]: Результаты классификации
    """
    logger.info(f"📧 API запрос на пакетную обработку: limit={request.limit}")
    
    try:
        # Инициализируем процессор если еще не инициализирован
        if not email_processor.category_manager.categories_loaded:
            await initialize_processor()
        
        # Обработать пакет через новый процессор
        batch_result = await email_processor.process_batch(
            batch_size=request.limit,
            force=False
        )
        
        # Преобразовать в response модели
        response = []
        if batch_result.get('success'):
            results = batch_result.get('results', [])
            for result in results:
                if result.get('success'):
                    response.append(EmailClassificationResult(
                        email_id=str(result.get('email_id')),
                        subject=result.get('subject', ''),
                        sender='Unknown',
                        category=result.get('category', 'Unknown'),
                        confidence=result.get('confidence', 0) / 100.0,
                        reason=f"Classified with {result.get('confidence', 0)}% confidence",
                        sender_type='Unknown',
                        keywords_found=[],
                        needs_manual_review=result.get('confidence', 0) < 80
                    ))
        
        logger.info(f"✅ Обработано {len(response)} email")
        return response
        
    except Exception as e:
        logger.error(f"❌ Ошибка пакетной обработки: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=StatsResponse)
async def get_stats(date: str = None):
    """
    Получить статистику за день
    ЗАЧЕМ: Метрики работы системы
    
    Args:
        date: Дата в формате YYYY-MM-DD (по умолчанию сегодня)
    
    Returns:
        StatsResponse: Статистика обработки
    """
    try:
        stats = classification_logger.get_daily_stats(date)
        
        if 'error' in stats:
            raise HTTPException(status_code=404, detail=stats['error'])
        
        return StatsResponse(
            total=stats['total'],
            successful=stats['successful'],
            failed=stats['failed'],
            success_rate=round(stats['successful'] / stats['total'] * 100, 2) if stats['total'] > 0 else 0,
            by_category=stats['by_category'],
            avg_confidence=stats.get('avg_confidence')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Ошибка получения статистики: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/test", response_class=HTMLResponse)
async def test_endpoint():
    """
    Тестовый endpoint для проверки работы системы
    ЗАЧЕМ: Выполнить тестовый код и показать результаты в браузере
    
    Returns:
        HTML страница с результатами теста
    """
    logger.info("🧪 Запущен тестовый endpoint /test")
    
    # Собрать результаты тестов
    test_results = []
    
    # Тест 1: Проверка настроек
    try:
        test_results.append({
            "name": "Проверка настроек",
            "status": "✅ OK",
            "details": f"App: {settings.app_name} v{settings.app_version}<br>"
                      f"Debug: {settings.debug}<br>"
                      f"AI Agent: {'Real' if settings.use_real_ai else 'Mock'}"
        })
    except Exception as e:
        test_results.append({
            "name": "Проверка настроек",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 2: Проверка подключения к Битрикс24
    try:
        result = await b24.call('user.current', {})
        # Результат может быть напрямую в result или в result['result']
        user_data = result if isinstance(result, dict) and 'ID' in result else result.get('result', {})
        test_results.append({
            "name": "Подключение к Битрикс24",
            "status": "✅ OK",
            "details": f"Подключение установлено<br>User ID: {user_data.get('ID', 'N/A')}<br>Name: {user_data.get('NAME', 'N/A')} {user_data.get('LAST_NAME', '')}"
        })
    except Exception as e:
        test_results.append({
            "name": "Подключение к Битрикс24",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 3: Проверка AI агента
    try:
        test_classification = await ai_agent.classify_email({
            'subject': "Тестовое письмо",
            'description': "Это тестовое письмо для проверки работы AI агента",
            'sender': "test@example.com"
        })
        test_results.append({
            "name": "AI Агент",
            "status": "✅ OK",
            "details": f"Категория: {test_classification['category']}<br>"
                      f"Confidence: {test_classification['confidence']}<br>"
                      f"Reason: {test_classification['reason']}"
        })
    except Exception as e:
        test_results.append({
            "name": "AI Агент",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 4: Проверка EmailProcessor
    try:
        stats = EmailProcessorStats()
        test_results.append({
            "name": "Email Processor",
            "status": "✅ OK",
            "details": f"Инициализирован<br>"
                      f"Total processed: {stats.total_processed}<br>"
                      f"Successful: {stats.successful}<br>"
                      f"Failed: {stats.failed}"
        })
    except Exception as e:
        test_results.append({
            "name": "Email Processor",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 5: Проверка работы с Универсальными списками (чтение)
    try:
        lists_result = await get_list_elements(
            iblock_id=215, 
            iblock_type_id="lists_socnet",  # Для списков в рабочих группах
            limit=3
        )
        
        if lists_result.get('success'):
            elements_info = f"Найдено элементов: {lists_result.get('count', 0)}<br>"
            elements = lists_result.get('elements', [])
            if elements:
                elements_info += "<br><b>Первый элемент (все поля):</b><br>"
                first_elem = elements[0]
                for key in sorted(first_elem.keys()):
                    value = first_elem.get(key)
                    if value:
                        # Обрезаем длинные значения
                        value_str = str(value)[:200] if len(str(value)) > 200 else str(value)
                        elements_info += f"- <b>{key}</b>: {html.escape(value_str)}<br>"
            
            test_results.append({
                "name": "Универсальные списки - Чтение",
                "status": "✅ OK",
                "details": elements_info
            })
        else:
            test_results.append({
                "name": "Универсальные списки - Чтение",
                "status": "⚠️ WARNING",
                "details": f"Не удалось получить элементы: {lists_result.get('error')}<br>"
                          "Возможно, нужно указать правильный IBLOCK_ID"
            })
    except Exception as e:
        test_results.append({
            "name": "Универсальные списки - Чтение",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 6: Проверка создания элемента в списке (ОТКЛЮЧЕН)
    # Тест временно отключен - не создаем тестовые элементы
    
    # Поиск email с файлом для тестов 7-9
    test_email_id = None
    try:
        # Ищем последние email дела с файлами
        activities_result = await b24.call('crm.activity.list', {
            'filter': {
                'PROVIDER_ID': 'CRM_EMAIL',
                'DIRECTION': 1  # Входящие
            },
            'select': ['ID', 'SUBJECT', 'FILES'],
            'order': {'ID': 'DESC'},
            'start': 0
        })
        
        if isinstance(activities_result, dict) and 'result' in activities_result:
            activities = activities_result['result']
        else:
            activities = activities_result if isinstance(activities_result, list) else []
        
        # Ищем первое письмо с файлами
        for activity in activities[:20]:  # Проверяем последние 20 писем
            activity_id = activity.get('ID')
            # Получаем детали для проверки FILES
            detail = await b24.call('crm.activity.get', {
                'id': activity_id,
                'select': ['ID', 'SUBJECT', 'FILES']
            })
            
            if isinstance(detail, dict) and 'result' in detail:
                email_data = detail['result']
            else:
                email_data = detail if isinstance(detail, dict) else {}
            
            files = email_data.get('FILES', [])
            if files and len(files) > 0:
                test_email_id = activity_id
                break
    except Exception as e:
        # В случае ошибки оставляем None
        pass
    
    # Тест 7: Получение email дела с текстом и файлами
    try:
        if not test_email_id:
            test_results.append({
                "name": "Email дело - Чтение",
                "status": "⚠️ WARNING",
                "details": "Не найдено входящих email с файлами в последних 20 письмах"
            })
        else:
            # Получаем конкретное письмо напрямую
            activity_detail = await b24.call('crm.activity.get', {'id': test_email_id})
            
            # Парсим результат
            if isinstance(activity_detail, dict) and 'result' in activity_detail:
                email = activity_detail['result']
            else:
                email = activity_detail if isinstance(activity_detail, dict) else {}
            
            if email:
                subject = email.get('SUBJECT', 'Без темы')
                description = email.get('DESCRIPTION', '')
                direction = "Входящее" if email.get('DIRECTION') == '1' else "Исходящее"
                
                # Обрезаем текст для отображения
                desc_preview = description[:200] if description else "Нет текста"
                
                test_results.append({
                    "name": "Email дело - Чтение",
                    "status": "✅ OK",
                    "details": f"Email ID: {test_email_id}<br>"
                              f"Направление: {direction}<br>"
                              f"Тема: {subject}<br>"
                              f"Текст (начало): {html.escape(desc_preview)}..."
                })
            else:
                test_results.append({
                    "name": "Email дело - Чтение",
                    "status": "⚠️ WARNING",
                    "details": f"Не удалось получить письмо ID {test_email_id}"
                })
    except Exception as e:
        test_results.append({
            "name": "Email дело - Чтение",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 8: Получение файлов из email (расширенная отладка)
    try:
        if not test_email_id:
            test_results.append({
                "name": "Email файлы - Отладка",
                "status": "⚠️ WARNING",
                "details": "Не найдено входящих email с файлами для отладки"
            })
        else:
            # Прямой запрос к API для отладки - явно запросим FILES
            activity_detail = await b24.call('crm.activity.get', {
                'id': test_email_id,
                'select': ['*', 'FILES', 'STORAGE_ELEMENT_IDS']
            })
            
            # Парсим результат
            if isinstance(activity_detail, dict) and 'result' in activity_detail:
                activity_data = activity_detail['result']
            else:
                activity_data = activity_detail if isinstance(activity_detail, dict) else {}
            
            # Проверим все возможные поля с файлами
            files_raw = activity_data.get('FILES', [])
            storage_type_id = activity_data.get('STORAGE_TYPE_ID')
            storage_element_ids = activity_data.get('STORAGE_ELEMENT_IDS', [])
            communications = activity_data.get('COMMUNICATIONS', [])
            description = activity_data.get('DESCRIPTION', '')
            
            debug_info = f"Email ID: {test_email_id}<br><br>"
            debug_info += f"<b>Поля с файлами:</b><br>"
            debug_info += f"FILES: {len(files_raw) if isinstance(files_raw, list) else type(files_raw).__name__}<br>"
            
            # Покажем содержимое FILES
            if files_raw and isinstance(files_raw, list):
                debug_info += f"<br><b>Содержимое FILES:</b><br>"
                for i, file_item in enumerate(files_raw[:5]):
                    debug_info += f"<br>Файл {i+1}:<br>"
                    if isinstance(file_item, dict):
                        for key, value in file_item.items():
                            debug_info += f"  - {key}: {html.escape(str(value)[:100])}<br>"
                        
                        # Попытка получить файл через disk.file.get
                        file_id = file_item.get('id') or file_item.get('ID') or file_item.get('fileId')
                        file_url = file_item.get('url') or file_item.get('URL')
                        
                        # Показываем CRM URL
                        if file_url:
                            debug_info += f"  <b>CRM URL:</b> {html.escape(file_url[:150])}<br>"
                        
                        # Попытка получить через disk.file.get
                        if file_id:
                            try:
                                disk_file = await b24.call('disk.file.get', {'id': file_id})
                                
                                # Ответ может быть напрямую dict или в result
                                if isinstance(disk_file, dict) and 'result' in disk_file:
                                    disk_data = disk_file['result']
                                elif isinstance(disk_file, dict) and 'ID' in disk_file:
                                    # Ответ напрямую без обертки result
                                    disk_data = disk_file
                                else:
                                    disk_data = None
                                
                                if disk_data and 'ID' in disk_data:
                                    debug_info += f"  <b>✅ disk.file.get успешно:</b><br>"
                                    debug_info += f"    - NAME: {disk_data.get('NAME', 'N/A')}<br>"
                                    debug_info += f"    - SIZE: {disk_data.get('SIZE', 'N/A')} bytes<br>"
                                    debug_info += f"    - FILE_ID: {disk_data.get('FILE_ID', 'N/A')}<br>"
                                    download_url = disk_data.get('DOWNLOAD_URL', 'N/A')
                                    if download_url != 'N/A':
                                        # Показываем полный URL без обрезки
                                        debug_info += f"    - DOWNLOAD_URL: <span style='word-break: break-all;'>{html.escape(str(download_url))}</span><br>"
                                    else:
                                        debug_info += f"    - ⚠️ DOWNLOAD_URL отсутствует<br>"
                                elif isinstance(disk_file, dict) and 'error' in disk_file:
                                    debug_info += f"  <b>❌ Ошибка API:</b> {disk_file.get('error_description', disk_file.get('error'))}<br>"
                                else:
                                    debug_info += f"  <b>⚠️ Неожиданный формат:</b> {html.escape(str(disk_file)[:200])}<br>"
                            except Exception as e:
                                debug_info += f"  <b>❌ Exception:</b> {str(e)[:200]}<br>"
                    else:
                        debug_info += f"  {html.escape(str(file_item)[:100])}<br>"
            
            debug_info += f"<br>STORAGE_TYPE_ID: {storage_type_id}<br>"
            debug_info += f"STORAGE_ELEMENT_IDS: {len(storage_element_ids) if isinstance(storage_element_ids, list) else type(storage_element_ids).__name__}<br>"
            debug_info += f"COMMUNICATIONS: {len(communications) if isinstance(communications, list) else type(communications).__name__}<br>"
            
            # Проверим DESCRIPTION на наличие ссылок на файлы
            if 'disk/download' in description or 'attachment' in description.lower():
                debug_info += f"<br>⚠️ В DESCRIPTION есть упоминания файлов!<br>"
            
            # DESCRIPTION не выводим - слишком большой и ломает HTML
            debug_info += f"<br><b>DESCRIPTION:</b> {len(description)} символов<br>"
            
            # Покажем все ключи activity_data (кроме DESCRIPTION)
            debug_info += f"<br><b>Все поля activity:</b><br>"
            for key in sorted(activity_data.keys())[:30]:
                value = activity_data[key]
                if value and key not in ['SETTINGS', 'DESCRIPTION']:
                    debug_info += f"- {key}: {html.escape(str(value)[:80])}<br>"
            
            test_results.append({
                "name": "Email файлы - Отладка",
                "status": "🔍 DEBUG",
                "details": debug_info
            })
    except Exception as e:
        test_results.append({
            "name": "Email файлы - Отладка",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 9: Анализ письма через Yandex GPT
    # Инициализируем переменные для использования в следующих тестах
    email = None
    result = None
    categories = []
    
    try:
        from src.agents.yandex_gpt import YandexGPTClient
        
        # Проверяем наличие API ключа
        yandex_api_key = os.getenv('YANDEX_GPT_API_KEY')
        yandex_folder_id = os.getenv('YANDEX_FOLDER_ID')
        
        if yandex_api_key and yandex_folder_id:
            # Получаем все категории из УС (ID=215)
            lists_result = await get_list_elements(
                iblock_id=215, 
                iblock_type_id="lists_socnet",
                limit=50  # Получаем все категории
            )
            
            categories = []
            if lists_result.get('success') and lists_result.get('elements'):
                for element in lists_result['elements']:
                    # Извлекаем данные категории
                    category_id = element.get('ID')  # ID элемента в УС
                    category_name = element.get('NAME', 'Без названия')
                    
                    # Извлекаем промпт из PROPERTY_1929
                    property_1929 = element.get('PROPERTY_1929')
                    category_prompt = None
                    
                    if property_1929 and isinstance(property_1929, dict):
                        first_value = next(iter(property_1929.values()), None)
                        if isinstance(first_value, dict):
                            category_prompt = first_value.get('TEXT', '')
                        else:
                            category_prompt = str(first_value) if first_value else None
                    else:
                        category_prompt = str(property_1929) if property_1929 else None
                    
                    # Извлекаем поток из PROPERTY_1930
                    property_1930 = element.get('PROPERTY_1930')
                    workflow = None
                    if property_1930 and isinstance(property_1930, dict):
                        first_value = next(iter(property_1930.values()), None)
                        workflow = str(first_value) if first_value else None
                    else:
                        workflow = str(property_1930) if property_1930 else None
                    
                    if category_prompt:
                        categories.append({
                            'id': category_id,  # ID элемента в УС
                            'name': category_name,
                            'prompt': category_prompt,
                            'workflow': workflow
                        })
            
            # Используем найденный email ID из поиска выше
            # Получаем письмо для анализа
            if not test_email_id:
                test_results.append({
                    "name": "Yandex GPT - Анализ письма",
                    "status": "⚠️ WARNING",
                    "details": "Не найдено входящих email с файлами для анализа"
                })
            elif test_email_id:
                activity_detail = await b24.call('crm.activity.get', {'id': test_email_id})
                
                if isinstance(activity_detail, dict) and 'result' in activity_detail:
                    email = activity_detail['result']
                else:
                    email = activity_detail if isinstance(activity_detail, dict) else {}
                
                if email:
                    subject = email.get('SUBJECT', '')
                    description_full = email.get('DESCRIPTION', '')
                    
                    # Получаем файлы через disk.file.get
                    from src.tools.file_tools import get_email_attachments, download_file_content
                    files_result = await get_email_attachments(test_email_id)
                    
                    attachments = []
                    files_content = []
                    
                    if files_result.get('success') and files_result.get('files'):
                        for file_meta in files_result['files']:
                            attachments.append({
                                'id': file_meta.get('id'),
                                'name': file_meta.get('name'),
                                'size': file_meta.get('size'),
                                'download_url': file_meta.get('download_url')
                            })
                            
                            # Скачиваем текстовые файлы (до 2 МБ)
                            download_url = file_meta.get('download_url')
                            if download_url:
                                file_result = await download_file_content(download_url, max_size_mb=2)
                                if file_result.get('success'):
                                    files_content.append({
                                        'name': file_meta.get('name'),
                                        'size': file_result.get('size'),
                                        'content_type': file_result.get('content_type'),
                                        'content': file_result.get('content')
                                    })
                    
                    # Всегда используем полный текст письма (до 5000 символов)
                    description = description_full[:5000]
                    
                    # Проверяем наличие категорий
                    if not categories:
                        test_results.append({
                            "name": "Yandex GPT - Анализ письма",
                            "status": "⚠️ WARNING",
                            "details": "УС пуст или категории не найдены. Добавьте категории в УС ID=215"
                        })
                    else:
                        # Инициализируем клиент
                        gpt_client = YandexGPTClient()
                        
                        # Формируем список категорий для промпта
                        categories_prompt = ""
                        for i, category in enumerate(categories, 1):
                            categories_prompt += f"   {i}. {category['name']}: {category['prompt']}\n"
                        
                        # Анализируем письмо один раз со всеми категориями
                        analysis = await gpt_client.analyze_email(
                            subject=subject,
                            description=description,
                            attachments=files_content if files_content else None,
                            custom_prompt=categories_prompt
                        )
                        
                        if analysis.get('success'):
                            response = analysis.get('response', '').strip()
                            
                            # Пытаемся распарсить JSON ответ
                            import json
                            try:
                                # Извлекаем JSON из ответа (может быть обернут в ```json```)
                                json_start = response.find('{')
                                json_end = response.rfind('}') + 1
                                if json_start >= 0 and json_end > json_start:
                                    json_str = response[json_start:json_end]
                                    # Сохраняем result для использования в следующих тестах
                                    result = json.loads(json_str)
                                    
                                    # Формируем детальный результат
                                    details = f"<b>Категория:</b> {result.get('category', 'Не определена')}<br>"
                                    details += f"<b>Обоснование категории:</b> {result.get('category_reasoning', 'Не указано')}<br>"
                                    details += f"<b>Уверенность в категории:</b> {result.get('confidence', 0)}%<br>"
                                    details += f"<b>Тип отправителя:</b> {result.get('sender_type', 'Не определен')}<br>"
                                    details += f"<b>Основная тема:</b> {result.get('main_topic', 'Не определена')}<br>"
                                    details += f"<b>Срочность:</b> {'Да' if result.get('urgent') else 'Нет'}<br>"
                                    details += f"<b>Приоритет:</b> {result.get('priority', 'Не определен')}<br>"
                                    
                                    # Ключевая информация
                                    key_info = result.get('key_info', {})
                                    if key_info.get('dates'):
                                        details += f"<b>Даты:</b> {', '.join(key_info['dates'])}<br>"
                                    if key_info.get('amounts'):
                                        details += f"<b>Суммы:</b> {', '.join(map(str, key_info['amounts']))}<br>"
                                    if key_info.get('contacts'):
                                        details += f"<b>Контакты:</b> {', '.join(key_info['contacts'])}<br>"
                                    if key_info.get('extracted_from_files'):
                                        details += f"<b>Из файлов:</b> {html.escape(str(key_info['extracted_from_files'])[:200])}...<br>"
                                    
                                    details += f"<br><b>Резюме:</b> {result.get('summary', 'Нет резюме')}<br>"
                                    
                                    files_info = f"<b>Файлов обработано:</b> {len(files_content)}<br><br>" if files_content else ""
                                    test_results.append({
                                        "name": "Yandex GPT - Анализ письма",
                                        "status": "✅ OK",
                                        "details": files_info + details
                                    })
                                else:
                                    # JSON не найден, показываем сырой ответ
                                    test_results.append({
                                        "name": "Yandex GPT - Анализ письма",
                                        "status": "⚠️ WARNING",
                                        "details": f"Ответ получен, но JSON не распознан:<br>{html.escape(response[:500])}"
                                    })
                            except json.JSONDecodeError as e:
                                # Ошибка парсинга JSON
                                test_results.append({
                                    "name": "Yandex GPT - Анализ письма",
                                    "status": "⚠️ WARNING",
                                    "details": f"Ошибка парсинга JSON: {str(e)}<br>Ответ: {html.escape(response[:500])}"
                                })
                        else:
                            # Ошибка API
                            test_results.append({
                                "name": "Yandex GPT - Анализ письма",
                                "status": "❌ FAIL",
                                "details": f"Ошибка API: {analysis.get('error', 'Неизвестная ошибка')}"
                            })
                else:
                    test_results.append({
                        "name": "Yandex GPT - Анализ письма",
                        "status": "⚠️ WARNING",
                        "details": "Не удалось получить письмо для анализа"
                    })
        else:
            test_results.append({
                "name": "Yandex GPT - Анализ письма",
                "status": "⚠️ WARNING",
                "details": "YANDEX_GPT_API_KEY или YANDEX_FOLDER_ID не настроены в .env"
            })
    except Exception as e:
        test_results.append({
            "name": "Yandex GPT - Анализ письма",
            "status": "❌ FAIL",
            "details": str(e)
        })
    
    # Тест 6: Запись результата анализа в УС ID=227
    try:
        # Проверяем что у нас есть результат анализа
        if test_email_id and email is not None and result is not None:
            from src.tools.lists_tools import add_list_element
            
            # Получаем данные из email
            subject = email.get('SUBJECT', '')
            description = email.get('DESCRIPTION', '')
            owner_id = email.get('OWNER_ID', '')
            owner_type_id = email.get('OWNER_TYPE_ID', '')
            
            # Формируем ссылку на дело
            owner_type_map = {
                '1': 'lead',
                '2': 'deal',
                '3': 'contact',
                '4': 'company'
            }
            owner_type = owner_type_map.get(str(owner_type_id), 'unknown')
            
            # Получаем домен из настроек
            bitrix_domain = os.getenv('BITRIX24_DOMAIN', 'your-portal.bitrix24.ru')
            deal_url = f"https://{bitrix_domain}/crm/{owner_type}/details/{owner_id}/"
            
            # Находим подходящую категорию из УС 215
            matched_category_name = result.get('category', '')
            matched_category_id = None
            matched_workflow = None
            
            for cat in categories:
                if cat['name'] == matched_category_name or matched_category_name in cat['name']:
                    matched_category_id = cat.get('id')  # ID элемента в УС
                    matched_category_name = cat['name']
                    matched_workflow = cat.get('workflow', '')
                    break
            
            # Формируем данные для записи в УС 227
            import time
            element_code = f"email_{test_email_id}_{int(time.time())}"  # Уникальный код элемента
            
            fields = {
                'NAME': subject,  # Название (Тема письма)
                'PROPERTY_1956': str(test_email_id),  # ID дела (activity ID письма)
                'PROPERTY_1957': deal_url,  # Ссылка на дело (на связанную сущность CRM)
                'PROPERTY_1958': description[:5000],  # Тело письма (ограничение 5000 символов)
                'PROPERTY_1959': str(result.get('key_info', {}).get('extracted_from_files', '')),  # Разбор вложений (OCR)
                'PROPERTY_1960': str(matched_category_id) if matched_category_id else '',  # Категория (ID элемента из УС 215)
                'PROPERTY_1961': matched_category_name,  # Название категории
                'PROPERTY_1962': matched_workflow or '',  # Поток
                'PROPERTY_1963': result.get('category_reasoning', ''),  # Обоснование разбора
                'PROPERTY_1964': str(result.get('confidence', 0))  # Уверенность в классификации %
            }
            
            # Записываем элемент в УС 227
            add_result = await add_list_element(
                iblock_id=227,
                iblock_type_id="lists_socnet",
                element_code=element_code,
                fields=fields
            )
            
            if add_result.get('success'):
                element_id = add_result.get('element_id')
                test_results.append({
                    "name": "Запись в УС ID=227 (История анализа)",
                    "status": "✅ OK",
                    "details": f"""<b>Элемент создан:</b> ID={element_id}<br>
<b>Категория:</b> {matched_category_name} (ID={matched_category_id or 'не найдена'})<br>
<b>Уверенность:</b> {result.get('confidence')}%<br>
<b>Поток:</b> {matched_workflow or 'Не определен'}<br>
<b>ID письма (activity):</b> {test_email_id}<br>
<b>Связанная сущность CRM:</b> {owner_type} #{owner_id}<br>
<b>Ссылка на сущность:</b> <a href="{deal_url}" target="_blank">{deal_url}</a>"""
                })
            else:
                test_results.append({
                    "name": "Запись в УС ID=227 (История анализа)",
                    "status": "❌ FAIL",
                    "details": f"Ошибка записи: {add_result.get('error', 'Неизвестная ошибка')}"
                })
        else:
            test_results.append({
                "name": "Запись в УС ID=227 (История анализа)",
                "status": "⚠️ WARNING",
                "details": "Нет данных для записи (требуется успешный анализ письма)"
            })
    except Exception as e:
        test_results.append({
            "name": "Запись в УС ID=227 (История анализа)",
            "status": "❌ FAIL",
            "details": f"Исключение: {str(e)}"
        })
    
    # Сформировать HTML страницу
    html_content = f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Тестовая страница - {settings.app_name}</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }}
            .container {{
                background: white;
                border-radius: 10px;
                padding: 30px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }}
            h1 {{
                color: #333;
                border-bottom: 3px solid #667eea;
                padding-bottom: 10px;
                margin-bottom: 30px;
            }}
            .test-card {{
                background: #f8f9fa;
                border-left: 4px solid #667eea;
                padding: 20px;
                margin-bottom: 20px;
                border-radius: 5px;
                transition: transform 0.2s;
            }}
            .test-card:hover {{
                transform: translateX(5px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            .test-name {{
                font-size: 1.2em;
                font-weight: bold;
                color: #333;
                margin-bottom: 10px;
            }}
            .test-status {{
                font-size: 1.1em;
                margin-bottom: 10px;
            }}
            .test-details {{
                color: #666;
                line-height: 1.6;
                padding: 10px;
                background: white;
                border-radius: 3px;
            }}
            .footer {{
                text-align: center;
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                color: #666;
            }}
            .timestamp {{
                background: #667eea;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                display: inline-block;
                margin-bottom: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧪 Тестовая страница - {settings.app_name}</h1>
            <div class="timestamp">
                📅 Версия: {settings.app_version} | 🕐 Тест выполнен: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
            
            <h2>Результаты тестов:</h2>
    """
    
    # Добавить результаты тестов
    for test in test_results:
        html_content += f"""
            <div class="test-card">
                <div class="test-name">{test['name']}</div>
                <div class="test-status">{test['status']}</div>
                <div class="test-details">{test['details']}</div>
            </div>
        """
    
    html_content += """
            <div class="footer">
                <p>💡 Этот endpoint создан для тестирования системы</p>
                <p>📚 Документация API: <a href="/docs">/docs</a></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    logger.info("✅ Тестовый endpoint выполнен успешно")
    return html_content


@router.get("/lists/{iblock_id}/elements")
async def get_lists_elements_endpoint(
    iblock_id: int,
    element_id: int = None,
    limit: int = 50
):
    """
    Получить элементы универсального списка
    ЗАЧЕМ: API для чтения данных из универсальных списков Битрикс24
    
    Args:
        iblock_id: ID инфоблока (списка)
        element_id: ID конкретного элемента (опционально)
        limit: Максимальное количество результатов
    
    Returns:
        JSON с элементами списка
    """
    logger.info(f"📋 API запрос: получение элементов списка {iblock_id}")
    
    try:
        result = await get_list_elements(
            iblock_id=iblock_id,
            element_id=element_id,
            limit=limit
        )
        
        if result.get('success'):
            return {
                "success": True,
                "count": result.get('count'),
                "elements": result.get('elements')
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get('error', 'Ошибка получения элементов')
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Ошибка получения элементов списка: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/lists/{iblock_id}/elements")
async def create_list_element_endpoint(
    iblock_id: int,
    element_code: str,
    fields: Dict[str, Any]
):
    """
    Создать элемент в универсальном списке
    ЗАЧЕМ: API для добавления новых записей в универсальные списки
    
    Args:
        iblock_id: ID инфоблока (списка)
        element_code: Символьный код элемента
        fields: Поля элемента (dict)
    
    Returns:
        JSON с ID созданного элемента
    """
    logger.info(f"📋 API запрос: создание элемента в списке {iblock_id}")
    
    try:
        result = await add_list_element(
            iblock_id=iblock_id,
            element_code=element_code,
            fields=fields
        )
        
        if result.get('success'):
            return {
                "success": True,
                "element_id": result.get('element_id')
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get('error', 'Ошибка создания элемента')
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Ошибка создания элемента списка: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# НОВЫЕ ENDPOINTS ДЛЯ АВТОМАТИЧЕСКОЙ ОБРАБОТКИ ПИСЕМ
# ============================================================================

@router.post("/process-emails")
async def process_emails_endpoint(
    batch_size: int = None,
    force: bool = False
):
    """
    Запустить обработку писем вручную
    ЗАЧЕМ: Ручной запуск обработки батча писем
    
    Args:
        batch_size: Количество писем для обработки (если None - из конфига)
        force: Обработать даже уже обработанные письма
    
    Returns:
        JSON с результатами обработки
    """
    logger.info(f"📧 API запрос: обработка писем (batch_size={batch_size}, force={force})")
    
    try:
        from src.services.scheduler import run_once
        
        result = await run_once(batch_size=batch_size)
        
        return {
            "success": result.get('success'),
            "processed": result.get('processed', 0),
            "successful": result.get('successful', 0),
            "failed": result.get('failed', 0),
            "message": result.get('message', ''),
            "error": result.get('error'),
            "results": result.get('results', [])
        }
    
    except Exception as e:
        logger.error(f"❌ Ошибка обработки писем: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/processing-status")
async def get_processing_status():
    """
    Получить статус обработки писем
    ЗАЧЕМ: Мониторинг текущего состояния сервиса
    
    Returns:
        JSON со статусом планировщика и процессора
    """
    logger.info("📊 API запрос: статус обработки")
    
    try:
        from src.services.scheduler import get_scheduler_status
        
        status = get_scheduler_status()
        
        return {
            "success": True,
            "scheduler": {
                "is_running": status.get('is_running'),
                "mode": status.get('mode'),
                "interval_seconds": status.get('interval_seconds'),
                "batch_size": status.get('batch_size')
            },
            "processor": status.get('processor_status', {})
        }
    
    except Exception as e:
        logger.error(f"❌ Ошибка получения статуса: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/processing-stats")
async def get_processing_stats():
    """
    Получить статистику обработки писем
    ЗАЧЕМ: Детальная статистика для мониторинга и аналитики
    
    Returns:
        JSON со статистикой обработки
    """
    logger.info("📈 API запрос: статистика обработки")
    
    try:
        from src.services.email_processor import get_processor_stats
        
        stats = get_processor_stats()
        
        return {
            "success": True,
            "stats": stats
        }
    
    except Exception as e:
        logger.error(f"❌ Ошибка получения статистики: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scheduler/start")
async def start_scheduler_endpoint(mode: str = None):
    """
    Запустить планировщик обработки
    ЗАЧЕМ: Включить автоматическую обработку писем
    
    Args:
        mode: Режим работы (manual, cron, continuous) или None для режима из конфига
    
    Returns:
        JSON с результатом запуска
    """
    logger.info(f"▶️  API запрос: запуск планировщика (mode={mode})")
    
    try:
        from src.services.scheduler import start_scheduler
        
        success = await start_scheduler(mode=mode)
        
        if success:
            return {
                "success": True,
                "message": f"Планировщик запущен в режиме {mode or 'из конфига'}"
            }
        else:
            return {
                "success": False,
                "error": "Не удалось запустить планировщик"
            }
    
    except Exception as e:
        logger.error(f"❌ Ошибка запуска планировщика: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/scheduler/stop")
async def stop_scheduler_endpoint():
    """
    Остановить планировщик обработки
    ЗАЧЕМ: Выключить автоматическую обработку писем
    
    Returns:
        JSON с результатом остановки
    """
    logger.info("⏹️  API запрос: остановка планировщика")
    
    try:
        from src.services.scheduler import stop_scheduler
        
        success = await stop_scheduler()
        
        if success:
            return {
                "success": True,
                "message": "Планировщик остановлен"
            }
        else:
            return {
                "success": False,
                "error": "Планировщик не был запущен"
            }
    
    except Exception as e:
        logger.error(f"❌ Ошибка остановки планировщика: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/categories/reload")
async def reload_categories_endpoint():
    """
    Перезагрузить категории из УС
    ЗАЧЕМ: Обновить список категорий без перезапуска сервиса
    
    Returns:
        JSON с результатом перезагрузки
    """
    logger.info("🔄 API запрос: перезагрузка категорий")
    
    try:
        from src.services.category_manager import category_manager
        
        success = await category_manager.reload_categories()
        
        if success:
            categories = category_manager.get_categories()
            return {
                "success": True,
                "message": f"Загружено {len(categories)} категорий",
                "categories": [
                    {
                        "id": cat['id'],
                        "name": cat['name'],
                        "has_prompt": bool(cat['prompt']),
                        "has_workflow": bool(cat['workflow'])
                    }
                    for cat in categories
                ]
            }
        else:
            return {
                "success": False,
                "error": "Не удалось загрузить категории"
            }
    
    except Exception as e:
        logger.error(f"❌ Ошибка перезагрузки категорий: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories")
async def get_categories_endpoint():
    """
    Получить список категорий
    ЗАЧЕМ: Просмотр загруженных категорий
    
    Returns:
        JSON со списком категорий
    """
    logger.info("📋 API запрос: список категорий")
    
    try:
        from src.services.category_manager import category_manager
        
        summary = category_manager.get_categories_summary()
        
        return {
            "success": True,
            "total": summary['total'],
            "loaded": summary['loaded'],
            "categories": summary['categories']
        }
    
    except Exception as e:
        logger.error(f"❌ Ошибка получения категорий: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process-email/{email_id}")
async def process_single_email_endpoint(email_id: int):
    """
    Обработать одно конкретное письмо
    ЗАЧЕМ: Ручная обработка конкретного письма по ID
    
    Args:
        email_id: ID письма (activity)
    
    Returns:
        JSON с результатом обработки
    """
    logger.info(f"📧 API запрос: обработка письма ID={email_id}")
    
    try:
        from src.services.email_processor import process_single_email
        
        result = await process_single_email(email_id)
        
        return {
            "success": result.get('success'),
            "email_id": email_id,
            "subject": result.get('subject'),
            "category": result.get('category'),
            "category_id": result.get('category_id'),
            "confidence": result.get('confidence'),
            "element_id": result.get('element_id'),
            "error": result.get('error'),
            "skipped": result.get('skipped', False)
        }
    
    except Exception as e:
        logger.error(f"❌ Ошибка обработки письма: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
