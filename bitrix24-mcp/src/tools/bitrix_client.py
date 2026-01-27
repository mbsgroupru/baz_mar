"""
Клиент для работы с Битрикс24 API
ЗАЧЕМ: Централизованное подключение к Битрикс24 через REST API
Затрагивает: Все MCP инструменты, использующие Битрикс24 API
"""

import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from fast_bitrix24 import Bitrix
from dotenv import load_dotenv

# Загрузка переменных окружения
# ЗАЧЕМ: Получить вебхук URL из .env файла
load_dotenv()

# Получить вебхук URL
# ЗАЧEH: Подключение к конкретному порталу Битрикс24
webhook_url = os.getenv('BITRIX24_WEBHOOK_URL')

if not webhook_url:
    raise ValueError(
        "BITRIX24_WEBHOOK_URL не найден в .env файле. "
        "Создайте .env на основе .env.example и добавьте ваш вебхук URL."
    )

# Инициализация синхронного клиента с отключенным batch
_b24_sync = Bitrix(webhook_url)
_b24_sync.batch_size = 0  # Отключаем batch полностью
_executor = ThreadPoolExecutor(max_workers=10)

# Обертка для async вызовов
class AsyncBitrixWrapper:
    async def call(self, method, params=None):
        """Async обертка над синхронным Bitrix клиентом"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(_executor, _b24_sync.call, method, params or {})

b24 = AsyncBitrixWrapper()
