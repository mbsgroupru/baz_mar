"""
Инструменты для работы с файлами из Битрикс24
ЗАЧЕМ: Получение и скачивание файлов из email дел
Затрагивает: disk.file.get API, скачивание файлов
"""

from typing import Optional, Dict, Any, List
import aiohttp
from .bitrix_client import b24


async def get_email_attachments(
    activity_id: int
) -> Dict[str, Any]:
    """
    Получить вложения из email дела
    ЗАЧЕМ: Извлечь файлы из письма для анализа ИИ
    
    Args:
        activity_id: ID email дела
    
    Returns:
        dict: {
            'success': bool,
            'files': List[dict] - список файлов с метаданными
        }
    """
    try:
        # Получаем email дело
        activity = await b24.call('crm.activity.get', {'id': activity_id})
        
        if isinstance(activity, dict) and 'result' in activity:
            email_data = activity['result']
        elif isinstance(activity, dict):
            email_data = activity
        else:
            return {'success': False, 'error': 'Не удалось получить email дело', 'files': []}
        
        files_raw = email_data.get('FILES', [])
        if not files_raw or not isinstance(files_raw, list):
            return {'success': True, 'files': []}
        
        # Получаем метаданные для каждого файла через disk.file.get
        files_with_metadata = []
        for file_item in files_raw:
            if not isinstance(file_item, dict):
                continue
            
            file_id = file_item.get('id') or file_item.get('ID')
            if not file_id:
                continue
            
            try:
                disk_file = await b24.call('disk.file.get', {'id': file_id})
                
                # Ответ может быть напрямую dict или в result
                if isinstance(disk_file, dict) and 'result' in disk_file:
                    disk_data = disk_file['result']
                elif isinstance(disk_file, dict) and 'ID' in disk_file:
                    disk_data = disk_file
                else:
                    continue
                
                if disk_data and 'ID' in disk_data:
                    files_with_metadata.append({
                        'id': disk_data.get('ID'),
                        'name': disk_data.get('NAME'),
                        'size': int(disk_data.get('SIZE', 0)),
                        'file_id': disk_data.get('FILE_ID'),
                        'download_url': disk_data.get('DOWNLOAD_URL'),
                        'type': disk_data.get('TYPE'),
                        'storage_id': disk_data.get('STORAGE_ID')
                    })
            except Exception as e:
                # Пропускаем файлы с ошибками
                continue
        
        return {
            'success': True,
            'files': files_with_metadata
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'files': []
        }


async def download_file_content(
    download_url: str,
    max_size_mb: int = 10
) -> Dict[str, Any]:
    """
    Скачать содержимое файла по URL
    ЗАЧЕМ: Получить содержимое файла для передачи в ИИ
    
    Args:
        download_url: URL для скачивания файла
        max_size_mb: Максимальный размер файла в МБ
    
    Returns:
        dict: {
            'success': bool,
            'content': bytes - содержимое файла,
            'content_type': str - MIME тип
        }
    """
    try:
        max_size_bytes = max_size_mb * 1024 * 1024
        
        async with aiohttp.ClientSession() as session:
            async with session.get(download_url) as response:
                if response.status != 200:
                    return {
                        'success': False,
                        'error': f'HTTP {response.status}'
                    }
                
                # Проверяем размер
                content_length = response.headers.get('Content-Length')
                if content_length and int(content_length) > max_size_bytes:
                    return {
                        'success': False,
                        'error': f'Файл слишком большой: {int(content_length) / 1024 / 1024:.1f} МБ'
                    }
                
                content = await response.read()
                
                # Дополнительная проверка размера
                if len(content) > max_size_bytes:
                    return {
                        'success': False,
                        'error': f'Файл слишком большой: {len(content) / 1024 / 1024:.1f} МБ'
                    }
                
                return {
                    'success': True,
                    'content': content,
                    'content_type': response.headers.get('Content-Type', 'application/octet-stream'),
                    'size': len(content)
                }
                
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
