"""
Конфигурация сервиса обработки писем
ЗАЧЕМ: Загрузка и валидация параметров из YAML файла
Затрагивает: Все компоненты сервиса обработки
"""

import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class ListsConfig(BaseModel):
    """
    Настройки универсальных справочников
    ЗАЧЕМ: ID справочников для категорий и истории
    """
    categories_id: int = Field(default=215, description="ID УС с категориями")
    history_id: int = Field(default=227, description="ID УС с историей анализа")
    iblock_type_id: str = Field(default="lists_socnet", description="Тип инфоблока")


class ProcessingConfig(BaseModel):
    """
    Настройки процесса обработки
    ЗАЧЕМ: Параметры батчей, интервалов и повторных попыток
    """
    batch_size: int = Field(default=10, ge=1, le=100, description="Писем за проход")
    interval_seconds: int = Field(default=300, ge=10, description="Интервал между проходами")
    max_retries: int = Field(default=3, ge=0, le=10, description="Максимум повторных попыток")
    retry_delay: int = Field(default=60, ge=5, description="Задержка перед повтором (сек)")


class FiltersConfig(BaseModel):
    """
    Фильтры для поиска писем
    ЗАЧЕМ: Критерии отбора писем для обработки
    """
    type_id: int = Field(default=4, description="Тип активности (4=Email)")
    direction: int = Field(default=2, description="Направление (2=Входящие)")
    exclude_processed: bool = Field(default=True, description="Исключить обработанные")
    date_from: Optional[str] = Field(default=None, description="Дата начала")
    date_to: Optional[str] = Field(default=None, description="Дата окончания")


class YandexGPTConfig(BaseModel):
    """
    Настройки Yandex GPT
    ЗАЧЕМ: Параметры для запросов к Yandex GPT API
    """
    model: str = Field(default="yandexgpt-lite", description="Модель GPT")
    temperature: float = Field(default=0.3, ge=0.0, le=1.0, description="Креативность")
    max_tokens: int = Field(default=2000, ge=100, le=8000, description="Максимум токенов")
    timeout: int = Field(default=30, ge=5, le=120, description="Таймаут (сек)")


class LoggingConfig(BaseModel):
    """
    Настройки логирования
    ЗАЧЕМ: Управление детализацией и местом хранения логов
    """
    level: str = Field(default="INFO", description="Уровень логирования")
    log_prompts: bool = Field(default=True, description="Логировать промпты")
    log_responses: bool = Field(default=True, description="Логировать ответы")
    mask_api_keys: bool = Field(default=True, description="Маскировать API ключи")
    log_file: str = Field(default="logs/processing.log", description="Файл логов")
    error_log_file: str = Field(default="logs/errors.log", description="Файл ошибок")
    
    @field_validator('level')
    @classmethod
    def validate_level(cls, v):
        allowed = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in allowed:
            raise ValueError(f'level must be one of {allowed}')
        return v.upper()


class ServiceConfig(BaseModel):
    """
    Настройки режима работы сервиса
    ЗАЧЕМ: Управление режимом запуска и автостарта
    """
    mode: str = Field(default="manual", description="Режим работы")
    auto_start: bool = Field(default=False, description="Автозапуск")
    
    @field_validator('mode')
    @classmethod
    def validate_mode(cls, v):
        allowed = ['manual', 'cron', 'continuous']
        if v.lower() not in allowed:
            raise ValueError(f'mode must be one of {allowed}')
        return v.lower()


class LimitsConfig(BaseModel):
    """
    Ограничения и лимиты
    ЗАЧЕМ: Предотвращение перегрузки и ошибок
    """
    max_attachment_size: int = Field(default=10485760, description="Макс размер вложения (байты)")
    max_attachments: int = Field(default=5, ge=1, le=20, description="Макс количество вложений")
    max_description_length: int = Field(default=5000, ge=100, description="Макс длина описания")


class CRMTypesConfig(BaseModel):
    """
    Маппинг типов CRM сущностей
    ЗАЧЕМ: Преобразование ID типа в название для URL
    """
    types: Dict[str, str] = Field(
        default={
            "1": "lead",
            "2": "deal",
            "3": "contact",
            "4": "company"
        },
        description="Маппинг типов CRM"
    )
    
    def get_type_name(self, type_id: str) -> str:
        """Получить название типа по ID"""
        return self.types.get(str(type_id), "unknown")


