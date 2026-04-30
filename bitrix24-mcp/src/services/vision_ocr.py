"""
Yandex Vision OCR - распознавание текста на изображениях
ЗАЧЕМ: Извлечение текста из сканов, скриншотов и других изображений
Затрагивает: Yandex Vision API, обработка изображений
"""

import os
import base64
import logging
import aiohttp
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class YandexVisionOCR:
    """
    Клиент для работы с Yandex Vision API (OCR)
    ЗАЧЕМ: Распознавание текста на изображениях
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        folder_id: Optional[str] = None
    ):
        """
        Инициализация клиента Yandex Vision
        
        Args:
            api_key: API ключ Yandex Cloud (или из .env)
            folder_id: ID каталога Yandex Cloud (или из .env)
        """
        self.api_key = api_key or os.getenv('YANDEX_GPT_API_KEY')
        self.folder_id = folder_id or os.getenv('YANDEX_FOLDER_ID')
        self.api_url = "https://ocr.api.cloud.yandex.net/ocr/v1/recognizeText"
        
        if not self.api_key:
            raise ValueError("YANDEX_GPT_API_KEY не найден в .env")
        if not self.folder_id:
            raise ValueError("YANDEX_FOLDER_ID не найден в .env")
    
    async def extract_text_from_image(
        self,
        image_content: bytes,
        filename: str = "image"
    ) -> str:
        """
        Извлечь текст из изображения с помощью OCR
        ЗАЧЕМ: Распознать текст на сканах, скриншотах, фото документов
        
        Args:
            image_content: Содержимое изображения в байтах
            filename: Имя файла (для логирования)
        
        Returns:
            str: Распознанный текст или пустая строка
        """
        try:
            logger.info(f"Запуск OCR для изображения: {filename}")
            
            # Кодируем изображение в base64
            image_base64 = base64.b64encode(image_content).decode('utf-8')
            
            # Формируем запрос к OCR API
            request_body = {
                "mimeType": "image/jpeg",
                "languageCodes": ["ru", "en"],
                "model": "page",
                "content": image_base64
            }
            
            # Отправляем запрос
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Api-Key {self.api_key}"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    json=request_body,
                    headers=headers
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"Ошибка Vision API: {response.status} - {error_text}")
                        return ""
                    
                    result = await response.json()
            
            # Извлекаем текст из ответа
            text = self._extract_text_from_response(result)
            
            if text:
                logger.info(f"OCR успешно: извлечено {len(text)} символов из {filename}")
            else:
                logger.warning(f"OCR не нашел текста в {filename}")
            
            return text
            
        except Exception as e:
            logger.error(f"Ошибка OCR для {filename}: {e}", exc_info=True)
            return ""
    
    def _extract_text_from_response(self, response: dict) -> str:
        """
I        Извлечь текст из ответа OCR API
        ЗАЧЕМ: Парсинг структуры ответа API
        
        Args:
            response: Ответ от OCR API
        
        Returns:
            str: Извлеченный текст
        """
        try:
            # Новый формат OCR API
            result = response.get('result', {})
            text_annotation = result.get('textAnnotation', {})
            
            # Извлекаем страницы с текстом
            pages = text_annotation.get('pages', [])
            if not pages:
                # Fallback: пробуем получить fullText напрямую
                full_text = text_annotation.get('fullText', '')
                return full_text
            
            # Собираем текст со всех страниц
            all_text = []
            
            for page in pages:
                blocks = page.get('blocks', [])
                
                for block in blocks:
                    lines = block.get('lines', [])
                    
                    for line in lines:
                        words = line.get('words', [])
                        line_text = ' '.join(
                            word.get('text', '') for word in words
                        )
                        if line_text:
                            all_text.append(line_text)
            
            return '\n'.join(all_text)
            
        except Exception as e:
            logger.error(f"Ошибка парсинга ответа OCR API: {e}")
            return ""
