"""
Client Classifier - классификация клиентов (Действующий/Недействующий/Дилер)
ЗАЧЕМ: Определение статуса клиента для потока CRM
Затрагивает: УС 216 (дилеры), CRM контакты/компании
"""

import logging
from typing import Dict, Any, Optional, List
from src.tools.lists_tools import get_list_elements
from src.tools.bitrix_client import b24

logger = logging.getLogger(__name__)


class ClientClassifier:
    """
    Класс для классификации клиентов
    ЗАЧЕМ: Определить является ли клиент действующим, недействующим или дилером
    """
    
    # ID значений для поля PROPERTY_1971 (Классификация)
    CLASSIFICATION_ACTIVE = "2803"      # Действующий клиент
    CLASSIFICATION_INACTIVE = "2804"    # Недействующий клиент
    CLASSIFICATION_DEALER = "2805"      # Дилер
    
    def __init__(self):
        """Инициализация классификатора"""
        self.dealers_cache: List[Dict[str, Any]] = []
        self.dealers_loaded = False
        logger.info("ClientClassifier инициализирован")
    
    async def classify_client(
        self,
        client_data: Dict[str, Any],
        dealer_info: Dict[str, Any],
        category_name: str
    ) -> Dict[str, Any]:
        """
        Классифицировать клиента
        ЗАЧЕМ: Определить статус клиента для записи в УС
        
        Args:
            client_data: Данные клиента из AI (inn, company_name, contact_person, email, phone)
            dealer_info: Информация о дилере из AI (is_dealer_related, dealer_name, etc.)
            category_name: Название категории письма
        
        Returns:
            Dict: {
                'classification': '2803'|'2804'|'2805',
                'dealer_id': int|None,
                'reason': str
            }
        """
        logger.info(f"Классификация клиента для категории: {category_name}")
        
        # Проверяем нужна ли классификация для этой категории
        # Используем частичное совпадение, т.к. AI может добавлять уточнения в скобках
        crm_categories = ["Обращение клиента", "Письмо-запрос"]
        category_matches = any(cat.lower() in category_name.lower() for cat in crm_categories)
        
        if not category_matches:
            logger.debug(f"Категория '{category_name}' не требует классификации")
            return {
                'classification': None,
                'dealer_id': None,
                'reason': 'Category does not require classification'
            }
        
        # 1. Сначала проверяем дилеров
        if dealer_info.get('is_dealer_related'):
            logger.info("Письмо связано с дилером, ищем в УС дилеров...")
            dealer_result = await self._search_dealer(dealer_info)
            
            if dealer_result['found']:
                logger.info(f"✅ Найден дилер: {dealer_result['dealer_name']}")
                return {
                    'classification': self.CLASSIFICATION_DEALER,
                    'dealer_id': dealer_result['dealer_id'],
                    'reason': f"Dealer found: {dealer_result['dealer_name']}"
                }
        
        # 2. Если не дилер - ищем в CRM (контакты/компании)
        logger.info("Поиск клиента в CRM...")
        crm_result = await self._search_in_crm(client_data)
        
        if crm_result['found']:
            logger.info(f"✅ Найден в CRM: {crm_result['entity_type']} ID={crm_result['entity_id']}")
            return {
                'classification': self.CLASSIFICATION_ACTIVE,
                'dealer_id': None,
                'reason': f"Found in CRM: {crm_result['entity_type']} ID={crm_result['entity_id']}"
            }
        
        # 3. Если не найден - недействующий клиент
        logger.info("❌ Клиент не найден в CRM")
        return {
            'classification': self.CLASSIFICATION_INACTIVE,
            'dealer_id': None,
            'reason': 'Not found in CRM'
        }
    
    async def _search_dealer(self, dealer_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Поиск дилера в УС 216
        ЗАЧЕМ: Найти дилера по названию, телефону, email или ИНН
        
        Args:
            dealer_info: Информация о дилере из AI
        
        Returns:
            Dict: {'found': bool, 'dealer_id': int|None, 'dealer_name': str}
        """
        try:
            # Загружаем список дилеров если еще не загружен
            if not self.dealers_loaded:
                await self._load_dealers()
            
            dealer_name = dealer_info.get('dealer_name', '').strip().lower()
            dealer_phone = dealer_info.get('dealer_phone', '').strip()
            dealer_email = dealer_info.get('dealer_email', '').strip().lower()
            dealer_inn = dealer_info.get('dealer_inn', '').strip()
            
            logger.debug(f"Поиск дилера: name={dealer_name}, phone={dealer_phone}, email={dealer_email}")
            
            # Ищем совпадения в кэше дилеров
            for dealer in self.dealers_cache:
                dealer_id = dealer.get('ID')
                name = dealer.get('NAME', '').strip().lower()
                
                # Получаем поля дилера
                phone = self._get_dealer_field(dealer, 'PROPERTY_1968')  # Телефон
                email = self._get_dealer_field(dealer, 'PROPERTY_1969')  # Email
                
                # Проверяем совпадение по названию
                if dealer_name and (dealer_name in name or name in dealer_name):
                    logger.debug(f"Совпадение по названию: {name}")
                    return {
                        'found': True,
                        'dealer_id': int(dealer_id),
                        'dealer_name': dealer.get('NAME')
                    }
                
                # Проверяем совпадение по телефону
                if dealer_phone and phone and self._normalize_phone(dealer_phone) == self._normalize_phone(phone):
                    logger.debug(f"Совпадение по телефону: {phone}")
                    return {
                        'found': True,
                        'dealer_id': int(dealer_id),
                        'dealer_name': dealer.get('NAME')
                    }
                
                # Проверяем совпадение по email
                if dealer_email and email and dealer_email == email.lower():
                    logger.debug(f"Совпадение по email: {email}")
                    return {
                        'found': True,
                        'dealer_id': int(dealer_id),
                        'dealer_name': dealer.get('NAME')
                    }
            
            logger.debug("Дилер не найден")
            return {'found': False, 'dealer_id': None, 'dealer_name': ''}
            
        except Exception as e:
            logger.error(f"Ошибка поиска дилера: {e}", exc_info=True)
            return {'found': False, 'dealer_id': None, 'dealer_name': ''}
    
    async def _load_dealers(self):
        """
        Загрузить список дилеров из УС 216
        ЗАЧЕМ: Кэшировать дилеров для быстрого поиска
        """
        logger.info("Загрузка дилеров из УС 216...")
        
        try:
            result = await get_list_elements(
                iblock_id=216,
                iblock_type_id='lists_socnet',
                limit=100
            )
            
            if result.get('success'):
                self.dealers_cache = result.get('elements', [])
                self.dealers_loaded = True
                logger.info(f"✅ Загружено {len(self.dealers_cache)} дилеров")
            else:
                logger.error(f"Ошибка загрузки дилеров: {result.get('error')}")
                self.dealers_cache = []
                
        except Exception as e:
            logger.error(f"Исключение при загрузке дилеров: {e}", exc_info=True)
            self.dealers_cache = []
    
    async def _search_in_crm(self, client_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Поиск клиента в CRM (контакты и компании)
        ЗАЧЕМ: Определить является ли клиент действующим
        
        Args:
            client_data: Данные клиента (inn, company_name, contact_person, email, phone)
        
        Returns:
            Dict: {'found': bool, 'entity_type': str, 'entity_id': int}
        """
        try:
            inn = client_data.get('inn', '').strip()
            company_name = client_data.get('company_name', '').strip()
            contact_person = client_data.get('contact_person', '').strip()
            email = client_data.get('email', '').strip()
            phone = client_data.get('phone', '').strip()
            
            logger.debug(f"Поиск в CRM: inn={inn}, company={company_name}, person={contact_person}")
            
            # 1. Поиск по ИНН в компаниях (если указан)
            if inn:
                result = await self._search_company_by_inn(inn)
                if result['found']:
                    return result
            
            # 2. Поиск по названию компании
            if company_name:
                result = await self._search_company_by_name(company_name)
                if result['found']:
                    return result
            
            # 3. Поиск по ФИО в контактах
            if contact_person:
                result = await self._search_contact_by_name(contact_person)
                if result['found']:
                    return result
            
            # 4. Поиск по email
            if email:
                result = await self._search_by_email(email)
                if result['found']:
                    return result
            
            return {'found': False, 'entity_type': None, 'entity_id': None}
            
        except Exception as e:
            logger.error(f"Ошибка поиска в CRM: {e}", exc_info=True)
            return {'found': False, 'entity_type': None, 'entity_id': None}
    
    async def _search_company_by_inn(self, inn: str) -> Dict[str, Any]:
        """Поиск компании по ИНН"""
        try:
            result = await b24.call('crm.company.list', {
                'filter': {'RQ_INN': inn},
                'select': ['ID', 'TITLE']
            })
            
            companies = result if isinstance(result, list) else []
            
            if companies:
                company = companies[0]
                logger.debug(f"Найдена компания по ИНН: {company.get('TITLE')}")
                return {
                    'found': True,
                    'entity_type': 'company',
                    'entity_id': int(company.get('ID'))
                }
            
            return {'found': False, 'entity_type': None, 'entity_id': None}
            
        except Exception as e:
            logger.error(f"Ошибка поиска компании по ИНН: {e}")
            return {'found': False, 'entity_type': None, 'entity_id': None}
    
    async def _search_company_by_name(self, name: str) -> Dict[str, Any]:
        """Поиск компании по названию"""
        try:
            result = await b24.call('crm.company.list', {
                'filter': {'%TITLE': name},
                'select': ['ID', 'TITLE']
            })
            
            companies = result if isinstance(result, list) else []
            
            if companies:
                company = companies[0]
                logger.debug(f"Найдена компания по названию: {company.get('TITLE')}")
                return {
                    'found': True,
                    'entity_type': 'company',
                    'entity_id': int(company.get('ID'))
                }
            
            return {'found': False, 'entity_type': None, 'entity_id': None}
            
        except Exception as e:
            logger.error(f"Ошибка поиска компании по названию: {e}")
            return {'found': False, 'entity_type': None, 'entity_id': None}
    
    async def _search_contact_by_name(self, name: str) -> Dict[str, Any]:
        """Поиск контакта по ФИО"""
        try:
            result = await b24.call('crm.contact.list', {
                'filter': {'%NAME': name},
                'select': ['ID', 'NAME', 'LAST_NAME']
            })
            
            contacts = result if isinstance(result, list) else []
            
            if contacts:
                contact = contacts[0]
                full_name = f"{contact.get('NAME', '')} {contact.get('LAST_NAME', '')}".strip()
                logger.debug(f"Найден контакт по ФИО: {full_name}")
                return {
                    'found': True,
                    'entity_type': 'contact',
                    'entity_id': int(contact.get('ID'))
                }
            
            return {'found': False, 'entity_type': None, 'entity_id': None}
            
        except Exception as e:
            logger.error(f"Ошибка поиска контакта по ФИО: {e}")
            return {'found': False, 'entity_type': None, 'entity_id': None}
    
    async def _search_by_email(self, email: str) -> Dict[str, Any]:
        """Поиск по email в контактах и компаниях"""
        try:
            # Сначала ищем в контактах
            result = await b24.call('crm.contact.list', {
                'filter': {'EMAIL': email},
                'select': ['ID', 'NAME', 'LAST_NAME']
            })
            
            contacts = result if isinstance(result, list) else []
            
            if contacts:
                contact = contacts[0]
                logger.debug(f"Найден контакт по email: {email}")
                return {
                    'found': True,
                    'entity_type': 'contact',
                    'entity_id': int(contact.get('ID'))
                }
            
            # Если не найден в контактах - ищем в компаниях
            result = await b24.call('crm.company.list', {
                'filter': {'EMAIL': email},
                'select': ['ID', 'TITLE']
            })
            
            companies = result if isinstance(result, list) else []
            
            if companies:
                company = companies[0]
                logger.debug(f"Найдена компания по email: {email}")
                return {
                    'found': True,
                    'entity_type': 'company',
                    'entity_id': int(company.get('ID'))
                }
            
            return {'found': False, 'entity_type': None, 'entity_id': None}
            
        except Exception as e:
            logger.error(f"Ошибка поиска по email: {e}")
            return {'found': False, 'entity_type': None, 'entity_id': None}
    
    def _get_dealer_field(self, dealer: Dict[str, Any], field_name: str) -> str:
        """
        Извлечь значение поля дилера
        ЗАЧЕМ: Получить значение из структуры PROPERTY_XXX
        """
        field_value = dealer.get(field_name, {})
        
        if isinstance(field_value, dict):
            # Берем первое значение из словаря
            first_value = next(iter(field_value.values()), '')
            return str(first_value).strip().lower()
        
        return str(field_value).strip().lower()
    
    def _normalize_phone(self, phone: str) -> str:
        """
        Нормализовать телефон для сравнения
        ЗАЧЕМ: Убрать все лишние символы для корректного сравнения
        """
        import re
        # Оставляем только цифры
        return re.sub(r'\D', '', phone)
    
    async def reload_dealers(self):
        """
        Перезагрузить список дилеров
        ЗАЧЕМ: Обновить кэш дилеров
        """
        self.dealers_loaded = False
        await self._load_dealers()


# Глобальный экземпляр
client_classifier = ClientClassifier()


async def classify_client(
    client_data: Dict[str, Any],
    dealer_info: Dict[str, Any],
    category_name: str
) -> Dict[str, Any]:
    """
    Удобная функция для классификации клиента
    ЗАЧЕМ: Упрощенный API
    """
    return await client_classifier.classify_client(client_data, dealer_info, category_name)
