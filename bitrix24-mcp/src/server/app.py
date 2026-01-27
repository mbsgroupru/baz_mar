"""
FastAPI приложение для обработки email из Битрикс24
ЗАЧЕМ: Веб-сервер для приема webhook и предоставления API
Затрагивает: Все компоненты системы
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from src.server.config import settings
from src.server.routes import webhook, api
from src.utils.logger import logger

# Создать FastAPI приложение
# ЗАЧЕМ: Инициализировать веб-сервер с настройками
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Автоматическая классификация email из Битрикс24 с помощью ИИ",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Настроить CORS
# ЗАЧЕМ: Разрешить кросс-доменные запросы
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключить роутеры
# ЗАЧЕМ: Зарегистрировать все endpoints
app.include_router(webhook.router)
app.include_router(api.router)


@app.on_event("startup")
async def startup_event():
    """
    Событие запуска приложения
    ЗАЧЕМ: Инициализация при старте сервера
    """
    logger.info("="*60)
    logger.info(f"🚀 Запуск {settings.app_name} v{settings.app_version}")
    logger.info("="*60)
    logger.info(f"🌐 Host: {settings.host}:{settings.port}")
    logger.info(f"🔧 Debug: {settings.debug}")
    logger.info(f"🤖 AI Agent: {'Real' if settings.use_real_ai else 'Mock'}")
    logger.info(f"⚙️  Auto-process: {settings.auto_process_emails}")
    logger.info(f"📊 Confidence threshold: {settings.confidence_threshold}")
    logger.info("="*60)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Событие остановки приложения
    ЗАЧЕМ: Корректное завершение работы
    """
    logger.info("="*60)
    logger.info("🛑 Остановка сервера")
    logger.info("="*60)


@app.get("/")
async def root():
    """
    Корневой endpoint
    ЗАЧЕМ: Базовая информация о сервере
    """
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Глобальный обработчик ошибок
    ЗАЧЕМ: Логировать и возвращать понятные ошибки
    """
    logger.error(f"❌ Необработанная ошибка: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc) if settings.debug else "Внутренняя ошибка сервера"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    # Запустить сервер
    # ЗАЧЕМ: Точка входа для запуска через python
    uvicorn.run(
        "src.server.app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )
