# Установка LibreOffice для поддержки старых форматов Office

## 📋 Зачем нужен LibreOffice

LibreOffice используется для конвертации старых форматов Microsoft Office (DOC, XLS, PPT) в PDF, из которого затем извлекается текст.

**Без LibreOffice:**
- ❌ DOC файлы не обрабатываются
- ❌ XLS файлы не обрабатываются
- ❌ PPT файлы не обрабатываются

**С LibreOffice:**
- ✅ DOC → PDF → текст
- ✅ XLS → PDF → текст
- ✅ PPT → PDF → текст

## 🔧 Установка

### Ubuntu/Debian

```bash
sudo apt-get update
sudo apt-get install -y libreoffice
```

### CentOS/RHEL

```bash
sudo yum install -y libreoffice
```

### Проверка установки

```bash
which libreoffice
# Должно вывести: /usr/bin/libreoffice

libreoffice --version
# Должно вывести версию, например: LibreOffice 7.x.x.x
```

## 🧪 Тестирование

После установки LibreOffice перезапустите сервис:

```bash
cd /home/apps/mailsort.lab/bitrix24-mcp
pm2 restart mailsort-api
```

Проверьте логи:

```bash
pm2 logs mailsort-api | grep OfficeConverter
```

Должно быть:
```
OfficeConverter инициализирован
```

Если видите:
```
OfficeConverter недоступен - старые форматы Office не будут обрабатываться
```

Значит LibreOffice не найден в системе.

## 📊 Как это работает

```
1. Письмо с DOC файлом поступает
2. EmailFetcher скачивает файл
3. OfficeConverter конвертирует DOC → PDF (через LibreOffice headless)
4. PyPDF2 извлекает текст из PDF
5. Текст записывается в PROPERTY_1959
```

## ⚙️ Конфигурация

Конвертер автоматически ищет LibreOffice в следующих путях:
- `/usr/bin/libreoffice`
- `/usr/bin/soffice`
- `/snap/bin/libreoffice`
- `/opt/libreoffice/program/soffice`

Если LibreOffice установлен в другом месте, он будет найден через `which libreoffice`.

## 🚨 Troubleshooting

### LibreOffice не найден после установки

```bash
# Проверьте путь
ls -la /usr/bin/libreoffice
ls -la /usr/bin/soffice

# Проверьте права
sudo chmod +x /usr/bin/libreoffice
```

### Ошибка конвертации

Проверьте логи:
```bash
pm2 logs mailsort-api --err
```

Типичные проблемы:
- Недостаточно прав для создания временных файлов
- Таймаут конвертации (файл слишком большой)
- Поврежденный исходный файл

### Таймаут конвертации

По умолчанию таймаут 30 секунд. Для больших файлов может потребоваться увеличение в `src/services/office_converter.py`:

```python
timeout=60  # Увеличить до 60 секунд
```

## 💰 Производительность

**Скорость конвертации:**
- DOC (1-2 страницы): ~2-3 секунды
- XLS (небольшая таблица): ~2-4 секунды
- PPT (10 слайдов): ~5-10 секунд

**Ресурсы:**
- CPU: средняя нагрузка во время конвертации
- RAM: ~100-200 MB на процесс
- Disk: временные файлы удаляются автоматически

## 🔒 Безопасность

- Конвертация происходит в изолированной временной директории
- Временные файлы автоматически удаляются после обработки
- LibreOffice запускается в headless режиме (без GUI)
- Нет доступа к сети во время конвертации
