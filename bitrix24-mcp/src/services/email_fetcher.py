"""
Email Fetcher - получение писем из Bitrix24
ЗАЧЕМ: Поиск и извлечение необработанных входящих писем
Затрагивает: crm.activity.list, crm.activity.get, disk.file.get
"""

import logging
from typing import List, Dict, Any, Optional
from src.tools.bitrix_client import b24
from src.tools.email_activities import get_email_activities
from src.config import get_processing_config
from src.services.vision_ocr import YandexVisionOCR
from src.services.office_converter import OfficeConverter

logger = logging.getLogger(__name__)


class EmailFetcher:
    """
    Класс для получения писем из Bitrix24
    ЗАЧЕМ: Централизованное управление поиском и извлечением писем
    """
    
    def __init__(self):
        """Инициализация с загрузкой конфигурации"""
        self.config = get_processing_config()
        
        # Инициализируем OCR для изображений
        try:
            self.vision_ocr = YandexVisionOCR()
            logger.info("YandexVisionOCR инициализирован")
        except Exception as e:
            logger.warning(f"Не удалось инициализировать YandexVisionOCR: {e}")
            self.vision_ocr = None
        
        # Инициализируем конвертер Office
        self.office_converter = OfficeConverter()
        if self.office_converter.is_available():
            logger.info("OfficeConverter инициализирован")
        else:
            logger.warning("OfficeConverter недоступен - старые форматы Office не будут обрабатываться")
        
        logger.info("EmailFetcher инициализирован")
    
    async def get_unprocessed_emails(
        self,
        batch_size: Optional[int] = None,
        processed_ids: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Получить список необработанных входящих писем
        ЗАЧЕМ: Найти письма для обработки
        
        Args:
            batch_size: Количество писем (если None - из конфига)
            processed_ids: Список уже обработанных ID (если None - получим из УС)
        
        Returns:
            List[Dict]: Список писем с базовой информацией
        """
        if batch_size is None:
            batch_size = self.config.processing.batch_size
        
        # Если processed_ids не передан - получаем актуальный список из УС
        if processed_ids is None:
            logger.info("Получение списка обработанных писем из УС...")
            processed_ids = await self.get_processed_email_ids()
            logger.info(f"Найдено {len(processed_ids)} обработанных писем")
        
        logger.info(f"Поиск необработанных писем (batch_size={batch_size})")
        
        # Формируем фильтр
        filter_params = {
            'TYPE_ID': self.config.filters.type_id,      # 4 = Email
            'DIRECTION': self.config.filters.direction    # 2 = Входящие
        }
        
        # Добавляем фильтр по датам если указаны
        if self.config.filters.date_from:
            filter_params['>=CREATED'] = self.config.filters.date_from
        
        if self.config.filters.date_to:
            filter_params['<=CREATED'] = self.config.filters.date_to
        
        try:
            # Стратегия: получаем письма порциями, пока не наберём batch_size необработанных
            # ЗАЧЕМ: Если первые N писем уже обработаны, нужно получить следующие
            
            unprocessed_emails = []
            fetch_limit = batch_size * 3  # Берём с запасом
            max_fetch = 1000  # Максимум писем для проверки
            
            # Получаем большую порцию писем для фильтрации
            result = await get_email_activities(
                direction="incoming",
                date_from=self.config.filters.date_from,
                date_to=self.config.filters.date_to,
                limit=min(fetch_limit, max_fetch)
            )
            
            if not result.get('success'):
                logger.error(f"Ошибка получения писем: {result.get('error')}")
                return []
            
            all_emails = result.get('activities', [])
            logger.info(f"Получено {len(all_emails)} писем из Bitrix24")
            
            # Фильтруем уже обработанные
            if processed_ids and self.config.filters.exclude_processed:
                unprocessed_emails = [
                    e for e in all_emails 
                    if int(e.get('ID')) not in processed_ids
                ]
                logger.info(f"После фильтрации: {len(unprocessed_emails)} необработанных")
            else:
                unprocessed_emails = all_emails
            
            # Ограничиваем до batch_size
            result_emails = unprocessed_emails[:batch_size]
            
            logger.info(f"Возвращаем {len(result_emails)} писем для обработки")
            return result_emails
            
        except Exception as e:
            logger.error(f"Исключение при поиске писем: {e}", exc_info=True)
            return []
    
    async def get_email_details(self, email_id: int) -> Optional[Dict[str, Any]]:
        """
        Получить детальную информацию о письме
        ЗАЧЕМ: Извлечь полные данные письма включая вложения
        
        Args:
            email_id: ID письма (activity)
        
        Returns:
            Dict: Детальная информация о письме или None при ошибке
        """
        logger.debug(f"Получение деталей письма ID={email_id}")
        
        try:
            # Получаем детали через API
            result = await b24.call('crm.activity.get', {'id': email_id})
            
            if not result:
                logger.warning(f"Письмо ID={email_id} не найдено")
                return None
            
            # Извлекаем основные поля
            email_data = {
                'id': email_id,
                'subject': result.get('SUBJECT', ''),
                'description': result.get('DESCRIPTION', ''),
                'owner_id': result.get('OWNER_ID'),
                'owner_type_id': result.get('OWNER_TYPE_ID'),
                'responsible_id': result.get('RESPONSIBLE_ID'),
                'created': result.get('CREATED'),
                'author_id': result.get('AUTHOR_ID'),
                'files': result.get('FILES', []),
                'raw': result  # Сохраняем полный ответ
            }
            
            # Получаем вложения если есть
            if email_data['files']:
                email_data['attachments'] = await self._fetch_attachments(
                    email_data['files']
                )
            else:
                email_data['attachments'] = []
            
            logger.debug(f"Письмо ID={email_id}: тема='{email_data['subject']}', "
                        f"вложений={len(email_data['attachments'])}")
            
            return email_data
            
        except Exception as e:
            logger.error(f"Ошибка получения деталей письма ID={email_id}: {e}", 
                        exc_info=True)
            return None
    
    async def _fetch_attachments(
        self, 
        files: List[Any]
    ) -> List[Dict[str, Any]]:
        """
        Получить содержимое вложений
        ЗАЧЕМ: Извлечь файлы для анализа ИИ
        
        Args:
            files: Список файлов (может быть список ID или список словарей с 'id' и 'url')
        
        Returns:
            List[Dict]: Список вложений с содержимым
        """
        attachments = []
        max_attachments = self.config.limits.max_attachments
        max_size = self.config.limits.max_attachment_size
        
        logger.debug(f"Получение {len(files)} вложений "
                    f"(макс={max_attachments}, макс_размер={max_size})")
        
        for file_item in files[:max_attachments]:
            file_id = None  # Инициализируем для корректного логирования ошибок
            try:
                # Извлекаем file_id из структуры
                if isinstance(file_item, dict):
                    file_id = file_item.get('id')
                    file_url = file_item.get('url')
                else:
                    file_id = file_item
                    file_url = None
                
                if not file_id:
                    logger.warning(f"Не удалось извлечь ID файла из {file_item}")
                    continue
                
                # Получаем информацию о файле
                file_info = await b24.call('disk.file.get', {'id': file_id})
                
                if not file_info:
                    logger.warning(f"Файл ID={file_id} не найден")
                    continue
                
                file_name = file_info.get('NAME', 'unknown')
                file_size = int(file_info.get('SIZE', 0))
                
                # Проверяем размер
                if file_size > max_size:
                    logger.warning(f"Файл {file_name} слишком большой "
                                 f"({file_size} > {max_size}), пропускаем")
                    continue
                
                # Получаем содержимое только для текстовых файлов
                content = None
                download_url = file_info.get('DOWNLOAD_URL')
                
                if download_url and self._is_text_file(file_name):
                    try:
                        # Скачиваем файл
                        import aiohttp
                        async with aiohttp.ClientSession() as session:
                            async with session.get(download_url) as response:
                                if response.status == 200:
                                    content = await response.read()
                    except Exception as e:
                        logger.warning(f"Не удалось скачать файл {file_name}: {e}")
                
                attachment = {
                    'id': file_id,
                    'name': file_name,
                    'size': file_size,
                    'content': content,
                    'content_type': file_info.get('TYPE', ''),
                    'download_url': download_url
                }
                
                # Извлекаем текст из файла если есть содержимое
                if content:
                    extracted_text = await self._extract_text_from_file(file_name, content)
                    if extracted_text:
                        attachment['extracted_text'] = extracted_text
                        logger.debug(f"Извлечено {len(extracted_text)} символов текста из {file_name}")
                
                attachments.append(attachment)
                logger.debug(f"Вложение добавлено: {file_name} ({file_size} bytes)")
                
            except Exception as e:
                logger.error(f"Ошибка получения файла ID={file_id}: {e}")
                continue
        
        return attachments
    
    async def _extract_text_from_file(self, filename: str, content: bytes) -> str:
        """
        Извлечь текст из файла
        ЗАЧЕМ: Получить текстовое содержимое для анализа ИИ
        
        Args:
            filename: Имя файла
            content: Содержимое файла в байтах
        
        Returns:
            str: Извлеченный текст или пустая строка
        """
        try:
            filename_lower = filename.lower()
            
            # Текстовые файлы
            if filename_lower.endswith('.txt'):
                return content.decode('utf-8', errors='ignore')
            
            # PDF файлы
            elif filename_lower.endswith('.pdf'):
                try:
                    import io
                    from PyPDF2 import PdfReader
                    
                    pdf_file = io.BytesIO(content)
                    reader = PdfReader(pdf_file)
                    text = []
                    
                    for page in reader.pages:
                        text.append(page.extract_text())
                    
                    return '\n'.join(text)
                except ImportError:
                    logger.warning("PyPDF2 не установлен, пропускаем PDF")
                    return ""
                except Exception as e:
                    logger.warning(f"Ошибка извлечения текста из PDF {filename}: {e}")
                    return ""
            
            # DOCX файлы
            elif filename_lower.endswith('.docx'):
                try:
                    import io
                    from docx import Document
                    
                    docx_file = io.BytesIO(content)
                    doc = Document(docx_file)
                    text = []
                    
                    # Извлекаем текст из параграфов
                    for paragraph in doc.paragraphs:
                        if paragraph.text.strip():
                            text.append(paragraph.text)
                    
                    # Извлекаем текст из таблиц
                    for table in doc.tables:
                        for row in table.rows:
                            row_text = []
                            for cell in row.cells:
                                cell_text = cell.text.strip()
                                if cell_text:
                                    row_text.append(cell_text)
                            if row_text:
                                text.append(' | '.join(row_text))
                    
                    return '\n'.join(text)
                except ImportError:
                    logger.warning("python-docx не установлен, пропускаем DOCX")
                    return ""
                except Exception as e:
                    logger.warning(f"Ошибка извлечения текста из DOCX {filename}: {e}")
                    return ""
            
            # CSV, JSON, XML - как текст
            elif filename_lower.endswith(('.csv', '.json', '.xml')):
                return content.decode('utf-8', errors='ignore')
            
            # RTF файлы
            elif filename_lower.endswith('.rtf'):
                try:
                    from striprtf.striprtf import rtf_to_text
                    text = rtf_to_text(content.decode('utf-8', errors='ignore'))
                    return text
                except ImportError:
                    logger.warning("striprtf не установлен, пропускаем RTF")
                    return ""
                except Exception as e:
                    logger.warning(f"Ошибка извлечения текста из RTF {filename}: {e}")
                    return ""
            
            # ODT файлы (OpenOffice)
            elif filename_lower.endswith('.odt'):
                try:
                    import io
                    from odfpy import opendocument, text as odf_text
                    
                    odt_file = io.BytesIO(content)
                    doc = opendocument.load(odt_file)
                    paragraphs = doc.getElementsByType(odf_text.P)
                    text = [str(p) for p in paragraphs]
                    return '\n'.join(text)
                except ImportError:
                    logger.warning("odfpy не установлен, пропускаем ODT")
                    return ""
                except Exception as e:
                    logger.warning(f"Ошибка извлечения текста из ODT {filename}: {e}")
                    return ""
            
            # Изображения - используем OCR
            elif filename_lower.endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff')):
                if self.vision_ocr:
                    logger.info(f"Запуск OCR для изображения: {filename}")
                    text = await self.vision_ocr.extract_text_from_image(content, filename)
                    return text
                else:
                    logger.warning(f"YandexVisionOCR не доступен для {filename}")
                    return ""
            
            # Старые форматы Office - конвертируем в PDF
            elif filename_lower.endswith(('.doc', '.xls', '.ppt')):
                if self.office_converter.is_available():
                    logger.info(f"Конвертация старого формата Office: {filename}")
                    pdf_content = await self.office_converter.convert_to_pdf(content, filename)
                    
                    if pdf_content:
                        # Извлекаем текст из сконвертированного PDF
                        try:
                            import io
                            from PyPDF2 import PdfReader
                            
                            pdf_file = io.BytesIO(pdf_content)
                            reader = PdfReader(pdf_file)
                            text = []
                            
                            for page in reader.pages:
                                text.append(page.extract_text())
                            
                            return '\n'.join(text)
                        except Exception as e:
                            logger.error(f"Ошибка извлечения текста из сконвертированного PDF: {e}")
                            return ""
                    else:
                        logger.warning(f"Не удалось сконвертировать {filename}")
                        return ""
                else:
                    logger.warning(f"Формат {filename} не поддерживается. Установите LibreOffice для конвертации.")
                    return ""
            
            # Новые форматы Office без поддержки
            elif filename_lower.endswith(('.xlsx', '.pptx')):
                logger.warning(f"Формат {filename} не поддерживается. Рекомендуется конвертация в DOCX/PDF")
                return ""
            
            else:
                logger.info(f"Неподдерживаемый формат файла: {filename}")
                return ""
                
        except Exception as e:
            logger.error(f"Ошибка извлечения текста из {filename}: {e}")
            return ""
    
    def _is_text_file(self, filename: str) -> bool:
        """
        Проверить является ли файл текстовым
        ЗАЧЕМ: Определить нужно ли скачивать содержимое
        
        Args:
            filename: Имя файла
        
        Returns:
            bool: True если текстовый файл
        """
        text_extensions = [
            '.txt', '.pdf', '.doc', '.docx', 
            '.rtf', '.odt', '.csv', '.json', '.xml'
        ]
        
        filename_lower = filename.lower()
        return any(filename_lower.endswith(ext) for ext in text_extensions)
    
    async def get_processed_email_ids(self) -> List[int]:
        """
        Получить список ID уже обработанных писем
        ЗАЧЕМ: Исключить их из повторной обработки
        
        Returns:
            List[int]: Список ID обработанных писем
        """
        logger.debug("Получение списка обработанных писем из УС")
        
        try:
            from src.tools.lists_tools import get_list_elements
            
            # Получаем записи из УС истории
            result = await get_list_elements(
                iblock_id=self.config.lists.history_id,
                iblock_type_id=self.config.lists.iblock_type_id,
                select=['ID', 'PROPERTY_1956'],  # PROPERTY_1956 = ID письма
                limit=1000  # Последние 1000 обработанных
            )
            
            if not result.get('success'):
                logger.warning("Не удалось получить список обработанных писем")
                return []
            
            # Извлекаем ID писем из поля PROPERTY_1956
            processed_ids = []
            for element in result.get('elements', []):
                prop_1956 = element.get('PROPERTY_1956')
                if prop_1956:
                    # Извлекаем значение из структуры свойства
                    if isinstance(prop_1956, dict):
                        email_id = next(iter(prop_1956.values()), None)
                    else:
                        email_id = prop_1956
                    
                    if email_id:
                        try:
                            processed_ids.append(int(email_id))
                        except (ValueError, TypeError):
                            continue
            
            logger.info(f"Найдено {len(processed_ids)} обработанных писем")
            return processed_ids
            
        except Exception as e:
            logger.error(f"Ошибка получения обработанных писем: {e}", exc_info=True)
            return []


# Глобальный экземпляр
# ЗАЧЕМ: Единая точка доступа к функционалу
email_fetcher = EmailFetcher()


async def fetch_unprocessed_emails(
    batch_size: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Удобная функция для получения необработанных писем
    ЗАЧЕМ: Упрощенный API для использования в других модулях
    
    Args:
        batch_size: Количество писем
    
    Returns:
        List[Dict]: Список писем
    """
    # Получаем список обработанных
    processed_ids = await email_fetcher.get_processed_email_ids()
    
    # Получаем необработанные
    return await email_fetcher.get_unprocessed_emails(
        batch_size=batch_size,
        processed_ids=processed_ids
    )


async def fetch_email_details(email_id: int) -> Optional[Dict[str, Any]]:
    """
    Удобная функция для получения деталей письма
    ЗАЧЕМ: Упрощенный API для использования в других модулях
    
    Args:
        email_id: ID письма
    
    Returns:
        Dict: Детали письма или None
    """
    return await email_fetcher.get_email_details(email_id)
