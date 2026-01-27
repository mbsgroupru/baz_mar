# Документация по REST API Битрикс24

## 📋 Основная информация

**Репозиторий:** [bitrix-tools/b24-rest-docs](https://github.com/bitrix-tools/b24-rest-docs)

**Описание:** Полная документация по REST API Битрикс24, разработке приложений и интеграций

## 🚀 Что такое Битрикс24

Битрикс24 — это онлайн-сервис, в котором собраны все нужные инструменты для работы компании и управления бизнесом. Перенесите в единое пространство и автоматизируйте все рабочие коммуникации, продажи, проекты и бизнес-процессы.

## 🔌 REST API Битрикс24

REST API Битрикс24 - публичный API для создания интеграций, автоматизаций рабочих процессов и кастомизации пользовательских сценариев Битрикс24.

## 📚 Ключевые разделы документации

### Для работы с email делами (Activities):
- **crm.activity.list** - Получение списка дел
- **crm.activity.add** - Добавление нового дела
- **crm.activity.update** - Обновление дела
- **crm.activity.delete** - Удаление дела

### Для работы с вложениями:
- **disk.file.list** - Получение списка файлов
- **disk.file.get** - Получение файла
- **disk.file.upload** - Загрузка файла

### Для работы с CRM:
- **crm.contact.list** - Получение контактов
- **crm.deal.list** - Получение сделок
- **crm.lead.list** - Получение лидов

## 🔗 Полезные ссылки

### Официальная документация:
- [Основная документация API](https://apidocs.bitrix24.ru/)
- [GitHub репозиторий](https://github.com/bitrix-tools/b24-rest-docs)
- [REST API методы](https://apidocs.bitrix24.ru/api-reference/)

### Для MCP интеграции:
- [Activities - Дела](https://apidocs.bitrix24.ru/api-reference/crm/timeline/activities/)
- [Disk - Файлы](https://apidocs.bitrix24.ru/api-reference/disk/)
- [CRM - Клиенты и сделки](https://apidocs.bitrix24.ru/api-reference/crm/)

## 💡 Примеры использования для нашего проекта

### Получение email дел:
```bash
GET /rest/crm.activity.list?filter[TYPE_ID]=4&select[0]=*&select[1]=COMMUNICATIONS&select[2]=FILES
```

### Поиск по email:
```bash
GET /rest/crm.activity.list?filter[TYPE_ID]=4&filter[SUBJECT]=заказ&filter[DESCRIPTION]=поставка
```

### Получение вложений:
```bash
GET /rest/disk.file.list?filter[ENTITY_TYPE]=crm_activity&filter[ENTITY_ID]=12345
```

## 📖 Для контрибьюторов

Репозиторий открыт для контрибьюторов. Если у вас есть улучшения или дополнения к документации, вы можете создать pull request.

## ⭐ Ресурсы

- [Официальный сайт Битрикс24](https://www.bitrix24.ru/)
- [Маркетплейс приложений](https://marketplace.bitrix24.ru/)
- [Сообщество разработчиков](https://dev.1c-bitrix.ru/community/webdev/)

---

**Примечание:** Эта документация всегда должна быть под рукой при разработке MCP интеграции с Битрикс24.
