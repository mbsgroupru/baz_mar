"""
Result Writer - запись результатов анализа в УС
ЗАЧЕМ: Сохранение результатов классификации писем в УС истории
Затрагивает: УС ID=227 (настраивается в конфиге)
"""

import logging
import time
from typing import Dict, Any, Optional
from src.tools.lists_tools import add_list_element
from src.config import get_processing_config

logger = logging.getLogger(__name__)


class ResultWriter:
    """
    Класс для записи результатов анализа в УС
    ЗАЧЕМ: Централизованное управление записью результатов
    """
    
    def __init__(self):
        """Инициализация с загрузкой конфигурации"""
        self.config = get_processing_config()
        logger.info("ResultWriter инициализирован")
    
    async def write_analysis_result(
        self,
        email_data: Dict[str, Any],
        analysis_result: Dict[str, Any],
        category: Optional[Dict[str, Any]] = None,
        classification_result: Optional[Dict[str, Any]] = None,
        responsible_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Записать результат анализа письма в УС
        ЗАЧЕМ: Сохранить результаты классификации для истории
        
        Args:
            email_data: Данные письма (из EmailFetcher)
            analysis_result: Результат анализа от Yandex GPT
            category: Найденная категория из УС (опционально)
            classification_result: Результат классификации клиента (опционально)
            responsible_id: ID назначенного ответственного (опционально)
        
        Returns:
            Dict: Результат записи {'success': bool, 'element_id': int, ...}
        """
        logger.info(f"Запись результата анализа письма ID={email_data.get('id')}")
        
        try:
            # Формируем данные для записи
            fields = self._build_element_fields(
                email_data, 
                analysis_result, 
                category, 
                classification_result,
                responsible_id
            )
            
            # Генерируем уникальный код элемента
            element_code = f"email_{email_data.get('id')}_{int(time.time())}"
            
            # Логируем что записываем
            logger.debug(f"Запись в УС ID={self.config.lists.history_id}")
            logger.debug(f"Element code: {element_code}")
            logger.debug(f"Fields: {list(fields.keys())}")
            
            # Записываем в УС
            result = await add_list_element(
                iblock_id=self.config.lists.history_id,
                iblock_type_id=self.config.lists.iblock_type_id,
                element_code=element_code,
                fields=fields
            )
            
            if result.get('success'):
                element_id = result.get('element_id')
                logger.info(f"✅ Результат записан: element_id={element_id}")
                return {
                    'success': True,
                    'element_id': element_id,
                    'element_code': element_code,
                    'email_id': email_data.get('id')
                }
            else:
                error = result.get('error', 'Unknown error')
                logger.error(f"❌ Ошибка записи в УС: {error}")
                return {
                    'success': False,
                    'error': error,
                    'email_id': email_data.get('id')
                }
        
        except Exception as e:
            logger.error(f"Исключение при записи результата: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'email_id': email_data.get('id')
            }
    
    def _build_element_fields(
        self,
        email_data: Dict[str, Any],
        analysis_result: Dict[str, Any],
        category: Optional[Dict[str, Any]],
        classification_result: Optional[Dict[str, Any]] = None,
        responsible_id: Optional[int] = None
    ) -> Dict[str, str]:
        """
        Сформировать поля элемента УС
        ЗАЧЕМ: Подготовить данные в формате для УС
        
        Args:
            email_data: Данные письма
            analysis_result: Результат анализа
            category: Категория из УС
            classification_result: Результат классификации клиента (опционально)
            responsible_id: ID назначенного ответственного (опционально)
        
        Returns:
            Dict: Поля для записи в УС
        """
        # Извлекаем данные из письма
        email_id = email_data.get('id')
        subject = email_data.get('subject', '')
        description = email_data.get('description', '')
        owner_id = email_data.get('owner_id')
        owner_type_id = email_data.get('owner_type_id')
        email_responsible_id = email_data.get('responsible_id')
        
        # Извлекаем данные из анализа
        category_name = analysis_result.get('category', '')
        category_reasoning = analysis_result.get('category_reasoning', '')
        confidence = analysis_result.get('confidence', 0)
        
        # Извлекаем текст из вложений напрямую
        # ЗАЧЕМ: GPT не всегда корректно заполняет extracted_from_files, берем данные напрямую
        attachments = email_data.get('attachments', [])
        extracted_from_files = ""
        
        if attachments:
            import html
            extracted_texts = []
            unsupported_files = []
            
            for att in attachments:
                file_name = att.get('name', 'unknown')
                
                # Проверяем наличие извлеченного текста
                if att.get('extracted_text'):
                    text = att['extracted_text']
                    
                    # Ограничиваем размер текста для каждого файла
                    # ЗАЧЕМ: Избежать слишком больших полей в БД
                    max_text_length = 5000
                    original_length = len(text)
                    
                    if len(text) > max_text_length:
                        text = text[:max_text_length]
                        text += f'\n\n... (обрезано, полный текст {original_length} символов)'
                        logger.warning(f"Текст из {file_name} обрезан: {original_length} -> {max_text_length} символов")
                    
                    # Форматируем в HTML с экранированием
                    text_html = f'<h3>{html.escape(file_name)}</h3><pre>{html.escape(text)}</pre>'
                    extracted_texts.append(text_html)
                    logger.debug(f"Добавлен текст из {file_name}: {len(text)} символов")
                else:
                    # Файл был, но текст не извлечен
                    unsupported_files.append(file_name)
            
            result_parts = []
            
            if extracted_texts:
                result_parts.extend(extracted_texts)
                logger.debug(f"Извлечено текста из {len(extracted_texts)} файлов")
            
            if unsupported_files:
                warning = "<p>⚠️ Не удалось извлечь текст из файлов:</p><ul>" + "".join(f"<li>{html.escape(f)}</li>" for f in unsupported_files) + "</ul>"
                result_parts.append(warning)
                logger.warning(f"Не удалось извлечь текст из {len(unsupported_files)} файлов: {', '.join(unsupported_files)}")
            
            if result_parts:
                extracted_from_files = '\n'.join(result_parts)
        
        # Формируем ссылку на CRM сущность
        crm_link = self._build_crm_link(owner_type_id, owner_id)
        
        # Формируем ссылку на дело (activity)
        activity_link = self._build_activity_link(email_id)
        
        # Ограничиваем длину описания
        max_length = self.config.limits.max_description_length
        if len(description) > max_length:
            description = description[:max_length] + "..."
            logger.debug(f"Описание обрезано до {max_length} символов")
        
        # Формируем поля для УС
        fields = {
            'NAME': subject or f"Письмо ID={email_id}",  # Название
            'PROPERTY_1956': str(email_id),              # ID письма
            'PROPERTY_1957': crm_link,                   # Ссылка на CRM
            'PROPERTY_2016': activity_link,              # Ссылка на дело (activity)
            'PROPERTY_1958': description,                # Тело письма
            'PROPERTY_1959': extracted_from_files or '', # Разбор вложений (OCR)
            'PROPERTY_1961': category_name,              # Название категории
            'PROPERTY_1963': category_reasoning,         # Обоснование категории
            'PROPERTY_1964': str(confidence)             # Уверенность %
        }
        
        # Добавляем ID категории и workflow если категория найдена
        if category:
            fields['PROPERTY_1960'] = str(category['id'])      # ID категории из УС 215
            fields['PROPERTY_1962'] = str(category['workflow']) # ID потока
            logger.debug(f"Категория: {category['name']} (ID={category['id']}, "
                        f"Workflow={category['workflow']})")
        else:
            logger.warning(f"Категория '{category_name}' не найдена в УС, "
                          f"записываем только название")
        
        # Добавляем поля классификации клиента если есть
        if classification_result:
            classification = classification_result.get('classification')
            dealer_id = classification_result.get('dealer_id')
            
            if classification:
                fields['PROPERTY_1971'] = str(classification)  # Классификация
                logger.debug(f"Классификация: {classification}")
            
            if dealer_id:
                fields['PROPERTY_1972'] = str(dealer_id)  # ID Дилера
                logger.debug(f"ID Дилера: {dealer_id}")
        
        # Добавляем ответственного за дело CRM если есть
        if email_responsible_id:
            fields['PROPERTY_2022'] = str(email_responsible_id)  # Ответственный за дело CRM
            logger.debug(f"Ответственный за дело CRM: {email_responsible_id}")
        
        # Добавляем назначенного ответственного если есть
        if responsible_id:
            fields['PROPERTY_1973'] = str(responsible_id)  # Ответственный (назначенный)
            logger.debug(f"Назначенный ответственный: {responsible_id}")
        
        return fields
    
    def _build_activity_link(
        self,
        activity_id: Optional[int]
    ) -> str:
        """
        Сформировать ссылку на дело (activity) в Bitrix24
        ЗАЧЕМ: Создать URL для перехода к делу/активности через слайдер
        
        Args:
            activity_id: ID дела (activity)
        
        Returns:
            str: URL ссылка на дело
        """
        if not activity_id:
            logger.debug("Нет ID дела")
            return ""
        
        # Получаем домен из конфига сервера
        from src.server.config import settings
        domain = settings.bitrix24_domain
        
        if not domain:
            logger.warning("Домен Bitrix24 не настроен в конфиге")
            return ""
        
        # Формируем URL для открытия дела через слайдер
        url = (f"https://{domain}/bitrix/components/bitrix/crm.activity.planner/"
               f"slider.php?ajax_action=ACTIVITY_VIEW&IFRAME=Y&IFRAME_TYPE=SIDE_SLIDER"
               f"&activity_id={activity_id}")
        
        logger.debug(f"Ссылка на дело: {url}")
        return url
    
    def _build_crm_link(
        self,
        owner_type_id: Optional[str],
        owner_id: Optional[str]
    ) -> str:
        """
        Сформировать ссылку на CRM сущность
        ЗАЧЕМ: Создать URL для перехода к связанной сущности
        
        Args:
            owner_type_id: Тип сущности (1=lead, 2=deal, 3=contact, 4=company)
            owner_id: ID сущности
        
        Returns:
            str: URL ссылка на сущность
        """
        if not owner_type_id or not owner_id:
            logger.debug("Нет данных о связанной CRM сущности")
            return ""
        
        # Получаем домен из конфига сервера
        from src.server.config import settings
        domain = settings.bitrix24_domain
        
        if not domain:
            logger.warning("Домен Bitrix24 не настроен в конфиге")
            return ""
        
        # Определяем тип сущности
        entity_type = self.config.crm_types.get_type_name(str(owner_type_id))
        
        if entity_type == "unknown":
            logger.warning(f"Неизвестный тип CRM сущности: {owner_type_id}")
            return ""
        
        # Формируем URL
        url = f"https://{domain}/crm/{entity_type}/details/{owner_id}/"
        
        logger.debug(f"CRM ссылка: {url}")
        return url
    
    async def check_if_processed(self, email_id: int) -> bool:
        """
        Проверить обработано ли письмо
        ЗАЧЕМ: Избежать дублирования записей
        
        Args:
            email_id: ID письма
        
        Returns:
            bool: True если уже обработано
        """
        logger.debug(f"Проверка обработки письма ID={email_id}")
        
        try:
            from src.tools.lists_tools import get_list_elements
            
            # Ищем записи с этим ID письма
            result = await get_list_elements(
                iblock_id=self.config.lists.history_id,
                iblock_type_id=self.config.lists.iblock_type_id,
                filter_params={'PROPERTY_1956': str(email_id)},
                limit=1
            )
            
            if result.get('success'):
                elements = result.get('elements', [])
                if elements:
                    logger.debug(f"Письмо ID={email_id} уже обработано")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Ошибка проверки обработки письма: {e}")
            return False
    
    def format_result_summary(
        self,
        email_data: Dict[str, Any],
        analysis_result: Dict[str, Any],
        category: Optional[Dict[str, Any]],
        write_result: Dict[str, Any]
    ) -> str:
        """
        Сформировать текстовую сводку результата
        ЗАЧЕМ: Удобное отображение результата для логов и API
        
        Args:
            email_data: Данные письма
            analysis_result: Результат анализа
            category: Категория
            write_result: Результат записи
        
        Returns:
            str: Текстовая сводка
        """
        lines = []
        lines.append(f"📧 Письмо ID={email_data.get('id')}")
        lines.append(f"   Тема: {email_data.get('subject', 'Без темы')}")
        
        if category:
            lines.append(f"   Категория: {category['name']} (ID={category['id']})")
        else:
            lines.append(f"   Категория: {analysis_result.get('category', 'Не определена')}")
        
        lines.append(f"   Уверенность: {analysis_result.get('confidence', 0)}%")
        
        if write_result.get('success'):
            lines.append(f"   ✅ Записано: element_id={write_result.get('element_id')}")
        else:
            lines.append(f"   ❌ Ошибка: {write_result.get('error', 'Unknown')}")
        
        return "\n".join(lines)


# Глобальный экземпляр
# ЗАЧЕМ: Единая точка доступа к функционалу
result_writer = ResultWriter()


async def write_analysis_result(
    email_data: Dict[str, Any],
    analysis_result: Dict[str, Any],
    category: Optional[Dict[str, Any]] = None,
    classification_result: Optional[Dict[str, Any]] = None,
    responsible_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Удобная функция для записи результата
    ЗАЧЕМ: Упрощенный API для использования в других модулях
    
    Args:
        email_data: Данные письма
        analysis_result: Результат анализа
        category: Категория из УС
        classification_result: Результат классификации клиента
        responsible_id: ID назначенного ответственного
    
    Returns:
        Dict: Результат записи
    """
    return await result_writer.write_analysis_result(
        email_data, 
        analysis_result, 
        category,
        classification_result,
        responsible_id
    )


async def check_if_processed(email_id: int) -> bool:
    """
    Проверить обработано ли письмо
    ЗАЧЕМ: Упрощенный API для проверки
    
    Args:
        email_id: ID письма
    
    Returns:
        bool: True если обработано
    """
    return await result_writer.check_if_processed(email_id)
