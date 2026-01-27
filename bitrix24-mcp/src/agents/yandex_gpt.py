"""
Интеграция с Yandex GPT для анализа email и файлов
ЗАЧЕМ: Использовать Yandex GPT для классификации писем и анализа вложений
Затрагивает: Yandex Cloud API, анализ текста и файлов
"""

import os
import aiohttp
import base64
import logging
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class YandexGPTClient:
    """
    Клиент для работы с Yandex GPT API
    ЗАЧЕМ: Отправка запросов к Yandex GPT для анализа email и файлов
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        folder_id: Optional[str] = None,
        model: str = "yandexgpt-lite"
    ):
        """
        Инициализация клиента Yandex GPT
        
        Args:
            api_key: API ключ Yandex Cloud (или из .env)
            folder_id: ID каталога Yandex Cloud (или из .env)
            model: Модель (yandexgpt-lite или yandexgpt)
        """
        self.api_key = api_key or os.getenv('YANDEX_GPT_API_KEY')
        self.folder_id = folder_id or os.getenv('YANDEX_FOLDER_ID')
        self.model = model
        self.api_url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
        
        if not self.api_key:
            raise ValueError("YANDEX_GPT_API_KEY не найден в .env")
        if not self.folder_id:
            raise ValueError("YANDEX_FOLDER_ID не найден в .env")
    
    async def analyze_email(
        self,
        subject: str,
        description: str,
        attachments: Optional[List[Dict[str, Any]]] = None,
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Анализ email с помощью Yandex GPT
        ЗАЧЕМ: Классифицировать письмо и извлечь ключевую информацию
        
        Args:
            subject: Тема письма
            description: Текст письма
            attachments: Список вложений (опционально)
            custom_prompt: Кастомный промпт из УС (опционально)
        
        Returns:
            Dict с результатами анализа
        """
        # Формируем промпт для анализа
        prompt = self._build_email_analysis_prompt(subject, description, attachments, custom_prompt)
        
        # Логируем промпт
        logger.info("="*80)
        logger.info("ОТПРАВКА ПРОМПТА В YANDEX GPT")
        logger.info("="*80)
        logger.info(f"Тема письма: {subject}")
        logger.info(f"Длина описания: {len(description)} символов")
        logger.info(f"Количество вложений: {len(attachments) if attachments else 0}")
        logger.info("-"*80)
        logger.info("ПОЛНЫЙ ПРОМПТ:")
        logger.info("-"*80)
        logger.info(prompt)
        logger.info("="*80)
        
        # Отправляем запрос к Yandex GPT
        response = await self._send_request(prompt)
        
        # Логируем ответ
        logger.info("ОТВЕТ ОТ YANDEX GPT:")
        logger.info("-"*80)
        if response.get('success'):
            logger.info(f"Статус: SUCCESS")
            logger.info(f"Ответ: {response.get('response', '')[:500]}...")
        else:
            logger.error(f"Статус: ERROR")
            logger.error(f"Ошибка: {response.get('error', 'Неизвестная ошибка')}")
        logger.info("="*80)
        
        return response
    
    async def analyze_file_content(
        self,
        file_name: str,
        file_content: str,
        file_type: str
    ) -> Dict[str, Any]:
        """
        Анализ содержимого файла
        ЗАЧЕМ: Извлечь информацию из вложений (PDF, DOCX, изображения)
        
        Args:
            file_name: Имя файла
            file_content: Содержимое файла (текст или base64)
            file_type: Тип файла (pdf, docx, image, etc.)
        
        Returns:
            Dict с результатами анализа файла
        """
        prompt = self._build_file_analysis_prompt(file_name, file_content, file_type)
        
        # Логируем промпт для файла
        logger.info("="*80)
        logger.info("АНАЛИЗ ФАЙЛА - ОТПРАВКА ПРОМПТА")
        logger.info("="*80)
        logger.info(f"Файл: {file_name}")
        logger.info(f"Тип: {file_type}")
        logger.info(f"Размер контента: {len(file_content)} символов")
        logger.info("-"*80)
        logger.info("ПРОМПТ:")
        logger.info(prompt[:1000] + "..." if len(prompt) > 1000 else prompt)
        logger.info("="*80)
        
        response = await self._send_request(prompt)
        
        # Логируем ответ
        if response.get('success'):
            logger.info(f"Файл {file_name} проанализирован успешно")
        else:
            logger.error(f"Ошибка анализа файла {file_name}: {response.get('error')}")
        
        return response
    
    def _build_email_analysis_prompt(
        self,
        subject: str,
        description: str,
        attachments: Optional[List[Dict[str, Any]]] = None,
        custom_prompt: Optional[str] = None
    ) -> str:
        """
        Построить промпт для анализа email
        ЗАЧЕМ: Сформировать структурированный запрос к GPT
        
        Args:
            subject: Тема письма
            description: Текст письма
            attachments: Вложения
            custom_prompt: Кастомный промпт из УС (если есть)
        """
        # Формируем базовую часть с темой и текстом письма
        prompt = f"""Проанализируй входящее email письмо и классифицируй его.

Тема: {subject}

Текст письма:
{description}

"""
        
        # Добавляем вложения с извлеченным текстом
        if attachments:
            prompt += f"\nВложения ({len(attachments)} файлов):\n"
            for i, att in enumerate(attachments[:5], 1):
                file_name = att.get('name', 'unknown')
                file_size = att.get('size', 0)
                prompt += f"\n--- Файл {i}: {file_name} ({file_size} bytes) ---\n"
                
                # Используем extracted_text если есть, иначе пробуем content
                extracted_text = att.get('extracted_text')
                
                if extracted_text:
                    # Используем уже извлеченный текст
                    prompt += f"{extracted_text[:3000]}\n"  # Первые 3000 символов
                else:
                    # Fallback на content для текстовых файлов
                    content = att.get('content')
                    
                    if content:
                        try:
                            # Пытаемся декодировать как текст
                            if isinstance(content, bytes):
                                # Пробуем разные кодировки
                                for encoding in ['utf-8', 'windows-1251', 'cp1251']:
                                    try:
                                        text_content = content.decode(encoding)
                                        prompt += f"{text_content[:3000]}\n"  # Первые 3000 символов
                                        break
                                    except:
                                        continue
                            else:
                                prompt += f"{str(content)[:3000]}\n"
                        except:
                            prompt += f"[Не удалось прочитать содержимое файла]\n"
                    else:
                        prompt += f"[Содержимое файла недоступно]\n"
        
        # Добавляем задачи анализа
        prompt += """
Задачи:
1. Определи категорию письма из списка ниже:
"""
        
        # Добавляем категории из УС
        if custom_prompt:
            prompt += custom_prompt + "\n"
        
        prompt += """
2. Извлеки ключевую информацию:
   - Тип отправителя
   - Основная тема/запрос
   - Требуется ли срочный ответ
   - Ключевые даты/суммы (если есть)

3. Оцени приоритет (высокий/средний/низкий)

4. Извлеки данные для идентификации клиента/дилера:
   - ИНН организации (если указан)
   - Название юридического лица/организации
   - ФИО контактного лица
   - Email отправителя
   - Телефон (если указан)
   - Информация о дилере (если письмо от дилера или содержит информацию о дилере)

Для выбранной категории:
   - Укажи обоснование выбора категории
   - Укажи уверенность в процентах (0-100%)

ВАЖНО: В поле "extracted_from_files" записывай ТОЛЬКО текст, который был извлечен из вложенных файлов.
Если вложений нет или текст не извлечен - оставь это поле пустым.
НЕ пиши туда обоснование категории или другую информацию!

Ответ предоставь в формате JSON:
{
  "category": "категория",
  "category_reasoning": "обоснование выбора категории",
  "confidence": 95,
  "sender_type": "тип отправителя",
  "main_topic": "основная тема",
  "urgent": true/false,
  "priority": "высокий/средний/низкий",
  "key_info": {
    "dates": [],
    "amounts": [],
    "contacts": [],
    "extracted_from_files": "ТОЛЬКО текст из вложенных файлов, если они были. Иначе пустая строка."
  },
  "client_data": {
    "inn": "ИНН организации или пустая строка",
    "company_name": "Название организации или пустая строка",
    "contact_person": "ФИО контактного лица или пустая строка",
    "email": "Email отправителя",
    "phone": "Телефон или пустая строка"
  },
  "dealer_info": {
    "is_dealer_related": false,
    "dealer_name": "Название дилера или пустая строка",
    "dealer_phone": "Телефон дилера или пустая строка",
    "dealer_email": "Email дилера или пустая строка",
    "dealer_inn": "ИНН дилера или пустая строка"
  },
  "summary": "краткое резюме письма"
}
"""
        return prompt
    
    def _build_file_analysis_prompt(
        self,
        file_name: str,
        file_content: str,
        file_type: str
    ) -> str:
        """
        Построить промпт для анализа файла
        ЗАЧЕМ: Извлечь информацию из вложения
        """
        prompt = f"""Проанализируй содержимое файла из email вложения.

Файл: {file_name}
Тип: {file_type}

Содержимое:
{file_content[:2000]}...

Задачи:
1. Определи тип документа (счет, договор, акт, письмо, и т.д.)
2. Извлеки ключевую информацию:
   - Номер документа
   - Дата
   - Сумма (если есть)
   - Стороны документа
   - Срок действия/оплаты

Ответ в JSON:
{
  "document_type": "тип документа",
  "document_number": "номер",
  "date": "дата",
  "amount": "сумма",
  "parties": ["сторона1", "сторона2"],
  "deadline": "срок",
  "summary": "краткое содержание"
}
"""
        return prompt
    
    async def _send_request(self, prompt: str) -> Dict[str, Any]:
        """
        Отправить запрос к Yandex GPT API
        ЗАЧЕМ: Выполнить HTTP запрос к API
        """
        headers = {
            "Authorization": f"Api-Key {self.api_key[:10]}***",  # Скрываем ключ в логах
            "Content-Type": "application/json"
        }
        
        payload = {
            "modelUri": f"gpt://{self.folder_id}/{self.model}",
            "completionOptions": {
                "stream": False,
                "temperature": 0.3,
                "maxTokens": 2000
            },
            "messages": [
                {
                    "role": "user",
                    "text": prompt
                }
            ]
        }
        
        logger.debug(f"Отправка запроса к {self.api_url}")
        logger.debug(f"Модель: {self.model}")
        logger.debug(f"Температура: 0.3, MaxTokens: 2000")
        
        try:
            async with aiohttp.ClientSession() as session:
                # Используем реальный API ключ для запроса
                real_headers = {
                    "Authorization": f"Api-Key {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                async with session.post(
                    self.api_url,
                    headers=real_headers,
                    json=payload
                ) as response:
                    logger.debug(f"Статус ответа: {response.status}")
                    
                    if response.status == 200:
                        data = await response.json()
                        # Извлекаем текст ответа
                        result_text = data.get('result', {}).get('alternatives', [{}])[0].get('message', {}).get('text', '')
                        
                        logger.debug(f"Получен ответ длиной {len(result_text)} символов")
                        
                        # Возвращаем текстовый ответ напрямую
                        return {
                            'success': True,
                            'response': result_text,
                            'raw_text': result_text
                        }
                    else:
                        error_text = await response.text()
                        logger.error(f"API вернул ошибку {response.status}: {error_text[:200]}")
                        return {
                            'success': False,
                            'error': f'API error: {response.status}',
                            'details': error_text
                        }
        except Exception as e:
            logger.error(f"Исключение при запросе к API: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }


__all__ = ['YandexGPTClient']
