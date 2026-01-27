#!/usr/bin/env python3
"""
Скрипт для проверки пользователей и категорий
"""
import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from src.tools.bitrix_client import b24
from src.tools.lists_tools import get_list_elements


async def check_users():
    """Проверить пользователей и поле 'Вид деятельности'"""
    
    print('=' * 80)
    print('ПРОВЕРКА ПОЛЬЗОВАТЕЛЕЙ')
    print('=' * 80)
    
    try:
        # Получаем описание пользовательских полей
        print('\n1. Получение описания пользовательских полей...')
        fields = await b24.call('user.fields', {})
        
        if isinstance(fields, dict):
            print('\nПользовательские поля (UF_*):')
            for field_id, field_data in fields.items():
                if field_id.startswith('UF_'):
                    if isinstance(field_data, dict):
                        name = field_data.get('EDIT_FORM_LABEL', {})
                        if isinstance(name, dict):
                            name = name.get('ru', 'Без названия')
                        field_type = field_data.get('USER_TYPE_ID', 'unknown')
                        print(f'  {field_id}: {name} (тип: {field_type})')
                    else:
                        print(f'  {field_id}: {field_data}')
        
        # Получаем список активных пользователей
        print('\n2. Получение списка активных пользователей...')
        users = await b24.call('user.get', {
            'filter': {'ACTIVE': True}
        })
        
        if users:
            print(f'\nНайдено активных пользователей: {len(users)}')
            
            # Ищем пользователей с заполненным полем "Вид деятельности"
            users_with_activity = []
            
            for user in users[:5]:  # Показываем первых 5 для примера
                user_id = user.get('ID')
                name = f"{user.get('NAME', '')} {user.get('LAST_NAME', '')}".strip()
                
                print(f'\n  Пользователь ID={user_id}: {name}')
                print(f'    Все UF_ поля:')
                for key, value in user.items():
                    if key.startswith('UF_') and value:
                        print(f'      {key}: {value}')
                
                # Проверяем руководителя
                head_id = user.get('UF_DEPARTMENT_HEAD')
                if head_id:
                    print(f'    Руководитель: {head_id}')
        
    except Exception as e:
        print(f'Ошибка: {e}')
        import traceback
        traceback.print_exc()


async def check_categories():
    """Проверить категории из УС 215"""
    
    print('\n' + '=' * 80)
    print('ПРОВЕРКА КАТЕГОРИЙ УС 215')
    print('=' * 80)
    
    try:
        result = await get_list_elements(
            iblock_id=215,
            iblock_type_id='lists_socnet',
            limit=100
        )
        
        if result.get('success'):
            categories = result.get('elements', [])
            print(f'\nНайдено категорий: {len(categories)}')
            
            # Ищем нужные категории
            target_categories = ['Договорные документы', 'Коммерческое предложение']
            
            print('\nПоиск целевых категорий:')
            for target in target_categories:
                found = False
                for cat in categories:
                    name = cat.get('NAME', '')
                    if target.lower() in name.lower():
                        print(f'\n  ✅ Найдена: "{name}"')
                        print(f'     ID: {cat.get("ID")}')
                        print(f'     Workflow: {cat.get("PROPERTY_1930")}')
                        found = True
                        break
                
                if not found:
                    print(f'\n  ❌ НЕ найдена: "{target}"')
            
            print('\n\nВсе категории:')
            for cat in categories:
                print(f'  - {cat.get("NAME")} (ID={cat.get("ID")})')
        
    except Exception as e:
        print(f'Ошибка: {e}')
        import traceback
        traceback.print_exc()


async def main():
    await check_users()
    await check_categories()
    
    print('\n' + '=' * 80)
    print('ПРОВЕРКА ЗАВЕРШЕНА')
    print('=' * 80)


if __name__ == '__main__':
    asyncio.run(main())