class EmailProcessingConfig(BaseModel):
    """
    Полная конфигурация сервиса обработки писем
    ЗАЧЕМ: Единая точка доступа ко всем настройкам
    """
    lists: ListsConfig = Field(default_factory=ListsConfig)
    processing: ProcessingConfig = Field(default_factory=ProcessingConfig)
    filters: FiltersConfig = Field(default_factory=FiltersConfig)
    yandex_gpt: YandexGPTConfig = Field(default_factory=YandexGPTConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    service: ServiceConfig = Field(default_factory=ServiceConfig)
    limits: LimitsConfig = Field(default_factory=LimitsConfig)
    crm_types: CRMTypesConfig = Field(default_factory=CRMTypesConfig)
    
    @classmethod
    def load_from_yaml(cls, config_path: Optional[str] = None) -> 'EmailProcessingConfig':
        """
        Загрузить конфигурацию из YAML файла
        ЗАЧЕМ: Чтение настроек из файла с валидацией
        
        Args:
            config_path: Путь к YAML файлу (если None - используется дефолтный)
        
        Returns:
            EmailProcessingConfig: Загруженная и провалидированная конфигурация
        """
        if config_path is None:
            # Дефолтный путь к конфигу
            base_dir = Path(__file__).parent.parent.parent
            config_path = base_dir / "config" / "processing_config.yaml"
        
        config_path = Path(config_path)
        
        # Если файл не существует - используем дефолтные значения
        if not config_path.exists():
            print(f"⚠️  Конфиг не найден: {config_path}")
            print("💡 Используются дефолтные значения")
            return cls()
        
        # Загружаем YAML
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                yaml_data = yaml.safe_load(f)
            
            # Преобразуем crm_types в нужный формат
            if 'crm_types' in yaml_data and isinstance(yaml_data['crm_types'], dict):
                yaml_data['crm_types'] = {'types': yaml_data['crm_types']}
            
            return cls(**yaml_data)
        except Exception as e:
            print(f"❌ Ошибка загрузки конфига: {e}")
            print("💡 Используются дефолтные значения")
            return cls()
    
    def save_to_yaml(self, config_path: Optional[str] = None) -> bool:
        """
        Сохранить конфигурацию в YAML файл
        ЗАЧЕМ: Экспорт текущих настроек в файл
        
        Args:
            config_path: Путь для сохранения (если None - используется дефолтный)
        
        Returns:
            bool: True если успешно сохранено
        """
        if config_path is None:
            base_dir = Path(__file__).parent.parent.parent
            config_path = base_dir / "config" / "processing_config.yaml"
        
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # Преобразуем в dict
            data = self.dict()
            
            # Разворачиваем crm_types
            if 'crm_types' in data and 'types' in data['crm_types']:
                data['crm_types'] = data['crm_types']['types']
            
            # Сохраняем в YAML
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
            
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения конфига: {e}")
            return False


# Глобальный экземпляр конфигурации
# ЗАЧЕМ: Единая точка доступа к настройкам сервиса
processing_config = EmailProcessingConfig.load_from_yaml()


def get_processing_config() -> EmailProcessingConfig:
    """
    Получить конфигурацию сервиса обработки
    ЗАЧЕМ: Функция для доступа к глобальной конфигурации
    
    Returns:
        EmailProcessingConfig: Конфигурация сервиса
    """
    return processing_config


def reload_config(config_path: Optional[str] = None) -> EmailProcessingConfig:
    """
    Перезагрузить конфигурацию из файла
    ЗАЧЕМ: Обновление настроек без перезапуска сервиса
    
    Args:
        config_path: Путь к конфигу (если None - используется дефолтный)
    
    Returns:
        EmailProcessingConfig: Обновленная конфигурация
    """
    global processing_config
    processing_config = EmailProcessingConfig.load_from_yaml(config_path)
    return processing_config


if __name__ == "__main__":
    # Тест загрузки конфигурации
    config = EmailProcessingConfig.load_from_yaml()
    
    print("✅ Конфигурация загружена:")
    print(f"  - УС категорий: {config.lists.categories_id}")
    print(f"  - УС истории: {config.lists.history_id}")
    print(f"  - Размер батча: {config.processing.batch_size}")
    print(f"  - Интервал: {config.processing.interval_seconds} сек")
    print(f"  - Модель GPT: {config.yandex_gpt.model}")
    print(f"  - Режим работы: {config.service.mode}")
