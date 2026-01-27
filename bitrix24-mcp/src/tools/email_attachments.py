"""
Инструменты для работы с вложениями email
ЗАЧЕМ: Извлечение файлов из email для анализа ИИ
Затрагивает: crm.activity.get, disk.file.get API
"""

from typing import Dict, Any
from .bitrix_client import b24


async def get_email_attachments(
    activity_id: int,
    download_content: bool = False
) -> Dict[str, Any]:
    """
    Получить вложения для конкретного email дела
    ЗАЧЕМ: Извлечение файлов из email для анализа ИИ (PDF, DOCX, изображения)
    
    Args:
        activity_id: ID email дела
        download_content: Скачать содержимое файлов (по умолчанию False)
    
    Returns:
        dict: {
            'success': bool,
            'activity_id': int,
            'count': int,
            'attachments': List[dict] - список вложений
        }
    """
    
    try:
        # Получить информацию о email деле
        # ЗАЧЕМ: Извлечь список файлов, прикрепленных к письму
        activity = await b24.call('crm.activity.get', {'id': activity_id})
        
        # Парсим результат
        if isinstance(activity, dict) and 'result' in activity:
            activity_data = activity['result']
        else:
            activity_data = activity if isinstance(activity, dict) else {}
        
        # Получить список файлов
        files = activity_data.get('FILES', [])
        
        attachments = []
        for file_info in files:
            attachment = {
                'id': file_info.get('id'),
                'name': file_info.get('name'),
                'size': file_info.get('size'),
                'type': file_info.get('type'),
                'download_url': file_info.get('downloadUrl')
            }
            
            # Опционально: скачать содержимое файла
            # ЗАЧЕМ: Для передачи содержимого файла в ИИ для анализа
            if download_content and attachment['download_url']:
                try:
                    file_content = await b24.call('disk.file.get', {
                        'id': file_info.get('id')
                    })
                    attachment['content_base64'] = file_content.get('result', {}).get('DOWNLOAD_URL')
                except Exception as e:
                    attachment['error'] = str(e)
            
            attachments.append(attachment)
        
        return {
            'success': True,
            'activity_id': activity_id,
            'count': len(attachments),
            'attachments': attachments
        }
        
    except Exception as e:
        return {
            'success': False,
            'activity_id': activity_id,
            'error': str(e),
            'count': 0,
            'attachments': []
        }
