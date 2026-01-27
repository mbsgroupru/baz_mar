"""
Responsible Assigner - назначение ответственного для категорий
ЗАЧЕМ: Автоматический подбор ответственного сотрудника по виду деятельности
Затрагивает: user.get API, Yandex GPT для подбора
"""

import logging
from typing import Dict, Any, Optional, List
from src.tools.bitrix_client import b24

logger = logging.getLogger(__name__)


class ResponsibleAssigner:
    """
    Класс для назначения ответственного сотрудника
    ЗАЧЕМ: Подбор ответственного по виду деятельности для определенных категорий
    """
    
    # Категории, для которых нужно назначать ответственного
    TARGET_CATEGORIES = [
        "Договорные документы",
        "Коммерческое предложение"
    ]
    
    # Поле "Вид деятельности" в профиле пользователя
    ACTIVITY_FIELD = "UF_USR_1658408038393"
    
    def __init__(self):
        """Инициализация"""
        self.users_cache: List[Dict[str, Any]] = []
        self.users_loaded = False
        logger.info("ResponsibleAssigner инициализирован")
    
    async def assign_responsible(
        self,
        category_name: str,
        email_subject: str = "",
        email_description: str = ""
    ) -> Optional[int]:
        """
        Назначить ответственного для категории
        ЗАЧЕМ: Найти подходящего сотрудника по виду деятельности
        
        Args:
            category_name: Название категории письма
            email_subject: Тема письма (для контекста)
            email_description: Описание письма (для контекста)
        
        Returns:
            int: ID ответственного пользователя или None
        """
        logger.info(f"Назначение ответственного для категории: {category_name}")
        
        # Проверяем нужна ли обработка для этой категории
        if not self._is_target_category(category_name):
            logger.debug(f"Категория '{category_name}' не требует назначения ответственного")
            return None
        
        # Загружаем пользователей если еще не загружены
        if not self.users_loaded:
            await self._load_users()
        
        # Фильтруем пользователей с заполненным видом деятельности
        users_with_activity = [
            u for u in self.users_cache 
            if u.get(self.ACTIVITY_FIELD)
        ]
        
        if not users_with_activity:
            logger.warning("Нет пользователей с заполненным видом деятельности")
            return None
        
        logger.info(f"Найдено {len(users_with_activity)} пользователей с видом деятельности")
        
        # Подбираем наиболее подходящего
        candidates = self._match_by_activity(
            users_with_activity,
            category_name,
            email_subject,
            email_description
        )
        
        if not candidates:
            logger.warning("Не найдено подходящих кандидатов")
            return None
        
        # Если один кандидат - возвращаем его
        if len(candidates) == 1:
            user_id = candidates[0]['ID']
            user_name = f"{candidates[0].get('NAME', '')} {candidates[0].get('LAST_NAME', '')}".strip()
            logger.info(f"✅ Назначен ответственный: {user_name} (ID={user_id})")
            return int(user_id)
        
        # Если несколько - ищем их общего руководителя
        logger.info(f"Найдено {len(candidates)} кандидатов, ищем руководителя...")
        head_id = await self._find_common_head(candidates)
        
        if head_id:
            logger.info(f"✅ Назначен руководитель (ID={head_id})")
            return head_id
        
        # Если руководитель не найден - берем первого кандидата
        user_id = candidates[0]['ID']
        user_name = f"{candidates[0].get('NAME', '')} {candidates[0].get('LAST_NAME', '')}".strip()
        logger.info(f"✅ Назначен первый кандидат: {user_name} (ID={user_id})")
        return int(user_id)
    
    def _is_target_category(self, category_name: str) -> bool:
        """
        Проверить является ли категория целевой
        ЗАЧЕМ: Определить нужно ли назначать ответственного
        """
        category_lower = category_name.lower().strip()
        return any(
            category_lower == target.lower().strip()
            for target in self.TARGET_CATEGORIES
        )
    
    async def _load_users(self):
        """
        Загрузить список активных пользователей
        ЗАЧЕМ: Кэшировать пользователей для быстрого поиска
        """
        logger.info("Загрузка активных пользователей...")
        
        try:
            users = await b24.call('user.get', {
                'filter': {'ACTIVE': True}
            })
            
            if users:
                self.users_cache = users
                self.users_loaded = True
                logger.info(f"✅ Загружено {len(users)} пользователей")
            else:
                logger.error("Не удалось загрузить пользователей")
                self.users_cache = []
                
        except Exception as e:
            logger.error(f"Исключение при загрузке пользователей: {e}", exc_info=True)
            self.users_cache = []
    
    def _match_by_activity(
        self,
        users: List[Dict[str, Any]],
        category_name: str,
        email_subject: str,
        email_description: str
    ) -> List[Dict[str, Any]]:
        """
        Подобрать пользователей по виду деятельности
        ЗАЧЕМ: Найти сотрудников, чей вид деятельности соответствует категории
        
        Args:
            users: Список пользователей с видом деятельности
            category_name: Название категории
            email_subject: Тема письма
            email_description: Описание письма
        
        Returns:
            List[Dict]: Список подходящих кандидатов
        """
        candidates = []
        
        # Ключевые слова для категорий
        category_keywords = {
            "договорные документы": ["договор", "документац", "юридическ", "правов"],
            "коммерческое предложение": ["коммерч", "продаж", "маркетинг", "развити"]
        }
        
        category_lower = category_name.lower()
        keywords = []
        
        for cat, kw in category_keywords.items():
            if cat in category_lower:
                keywords = kw
                break
        
        # Ищем совпадения в виде деятельности
        for user in users:
            activity = user.get(self.ACTIVITY_FIELD, '').lower()
            
            if not activity:
                continue
            
            # Проверяем совпадение по ключевым словам
            match_score = 0
            for keyword in keywords:
                if keyword in activity:
                    match_score += 1
            
            if match_score > 0:
                user_name = f"{user.get('NAME', '')} {user.get('LAST_NAME', '')}".strip()
                logger.debug(f"Кандидат: {user_name} (score={match_score}, activity={activity[:50]}...)")
                candidates.append(user)
        
        return candidates
    
    async def _find_common_head(self, candidates: List[Dict[str, Any]]) -> Optional[int]:
        """
        Найти общего руководителя для кандидатов
        ЗАЧЕМ: Выбрать руководителя когда несколько подходящих сотрудников
        
        Args:
            candidates: Список кандидатов
        
        Returns:
            int: ID руководителя или None
        """
        # Собираем отделы кандидатов
        departments = set()
        for candidate in candidates:
            dept = candidate.get('UF_DEPARTMENT', [])
            if isinstance(dept, list):
                departments.update(dept)
            elif dept:
                departments.add(dept)
        
        if not departments:
            logger.debug("Нет информации об отделах кандидатов")
            return None
        
        logger.debug(f"Отделы кандидатов: {departments}")
        
        # Получаем информацию об отделах
        try:
            for dept_id in departments:
                dept_info = await b24.call('department.get', {'ID': dept_id})
                
                if dept_info and isinstance(dept_info, list) and len(dept_info) > 0:
                    head_id = dept_info[0].get('UF_HEAD')
                    if head_id:
                        logger.debug(f"Найден руководитель отдела {dept_id}: ID={head_id}")
                        return int(head_id)
        
        except Exception as e:
            logger.error(f"Ошибка получения информации об отделах: {e}")
        
        return None
    
    async def reload_users(self):
        """
        Перезагрузить список пользователей
        ЗАЧЕМ: Обновить кэш пользователей
        """
        self.users_loaded = False
        await self._load_users()


# Глобальный экземпляр
responsible_assigner = ResponsibleAssigner()


async def assign_responsible(
    category_name: str,
    email_subject: str = "",
    email_description: str = ""
) -> Optional[int]:
    """
    Удобная функция для назначения ответственного
    ЗАЧЕМ: Упрощенный API
    """
    return await responsible_assigner.assign_responsible(
        category_name,
        email_subject,
        email_description
    )
