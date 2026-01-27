# Конфигурация сервиса обработки писем

## Файл: processing_config.yaml

Этот файл содержит все настройки сервиса автоматической обработки входящих писем.

## Параметры

### 1. Универсальные справочники (lists)

```yaml
lists:
  categories_id: 215          # ID УС с категориями писем
  history_id: 227             # ID УС с историей анализа
  iblock_type_id: "lists_socnet"  # Тип инфоблока
```

**Как изменить:**
- Если ваши справочники имеют другие ID, измените значения
- `iblock_type_id` обычно `"lists"` или `"lists_socnet"` (для списков в рабочих группах)

### 2. Настройки обработки (processing)

```yaml
processing:
  batch_size: 10              # Количество писем за один проход
  interval_seconds: 300       # Интервал между проходами (5 минут)
  max_retries: 3              # Максимум повторных попыток при ошибке
  retry_delay: 60             # Задержка перед повторной попыткой (секунды)
```

**Рекомендации:**
- `batch_size`: 10-50 для стабильной работы
- `interval_seconds`: 300-600 (5-10 минут) для регулярной обработки
- `max_retries`: 2-5 попыток при ошибках API

### 3. Фильтры писем (filters)

```yaml
filters:
  type_id: 4                  # Тип активности: 4 = Email
  direction: 2                # Направление: 2 = Входящие
  exclude_processed: true     # Исключить уже обработанные
  date_from: null             # Дата начала (YYYY-MM-DD или null)
  date_to: null               # Дата окончания (YYYY-MM-DD или null)
```

**Примеры:**
```yaml
# Обрабатывать только письма за последнюю неделю
date_from: "2025-12-03"
date_to: null

# Обрабатывать письма за конкретный период
date_from: "2025-12-01"
date_to: "2025-12-10"
```

### 4. Yandex GPT (yandex_gpt)

```yaml
yandex_gpt:
  model: "yandexgpt-lite"     # Модель: yandexgpt-lite или yandexgpt
  temperature: 0.3            # Креативность (0.0-1.0)
  max_tokens: 2000            # Максимум токенов в ответе
  timeout: 30                 # Таймаут запроса (секунды)
```

**Модели:**
- `yandexgpt-lite` - быстрая и дешевая модель (рекомендуется)
- `yandexgpt` - более мощная модель

**Temperature:**
- `0.0-0.3` - более предсказуемые ответы (рекомендуется для классификации)
- `0.4-0.7` - баланс
- `0.8-1.0` - более креативные ответы

### 5. Логирование (logging)

```yaml
logging:
  level: "INFO"               # Уровень: DEBUG, INFO, WARNING, ERROR
  log_prompts: true           # Логировать промпты в Yandex GPT
  log_responses: true         # Логировать ответы от Yandex GPT
  mask_api_keys: true         # Маскировать API ключи в логах
  log_file: "logs/processing.log"
  error_log_file: "logs/errors.log"
```

**Уровни логирования:**
- `DEBUG` - максимальная детализация (для отладки)
- `INFO` - стандартная информация (рекомендуется)
- `WARNING` - только предупреждения и ошибки
- `ERROR` - только ошибки

### 6. Режим работы (service)

```yaml
service:
  mode: "manual"              # Режим: manual, cron, continuous
  auto_start: false           # Автозапуск при старте приложения
```

**Режимы:**
- `manual` - запуск только по API запросу
- `cron` - периодический запуск по расписанию
- `continuous` - непрерывная обработка с паузами

### 7. Ограничения (limits)

```yaml
limits:
  max_attachment_size: 10485760  # Макс размер вложения (10 MB)
  max_attachments: 5          # Макс количество вложений
  max_description_length: 5000  # Макс длина описания для УС
```

### 8. Типы CRM (crm_types)

```yaml
crm_types:
  "1": "lead"                 # Лид
  "2": "deal"                 # Сделка
  "3": "contact"              # Контакт
  "4": "company"              # Компания
```

Обычно не требует изменений.

## Использование в коде

```python
from src.config import get_processing_config

# Получить конфигурацию
config = get_processing_config()

# Использовать параметры
categories_id = config.lists.categories_id
batch_size = config.processing.batch_size
model = config.yandex_gpt.model

# Перезагрузить конфигурацию
from src.config import reload_config
config = reload_config()
```

## Проверка конфигурации

Запустите тест конфигурации:

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp
source venv/bin/activate
python3 -m src.config.processing_config
```

Вы должны увидеть:
```
✅ Конфигурация загружена:
  - УС категорий: 215
  - УС истории: 227
  - Размер батча: 10
  ...
```

## Пример конфигурации для production

```yaml
lists:
  categories_id: 215
  history_id: 227
  iblock_type_id: "lists_socnet"

processing:
  batch_size: 20              # Больше писем за проход
  interval_seconds: 180       # Чаще проверки (3 минуты)
  max_retries: 5              # Больше попыток
  retry_delay: 30             # Быстрее повторы

filters:
  type_id: 4
  direction: 2
  exclude_processed: true
  date_from: null
  date_to: null

yandex_gpt:
  model: "yandexgpt"          # Более мощная модель
  temperature: 0.2            # Меньше креативности
  max_tokens: 2000
  timeout: 45                 # Больше времени

logging:
  level: "INFO"
  log_prompts: false          # Не логировать промпты (экономия места)
  log_responses: false        # Не логировать ответы
  mask_api_keys: true
  log_file: "logs/processing.log"
  error_log_file: "logs/errors.log"

service:
  mode: "cron"                # Автоматический режим
  auto_start: true            # Запуск при старте

limits:
  max_attachment_size: 20971520  # 20 MB
  max_attachments: 10
  max_description_length: 5000
```
