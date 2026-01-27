"""
Инструменты для работы с Универсальными списками в Битрикс24
ЗАЧЕМ: Получение и создание элементов универсальных списков (lists)
Затрагивает: lists.element.get, lists.element.add API
"""

from typing import Optional, Dict, Any, List
from .bitrix_client import b24


async def get_list_elements(
    iblock_id: Optional[int] = None,
    iblock_code: Optional[str] = None,
    iblock_type_id: str = "lists",
    element_id: Optional[int] = None,
    filter_params: Optional[Dict[str, Any]] = None,
    select: Optional[List[str]] = None,
    limit: int = 50
) -> Dict[str, Any]:
    """
    Получить элементы универсального списка из Битрикс24
    ЗАЧЕМ: Чтение данных из универсальных списков для обработки и анализа
    
    ВАЖНО: Использует пагинацию для получения всех элементов (не только первых 50)
    """
    
    if not iblock_id and not iblock_code:
        return {'success': False, 'error': 'Необходимо указать IBLOCK_ID или IBLOCK_CODE'}
    
    params = {'IBLOCK_TYPE_ID': iblock_type_id}
    
    if iblock_id:
        params['IBLOCK_ID'] = iblock_id
    if iblock_code:
        params['IBLOCK_CODE'] = iblock_code
    if element_id:
        params['ELEMENT_ID'] = element_id
    if filter_params:
        params['FILTER'] = filter_params
    if select:
        params['SELECT'] = select
    
    try:
        all_elements = []
        start = 0
        batch_size = 50  # Максимум за один запрос в Bitrix24
        
        # Пагинация: получаем все элементы порциями по 50
        while True:
            # Добавляем параметр start для пагинации
            current_params = params.copy()
            if start > 0:
                current_params['start'] = start
            
            result = await b24.call('lists.element.get', current_params)
            
            # Результат может быть списком напрямую или в result['result']
            if isinstance(result, list):
                elements = result
            elif isinstance(result, dict):
                elements = result.get('result', [])
            else:
                elements = []
            
            # Если элементов нет - выходим
            if not elements:
                break
            
            # Нормализуем elements в список
            if not isinstance(elements, list):
                elements = [elements]
            
            # Проверяем не превысим ли лимит
            remaining = limit - len(all_elements)
            if remaining <= 0:
                break
            
            # Добавляем только нужное количество элементов
            if len(elements) > remaining:
                all_elements.extend(elements[:remaining])
                break
            else:
                all_elements.extend(elements)
            
            # Если получили меньше batch_size - это последняя порция
            if len(elements) < batch_size:
                break
            
            # Переходим к следующей порции
            start += batch_size
        
        return {
            'success': True,
            'count': len(all_elements),
            'elements': all_elements
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}


async def add_list_element(
    iblock_id: Optional[int] = None,
    iblock_code: Optional[str] = None,
    iblock_type_id: str = "lists",
    element_code: str = None,
    fields: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Создать элемент в универсальном списке Битрикс24
    ЗАЧЕМ: Добавление новых записей в универсальные списки
    """
    
    if not iblock_id and not iblock_code:
        return {'success': False, 'error': 'Необходимо указать IBLOCK_ID или IBLOCK_CODE'}
    
    if not element_code:
        return {'success': False, 'error': 'Необходимо указать ELEMENT_CODE'}
    
    if not fields:
        return {'success': False, 'error': 'Необходимо указать FIELDS'}
    
    params = {
        'IBLOCK_TYPE_ID': iblock_type_id,
        'ELEMENT_CODE': element_code,
        'FIELDS': fields
    }
    
    if iblock_id:
        params['IBLOCK_ID'] = iblock_id
    if iblock_code:
        params['IBLOCK_CODE'] = iblock_code
    
    try:
        result = await b24.call('lists.element.add', params)
        
        # Результат может быть числом (ID) напрямую или в result['result']
        if isinstance(result, (int, str)):
            element_id = result
        elif isinstance(result, dict):
            element_id = result.get('result')
        else:
            element_id = None
        
        if element_id:
            return {'success': True, 'element_id': element_id}
        else:
            return {'success': False, 'error': 'Не удалось создать элемент'}
        
    except Exception as e:
        return {'success': False, 'error': str(e)}


__all__ = ['get_list_elements', 'add_list_element']
