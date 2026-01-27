"""
Конфигурация приложения
ЗАЧЕМ: Централизованное управление настройками
"""

from .processing_config import (
    EmailProcessingConfig,
    processing_config,
    get_processing_config,
    reload_config
)

__all__ = [
    'EmailProcessingConfig',
    'processing_config',
    'get_processing_config',
    'reload_config'
]
