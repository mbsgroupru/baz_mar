#!/usr/bin/env python3
"""
Скрипт для проверки полей УС ID=227
"""
import asyncio
import sys
import os
from pathlib import Path

# Добавляем путь к проекту
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from src.tools.bitrix_client import b24


async def check_us227_fields():
    """Получить список всех полей УС 227"""
    
    print('Получение полей УС ID=227...')
    print('=' * 80)
    
    try:
        result = await b24.call('lists.field.get', {
            'IBLOCK_TYPE_ID': 'lists_socnet',
            'IBLOCK_ID': 227
        })
        
        if isinstance(result, dict):
            fields_list = []
            for field_id, field_data in result.items():
                name = field_data.get('NAME', 'Без названия')
                field_type = field_data.get('TYPE', 'unknown')
                is_required = field_data.get('IS_REQUIRED', 'N')
                sort = field_data.get('SORT', 500)
                
                fields_list.append({
                    'id': field_id,
                    'name': name,
                    'type': field_type,
                    'required': is_required,
                    'sort': sort
                })
            
            # Сортируем по SORT, потом по ID
            fields_list.sort(key=lambda x: (x['sort'], x['id']))
            
            print(f'\nВсего полей: {len(fields_list)}\n')
            
            for field in fields_list:
                req_mark = '⚠️ ' if field['required'] == 'Y' else '   '
                print(f"{req_mark}{field['id']:<20} {field['name']:<50} (тип: {field['type']}, sort: {field['sort']})")
            
            # Выделяем поля PROPERTY_*
            print('\n' + '=' * 80)
            print('Только PROPERTY поля:')
            print('=' * 80)
            
            property_fields = [f for f in fields_list if f['id'].startswith('PROPERTY_')]
            for field in property_fields:
                req_mark = '⚠️ ' if field['required'] == 'Y' else '   '
                print(f"{req_mark}{field['id']:<20} {field['name']}")
                
        else:
            print('Неожиданный формат ответа:', result)
            
    except Exception as e:
        print(f'Ошибка: {e}')
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    asyncio.run(check_us227_fields())
