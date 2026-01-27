"""
Category Manager - управление категориями писем
ЗАЧЕМ: Загрузка категорий из УС и формирование промпта для ИИ
Затрагивает: УС ID=215 (настраивается в конфиге)
"""

import logging
from typing import List, Dict, Any, Optional
from src.tools.lists_tools import get_list_elements
from src.config import get_processing_config

logger = logging.getLogger(__name__)


class CategoryManager:
    """
    Класс для управления категориями писем
    ЗАЧЕМ: Централизованная работа с категориями из УС
    """
    
    def __init__(self):
        """Инициализация с загрузкой конфигурации"""
        self.config = get_processing_config()
        self.categories: List[Dict[str, Any]] = []
        self.categories_loaded = False
        logger.info("CategoryManager инициализирован")
    
    async def load_categories(self, force_reload: bool = False) -> bool:
        """
        Загрузить категории из УС
        ЗАЧЕМ: Получить актуальный список категорий для классификации
        
        Args:
            force_reload: Принудительная перезагрузка даже если уже загружены
        
        Returns:
            bool: True если успешно загружены
        """
        if self.categories_loaded and not force_reload:
            logger.debug("Категории уже загружены, используем кэш")
            return True
        
        logger.info(f"Загрузка категорий из УС ID={self.config.lists.categories_id}")
        
        try:
            # Получаем элементы из УС категорий
            result = await get_list_elements(
                iblock_id=self.config.lists.categories_id,
                iblock_type_id=self.config.lists.iblock_type_id,
                limit=100  # Максимум 100 категорий
            )
            
            if not result.get('success'):
                logger.error(f"Ошибка загрузки категорий: {result.get('error')}")
                return False
            
            elements = result.get('elements', [])
            
            if not elements:
                logger.warning("УС категорий пуст!")
                return False
            
            # Парсим категории
            self.categories = []
            for element in elements:
                category = self._parse_category_element(element)
                if category:
                    self.categories.append(category)
            
            self.categories_loaded = True
            logger.info(f"Загружено {len(self.categories)} категорий")
            
            # Логируем список категорий
            for cat in self.categories:
                logger.debug(f"  - {cat['name']} (ID={cat['id']}, Workflow={cat['workflow']})")
            
            return True
            
        except Exception as e:
            logger.error(f"Исключение при загрузке категорий: {e}", exc_info=True)
            return False
    
    def _parse_category_element(self, element: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Распарсить элемент УС в структуру категории
        ЗАЧЕМ: Извлечь нужные поля из элемента УС
        
        Args:
            element: Элемент из УС
        
        Returns:
            Dict: Структура категории или None если ошибка
        """
        try:
            # Извлекаем ID элемента
            element_id = element.get('ID')
            
            # Извлекаем название (NAME)
            name = element.get('NAME', '')
            
            # Извлекаем промпт (PROPERTY_1929)
            prompt_prop = element.get('PROPERTY_1929', {})
            prompt = ''
            if isinstance(prompt_prop, dict):
                first_value = next(iter(prompt_prop.values()), None)
                if isinstance(first_value, dict):
                    prompt = first_value.get('TEXT', '')
                else:
                    prompt = str(first_value) if first_value else ''
            else:
                prompt = str(prompt_prop) if prompt_prop else ''
            
            # Извлекаем workflow (PROPERTY_1930)
            workflow_prop = element.get('PROPERTY_1930', {})
            workflow = ''
            if isinstance(workflow_prop, dict):
                workflow = next(iter(workflow_prop.values()), '')
            else:
                workflow = str(workflow_prop) if workflow_prop else ''
            
            if not name:
                logger.warning(f"Элемент ID={element_id} не имеет названия, пропускаем")
                return None
            
            category = {
                'id': element_id,
                'name': name,
                'prompt': prompt,
                'workflow': workflow,
                'raw': element  # Сохраняем полный элемент
            }
            
            return category
            
        except Exception as e:
            logger.error(f"Ошибка парсинга элемента категории: {e}")
            return None
    
    def get_categories(self) -> List[Dict[str, Any]]:
        """
        Получить список загруженных категорий
        ЗАЧЕМ: Доступ к категориям для других компонентов
        
        Returns:
            List[Dict]: Список категорий
        """
        if not self.categories_loaded:
            logger.warning("Категории не загружены! Вызовите load_categories() сначала")
        
        return self.categories
    
    def build_categories_prompt(self) -> str:
        """
        Сформировать промпт с категориями для ИИ
        ЗАЧЕМ: Создать текст для Yandex GPT со списком категорий
        
        Returns:
            str: Промпт с категориями
        """
        if not self.categories:
            logger.warning("Нет загруженных категорий для промпта")
            return ""
        
        prompt_lines = []
        
        for category in self.categories:
            name = category['name']
            description = category['prompt']
            
            if description:
                prompt_lines.append(f"   - {name}: {description}")
            else:
                prompt_lines.append(f"   - {name}")
        
        prompt = "\n".join(prompt_lines)
        
        logger.debug(f"Сформирован промпт с {len(self.categories)} категориями")
        
        return prompt
    
    def find_category_by_name(self, category_name: str) -> Optional[Dict[str, Any]]:
        """
        Найти категорию по названию
        ЗАЧЕМ: Сопоставить название из ответа ИИ с категорией из УС
        
        Args:
            category_name: Название категории
        
        Returns:
            Dict: Категория или None если не найдена
        """
        if not category_name:
            return None
        
        # Нормализуем название для поиска
        search_name = category_name.strip().lower()
        
        # Точное совпадение
        for category in self.categories:
            if category['name'].strip().lower() == search_name:
                logger.debug(f"Найдена категория (точное совпадение): {category['name']}")
                return category
        
        # Частичное совпадение
        for category in self.categories:
            cat_name_lower = category['name'].strip().lower()
            if search_name in cat_name_lower or cat_name_lower in search_name:
                logger.debug(f"Найдена категория (частичное совпадение): {category['name']}")
                return category
        
        logger.warning(f"Категория '{category_name}' не найдена в УС")
        return None
    
    def get_category_by_id(self, category_id: str) -> Optional[Dict[str, Any]]:
        """
        Получить категорию по ID
        ЗАЧЕМ: Найти категорию по ID элемента УС
        
        Args:
            category_id: ID элемента УС
        
        Returns:
            Dict: Категория или None если не найдена
        """
        for category in self.categories:
            if str(category['id']) == str(category_id):
                return category
        
        logger.warning(f"Категория с ID={category_id} не найдена")
        return None
    
    async def reload_categories(self) -> bool:
        """
        Перезагрузить категории из УС
        ЗАЧЕМ: Обновить список категорий без перезапуска сервиса
        
        Returns:
            bool: True если успешно
        """
        logger.info("Перезагрузка категорий...")
        return await self.load_categories(force_reload=True)
    
    def get_categories_summary(self) -> Dict[str, Any]:
        """
        Получить сводку по категориям
        ЗАЧЕМ: Информация для мониторинга и отладки
        
        Returns:
            Dict: Сводная информация
        """
        return {
            'total': len(self.categories),
            'loaded': self.categories_loaded,
            'categories': [
                {
                    'id': cat['id'],
                    'name': cat['name'],
                    'has_prompt': bool(cat['prompt']),
                    'has_workflow': bool(cat['workflow'])
                }
                for cat in self.categories
            ]
        }


# Глобальный экземпляр
# ЗАЧЕМ: Единая точка доступа к категориям
category_manager = CategoryManager()


async def load_categories(force_reload: bool = False) -> bool:
    """
    Удобная функция для загрузки категорий
    ЗАЧЕМ: Упрощенный API для использования в других модулях
    
    Args:
        force_reload: Принудительная перезагрузка
    
    Returns:
        bool: True если успешно
    """
    return await category_manager.load_categories(force_reload)


def get_categories() -> List[Dict[str, Any]]:
    """
    Получить список категорий
    ЗАЧЕМ: Упрощенный доступ к категориям
    
    Returns:
        List[Dict]: Список категорий
    """
    return category_manager.get_categories()


def build_categories_prompt() -> str:
    """
    Сформировать промпт с категориями
    ЗАЧЕМ: Упрощенный API для формирования промпта
    
    Returns:
        str: Промпт с категориями
    """
    return category_manager.build_categories_prompt()


def find_category_by_name(category_name: str) -> Optional[Dict[str, Any]]:
    """
    Найти категорию по названию
    ЗАЧЕМ: Упрощенный API для поиска категории
    
    Args:
        category_name: Название категории
    
    Returns:
        Dict: Категория или None
    """
    return category_manager.find_category_by_name(category_name)
