# Proxy Checker CLI

Минимальная CLI-утилита на Python для проверки прокси-серверов различных типов (HTTP/S, SOCKS, VLESS, Trojan, Shadowsocks и др.).

## Возможности
- чтение списка прокси из файла `proxies.txt` (одна ссылка/URI в строке);
- парсинг популярных форматов (HTTP/S, SOCKS4/5, VLESS, Trojan, Shadowsocks (SS), VMess, Hysteria2 (HY2));
- попытка выполнения HTTP-запроса к `http://cp.cloudflare.com/` через каждый поддерживаемый прокси;
- одно подключение на прокси (без повторных попыток);
- сохранение результатов проверки в SQLite-базу `proxies.db` с полями `protocol`, `address`, `uri`, `status`, `latency_ms`, `checked_at`;
- наглядный прогресс и итоговая статистика в консоли;
- параллельная проверка для ускорения.

## Требования
- Python 3.10+
- Внешние зависимости описаны в `requirements.txt`

## Установка зависимостей
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Файл `proxies.txt`
- расположен в корне проекта рядом с `check.py`;
- каждая строка — один URI прокси;
- пустые строки и строки, начинающиеся с `#`, игнорируются;
- пример структуры можно посмотреть в `proxies.txt.example`.

Примеры содержимого:
```
http://127.0.0.1:8080
socks5://user:pass@example.com:1080
trojan://password@host.com:443?security=tls#MyTrojan
vless://uuid-1234@server.com:2053?encryption=none&sni=example.com#Demo
ss://YWVzLTI1Ni1nY206cGFzc0BleGFtcGxlLmNvbTo4Mzg4#Shadow
vmess://eyJhZGQiOiJleGFtcGxlLmNvbSIsInBvcnQiOjIwNTN9#VMess
hy2://password@example.com:443#HY2
hysteria2://password@example.com:443#Hysteria2
```

## Запуск
```bash
python check.py
```
Утилита автоматически:
1. ищет `proxies.txt` в текущей директории;
2. создаёт (или обновляет) базу `proxies.db` с таблицей `proxies`;
3. проверяет каждую строку и выводит ход выполнения (например, `Проверено 5/20`);
4. в конце показывает статистику (всего проверено, активных, неактивных).

## Структура таблицы `proxies`
```sql
CREATE TABLE proxies (
    id INTEGER PRIMARY KEY,
    protocol TEXT,
    address TEXT,
    uri TEXT,
    status TEXT,
    latency_ms FLOAT,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Поддерживаемые протоколы

| Протокол | Тип проверки | Примечания |
|----------|-------------|-----------|
| HTTP/HTTPS | HTTP запрос к `http://cp.cloudflare.com/` | Используется библиотека requests |
| SOCKS4/4a/5/5h | HTTP запрос к `http://cp.cloudflare.com/` | Используется библиотека requests |
| VLESS | TCP подключение | Проверка доступности по TCP |
| Trojan | TCP подключение | Проверка доступности по TCP |
| Shadowsocks (SS) | TCP подключение | Поддержка Base64 и plain форматов |
| VMess | TCP подключение | Парсинг JSON конфигурации (Base64 или plain) |
| Hysteria2 (HY2) | TCP подключение | Поддержка параметров обфускации |

## Примечания
- Для HTTP/HTTPS/SOCKS прокси утилита выполняет реальный HTTP-запрос к Cloudflare endpoint (`http://cp.cloudflare.com/`).
- Для VLESS/Trojan/Shadowsocks/VMess/HY2 выполняется попытка TCP-подключения к указанному хосту и порту.
- Результаты проверок можно анализировать напрямую из SQLite-файла любым менеджером БД.
