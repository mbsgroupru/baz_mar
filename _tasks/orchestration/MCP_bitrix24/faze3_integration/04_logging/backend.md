# Backend: Логирование

**Статус:** 🔴 Не начато  
**Время:** 30 мин

---

## 📋 Описание

Настроить логирование для MCP сервера.

---

## 📁 ФАЙЛЫ ДЛЯ СОЗДАНИЯ

⚠️ **СОЗДАЙ ЭТОТ ФАЙЛ:**

### 1. `bitrix24-mcp/src/utils/logger.py` (~50 строк)

```python
"""
Логирование для MCP сервера
ЗАЧЕМ: Отслеживать работу системы и диагностировать проблемы
"""

import logging
import os
from datetime import datetime

# Создать папку для логов
LOG_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

# Настройка логгера
# ЗАЧЕМ: Единый формат логов для всей системы
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, 'mcp_server.log'), encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('MCP_Bitrix24')


def log_email_processed(email_id: str, category: str, priority: str, status: str):
    """
    Логировать обработку email
    ЗАЧЕМ: Отслеживать какие email обработаны и как классифицированы
    """
    logger.info(f"EMAIL | ID={email_id} | Category={category} | Priority={priority} | Status={status}")


def log_error(context: str, error: str):
    """
    Логировать ошибку
    ЗАЧЕМ: Быстро находить и исправлять проблемы
    """
    logger.error(f"ERROR | Context={context} | Error={error}")


def log_api_call(method: str, duration_ms: float):
    """
    Логировать вызов API Битрикс24
    ЗАЧЕМ: Отслеживать производительность запросов
    """
    logger.debug(f"API | Method={method} | Duration={duration_ms:.0f}ms")


def log_batch_processed(count: int, success: int, failed: int):
    """
    Логировать обработку пакета email
    ЗАЧЕМ: Видеть общую статистику обработки
    """
    logger.info(f"BATCH | Total={count} | Success={success} | Failed={failed}")
```

### 2. `bitrix24-mcp/src/utils/__init__.py`

```python
"""
Утилиты MCP сервера
ЗАЧЕМ: Экспорт вспомогательных функций
"""

from .logger import (
    logger,
    log_email_processed,
    log_error,
    log_api_call,
    log_batch_processed
)

__all__ = [
    'logger',
    'log_email_processed',
    'log_error',
    'log_api_call',
    'log_batch_processed'
]
```

---

## 🔧 Обновить EmailProcessor

Добавить логирование в `email_processor.py`:

```python
# В начале файла добавить:
from utils.logger import log_email_processed, log_error, log_batch_processed

# В методе process_new_emails, в конце:
success_count = len([r for r in results if r.get('status') == 'processed'])
failed_count = len([r for r in results if r.get('status') == 'failed'])
log_batch_processed(len(results), success_count, failed_count)

# В методе _process_single_email, после классификации:
log_email_processed(
    email_id,
    classification['category'],
    classification['priority'],
    'success'
)

# В except блоке:
log_error(f"process_email_{email_id}", str(e))
```

---

## 🧪 Проверка

```bash
cd /Users/levon/Downloads/BAZ_MAR/bitrix24-mcp
source venv/bin/activate

python -c "
import sys
sys.path.insert(0, 'src')
from utils.logger import log_email_processed, log_batch_processed

log_email_processed('123', 'orders', 'high', 'success')
log_batch_processed(10, 8, 2)
print('✅ Логирование работает')
print('📁 Проверь файл: logs/mcp_server.log')
"

# Проверить что лог создан
cat logs/mcp_server.log
```

---

## ✅ Критерии приёмки

- [ ] Файл `src/utils/logger.py` создан
- [ ] Логи пишутся в `logs/mcp_server.log`
- [ ] Логи выводятся в консоль
- [ ] Формат логов читаемый
