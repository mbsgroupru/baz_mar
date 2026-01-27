/**
 * PM2 конфигурация для Bitrix24 Email Classifier
 * ЗАЧЕМ: Управление процессом FastAPI сервера через PM2
 * Затрагивает: Запуск, мониторинг, автозапуск сервера
 */

module.exports = {
  apps: [{
    name: 'mailsort-api',
    script: 'venv/bin/uvicorn',
    args: 'src.server.app:app --host 127.0.0.1 --port 8000 --log-level info',
    cwd: '/home/apps/mailsort.lab/bitrix24-mcp',
    
    // Интерпретатор
    interpreter: 'none',
    
    // Автозапуск при падении
    autorestart: true,
    watch: false,
    max_memory_restart: '500M',
    
    // Количество экземпляров (для Python лучше 1)
    instances: 1,
    exec_mode: 'fork',
    
    // Переменные окружения
    env: {
      NODE_ENV: 'production',
      PYTHONUNBUFFERED: '1'
    },
    
    // Логи
    error_file: '/var/log/mailsort/pm2-error.log',
    out_file: '/var/log/mailsort/pm2-out.log',
    log_file: '/var/log/mailsort/pm2-combined.log',
    time: true,
    
    // Задержка перед перезапуском
    restart_delay: 3000,
    
    // Максимум перезапусков за 1 минуту
    max_restarts: 10,
    min_uptime: '10s'
  }]
};
