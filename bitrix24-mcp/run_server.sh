#!/bin/bash
# Скрипт запуска FastAPI сервера
# ЗАЧЕМ: Удобный запуск с правильными параметрами

echo "🚀 Запуск FastAPI сервера..."
echo "================================"

# Активировать venv если есть
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment активирован"
fi

# Проверить .env
if [ ! -f ".env" ]; then
    echo "⚠️  Файл .env не найден!"
    echo "💡 Создайте .env на основе .env.example"
    exit 1
fi

# Запустить сервер
echo ""
echo "🌐 Сервер будет доступен на:"
echo "   http://localhost:8000"
echo "   http://localhost:8000/docs (Swagger UI)"
echo ""
echo "Для остановки: Ctrl+C"
echo "================================"
echo ""

# Запуск через uvicorn
uvicorn src.server.app:app --host 0.0.0.0 --port 8000 --reload
