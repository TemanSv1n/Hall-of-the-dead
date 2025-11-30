#!/usr/bin/env python3
import http.server
import socketserver
import os
import json
import socket
import threading
import time

# Файл конфигурации
CONFIG_FILE = "config.json"
DEFAULT_PORT = 8000


def get_local_ips():
    """Возвращает список локальных IPv4-адресов (кроме 127.0.0.1)"""
    ips = []
    try:
        hostname = socket.gethostname()
        # Получаем все IP-адреса машины
        host_info = socket.getaddrinfo(hostname, None, socket.AF_INET, socket.SOCK_STREAM)
        for addr in host_info:
            ip = addr[4][0]
            if ip != "127.0.0.1" and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips


def load_config():
    """Загружает порт из config.json или создаёт файл с портом по умолчанию"""
    if not os.path.exists(CONFIG_FILE):
        config = {"port": DEFAULT_PORT}
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        print(f"Создан файл конфигурации: {CONFIG_FILE} (порт по умолчанию: {DEFAULT_PORT})")
        return DEFAULT_PORT
    else:
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
            port = config.get("port", DEFAULT_PORT)
            if not isinstance(port, int) or not (1024 <= port <= 65535):
                raise ValueError("Порт должен быть целым числом от 1024 до 65535")
            print(f"Порт загружен из {CONFIG_FILE}: {port}")
            return port
        except Exception as e:
            print(f"Ошибка чтения {CONFIG_FILE}: {e}. Используется порт по умолчанию: {DEFAULT_PORT}")
            return DEFAULT_PORT


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=".", **kwargs)


def start_server(port):
    # Запускаем на 0.0.0.0 — доступен извне
    with socketserver.TCPServer(("0.0.0.0", port), Handler) as httpd:
        print(f"\n🌐 Сервер запущен и доступен по:")
        print(f"   → http://localhost:{port}")
        print(f"   → http://127.0.0.1:{port}")

        local_ips = get_local_ips()
        if local_ips:
            for ip in local_ips:
                print(f"   → http://{ip}:{port}")
        else:
            print("   → (другие устройства в сети: http://<ваш_IP>:<порт>)")

        print(f"\n📁 Раздача файлов из: {os.path.abspath('.')}")
        print("Нажмите Ctrl+C для остановки сервера.\n")
        httpd.serve_forever()


if __name__ == "__main__":
    PORT = load_config()

    # Запускаем сервер в основном потоке (без веб-браузера — т.к. доступ извне)
    try:
        start_server(PORT)
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"❌ Ошибка: порт {PORT} уже занят. Измените порт в файле {CONFIG_FILE}")
        else:
            print(f"❌ Ошибка запуска сервера: {e}")
    except KeyboardInterrupt:
        print("\n\n🛑 Сервер остановлен.")