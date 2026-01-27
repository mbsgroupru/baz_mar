"""
Office Converter - конвертация старых форматов Office
ЗАЧЕМ: Обработка DOC, XLS, PPT через конвертацию в современные форматы
Затрагивает: LibreOffice, временные файлы
"""

import os
import logging
import tempfile
import subprocess
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class OfficeConverter:
    """
    Конвертер старых форматов Office в современные
    ЗАЧЕМ: Обработка DOC → DOCX, XLS → XLSX для извлечения текста
    """
    
    def __init__(self):
        """
        Инициализация конвертера
        """
        self.libreoffice_path = self._find_libreoffice()
        
        if self.libreoffice_path:
            logger.info(f"LibreOffice найден: {self.libreoffice_path}")
        else:
            logger.warning("LibreOffice не найден. Конвертация старых форматов недоступна.")
    
    def _find_libreoffice(self) -> Optional[str]:
        """
        Найти путь к LibreOffice
        ЗАЧЕМ: Определить доступность LibreOffice в системе
        
        Returns:
            str: Путь к LibreOffice или None
        """
        # Возможные пути к LibreOffice
        possible_paths = [
            '/usr/bin/libreoffice',
            '/usr/bin/soffice',
            '/snap/bin/libreoffice',
            '/opt/libreoffice/program/soffice',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # Пробуем найти через which
        try:
            result = subprocess.run(
                ['which', 'libreoffice'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        
        return None
    
    def is_available(self) -> bool:
        """
        Проверить доступность конвертера
        
        Returns:
            bool: True если LibreOffice доступен
        """
        return self.libreoffice_path is not None
    
    async def convert_to_pdf(
        self,
        content: bytes,
        filename: str
    ) -> Optional[bytes]:
        """
        Конвертировать файл в PDF
        ЗАЧЕМ: Преобразовать старый формат в PDF для извлечения текста
        
        Args:
            content: Содержимое файла в байтах
            filename: Имя файла (для определения типа)
        
        Returns:
            bytes: Содержимое PDF или None
        """
        if not self.is_available():
            logger.warning("LibreOffice недоступен для конвертации")
            return None
        
        try:
            # Создаем временную директорию
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                
                # Сохраняем исходный файл
                input_file = temp_path / filename
                input_file.write_bytes(content)
                
                # Конвертируем в PDF
                logger.info(f"Конвертация {filename} в PDF через LibreOffice...")
                
                result = subprocess.run(
                    [
                        self.libreoffice_path,
                        '--headless',
                        '--convert-to', 'pdf',
                        '--outdir', str(temp_path),
                        str(input_file)
                    ],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode != 0:
                    logger.error(f"Ошибка конвертации: {result.stderr}")
                    return None
                
                # Ищем созданный PDF
                pdf_filename = input_file.stem + '.pdf'
                pdf_file = temp_path / pdf_filename
                
                if not pdf_file.exists():
                    logger.error(f"PDF файл не создан: {pdf_filename}")
                    return None
                
                # Читаем PDF
                pdf_content = pdf_file.read_bytes()
                logger.info(f"Конвертация успешна: {len(pdf_content)} байт")
                
                return pdf_content
                
        except subprocess.TimeoutExpired:
            logger.error(f"Таймаут конвертации {filename}")
            return None
        except Exception as e:
            logger.error(f"Ошибка конвертации {filename}: {e}", exc_info=True)
            return None
