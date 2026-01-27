#!/bin/bash

# Скрипт управления сервером через PM2
# ЗАЧЕМ: Удобные команды для запуска, остановки, перезапуска сервера

set -e

APP_NAME="mailsort-api"
PROJECT_DIR="/home/apps/mailsort.lab/bitrix24-mcp"

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Функция вывода с цветом
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Проверка что PM2 установлен
check_pm2() {
    if ! command -v pm2 &> /dev/null; then
        print_error "PM2 не установлен. Установите: npm install -g pm2"
        exit 1
    fi
}

# Функции управления
start_server() {
    print_info "Запуск сервера..."
    cd "$PROJECT_DIR"
    pm2 start ecosystem.config.js
    print_info "Сервер запущен!"
    pm2 status "$APP_NAME"
}

stop_server() {
    print_info "Остановка сервера..."
    pm2 stop "$APP_NAME"
    print_info "Сервер остановлен!"
}

restart_server() {
    print_info "Перезапуск сервера..."
    pm2 restart "$APP_NAME"
    print_info "Сервер перезапущен!"
    pm2 status "$APP_NAME"
}

status_server() {
    pm2 status "$APP_NAME"
}

logs_server() {
    print_info "Логи сервера (Ctrl+C для выхода)..."
    pm2 logs "$APP_NAME"
}

logs_tail() {
    pm2 logs "$APP_NAME" --lines 50 --nostream
}

monitor_server() {
    print_info "Мониторинг сервера (Ctrl+C для выхода)..."
    pm2 monit
}

info_server() {
    pm2 show "$APP_NAME"
}

delete_server() {
    print_warn "Удаление сервера из PM2..."
    read -p "Вы уверены? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        pm2 delete "$APP_NAME"
        print_info "Сервер удален из PM2"
    else
        print_info "Отменено"
    fi
}

# Главное меню
show_usage() {
    echo "Использование: $0 {start|stop|restart|status|logs|tail|monitor|info|delete}"
    echo ""
    echo "Команды:"
    echo "  start    - Запустить сервер"
    echo "  stop     - Остановить сервер"
    echo "  restart  - Перезапустить сервер"
    echo "  status   - Показать статус"
    echo "  logs     - Показать логи в реальном времени"
    echo "  tail     - Показать последние 50 строк логов"
    echo "  monitor  - Мониторинг ресурсов"
    echo "  info     - Детальная информация"
    echo "  delete   - Удалить из PM2"
}

# Проверка PM2
check_pm2

# Обработка команд
case "$1" in
    start)
        start_server
        ;;
    stop)
        stop_server
        ;;
    restart)
        restart_server
        ;;
    status)
        status_server
        ;;
    logs)
        logs_server
        ;;
    tail)
        logs_tail
        ;;
    monitor)
        monitor_server
        ;;
    info)
        info_server
        ;;
    delete)
        delete_server
        ;;
    *)
        show_usage
        exit 1
        ;;
esac

exit 0
