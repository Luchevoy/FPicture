#!/usr/bin/env python3
"""CLI-утилита для проверки прокси-серверов."""

from __future__ import annotations

import base64
import binascii
import concurrent.futures
import json
import os
import socket
import sqlite3
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Optional
from urllib.parse import parse_qs, quote, unquote, urlparse

try:
    import requests
except ImportError:  # pragma: no cover - зависит от окружения
    sys.stderr.write(
        "Библиотека 'requests' не найдена. Установите зависимости командой:\n"
        "    pip install -r requirements.txt\n"
    )
    sys.exit(1)

TEST_URL = "http://cp.cloudflare.com/"
TIMEOUT_SECONDS = 10
PROXIES_FILE = Path("proxies.txt")
DATABASE_FILE = Path("proxies.db")
STATUS_ACTIVE = "активен"
STATUS_INACTIVE = "неактивен"
SUPPORTED_REQUEST_SCHEMES = {
    "http",
    "https",
    "socks4",
    "socks4a",
    "socks5",
    "socks5h",
}


@dataclass
class ProxyRecord:
    """Описывает прокси, полученный из URI."""

    protocol: str
    hostname: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    params: Dict[str, str] = field(default_factory=dict)
    uri: str = ""

    @property
    def address(self) -> str:
        return f"{self.hostname}:{self.port}"

    def build_requests_url(self) -> str:
        """Формирует URL для requests (подходит только для поддерживаемых схем)."""
        if self.protocol not in SUPPORTED_REQUEST_SCHEMES:
            raise ValueError("Протокол не поддерживается библиотекой requests")

        credentials = ""
        if self.username or self.password:
            user = quote(self.username or "", safe="")
            pwd = quote(self.password or "", safe="")
            credentials = f"{user}:{pwd}@"

        return f"{self.protocol}://{credentials}{self.address}"

    def requests_mapping(self) -> Dict[str, str]:
        url = self.build_requests_url()
        return {"http": url, "https": url}


class ProxyParser:
    """Отвечает за разбор URI различных типов прокси."""

    DEFAULT_PORTS = {
        "http": 80,
        "https": 443,
        "socks4": 1080,
        "socks4a": 1080,
        "socks5": 1080,
        "socks5h": 1080,
        "vless": 443,
        "trojan": 443,
        "vmess": 443,
        "shadowsocks": 8388,
        "ss": 8388,
        "hy2": 443,
        "hysteria2": 443,
    }

    def parse(self, raw_uri: str) -> ProxyRecord:
        value = raw_uri.strip()
        if not value:
            raise ValueError("Пустая строка")

        parsed = urlparse(value)
        scheme = (parsed.scheme or "").lower()
        if not scheme:
            raise ValueError("Не указан протокол")

        if scheme == "ss":
            return self._parse_shadowsocks(value)

        if scheme == "vmess":
            return self._parse_vmess(value)

        if scheme in ("hy2", "hysteria2"):
            return self._parse_hysteria2(value)

        if scheme not in self.DEFAULT_PORTS:
            raise ValueError(f"Неподдерживаемый протокол: {scheme}")

        host = parsed.hostname
        if not host:
            raise ValueError("Не указан адрес сервера")

        port = parsed.port or self.DEFAULT_PORTS[scheme]
        params = self._extract_params(parsed.query)

        return ProxyRecord(
            protocol=scheme,
            hostname=host,
            port=port,
            username=unquote(parsed.username) if parsed.username else None,
            password=unquote(parsed.password) if parsed.password else None,
            params=params,
            uri=value,
        )

    def _extract_params(self, query: str) -> Dict[str, str]:
        if not query:
            return {}
        return {key: values[0] for key, values in parse_qs(query).items() if values}

    def _parse_shadowsocks(self, uri: str) -> ProxyRecord:
        body = uri[5:]  # remove "ss://"
        fragmentless, *_ = (body.split("#", 1) + [""])
        queryless, query = (fragmentless.split("?", 1) + [""])[:2]
        params = self._extract_params(query)

        payload = queryless
        if "@" not in payload:
            payload = self._decode_base64(payload)
        else:
            payload = unquote(payload)

        if "@" not in payload:
            raise ValueError("Некорректный Shadowsocks URI")

        credentials_raw, server_raw = payload.split("@", 1)
        if ":" not in credentials_raw:
            raise ValueError("Не удаётся определить метод и пароль Shadowsocks")
        if ":" not in server_raw:
            raise ValueError("Не удаётся определить адрес Shadowsocks")

        method, password = credentials_raw.split(":", 1)
        host, port_str = server_raw.rsplit(":", 1)

        try:
            port = int(port_str)
        except ValueError as exc:  # pragma: no cover - зависит от ввода
            raise ValueError("Некорректный порт Shadowsocks") from exc

        return ProxyRecord(
            protocol="shadowsocks",
            hostname=host,
            port=port,
            username=method,
            password=password,
            params=params,
            uri=uri,
        )

    def _decode_base64(self, value: str) -> str:
        payload = value.strip()
        padding = -len(payload) % 4
        if padding:
            payload += "=" * padding
        try:
            decoded = base64.urlsafe_b64decode(payload.encode("utf-8"))
            return decoded.decode("utf-8")
        except (binascii.Error, UnicodeDecodeError) as exc:
            raise ValueError("Не удалось декодировать Base64 строку") from exc

    def _parse_vmess(self, uri: str) -> ProxyRecord:
        """Parse VMess URI format: vmess://base64(config) or vmess://json-config"""
        try:
            body = uri[8:]  # remove "vmess://"
            fragmentless, *_ = (body.split("#", 1) + [""])

            try:
                config_str = self._decode_base64(fragmentless)
            except ValueError:
                config_str = fragmentless

            try:
                config = json.loads(config_str)
            except json.JSONDecodeError as exc:
                raise ValueError("Не удалось парсить VMess конфиг JSON") from exc

            host = config.get("add") or config.get("server")
            port = config.get("port", 443)
            password = config.get("id")  # UUID
            alias = config.get("ps", "")

            if not host:
                raise ValueError("Не указан адрес сервера в VMess конфиге")

            try:
                port = int(port)
            except (ValueError, TypeError) as exc:
                raise ValueError("Некорректный порт VMess") from exc

            return ProxyRecord(
                protocol="vmess",
                hostname=host,
                port=port,
                username=alias or None,
                password=password,
                params={"type": config.get("net", "tcp"), "tls": config.get("tls", "")},
                uri=uri,
            )
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Ошибка парсинга VMess: {exc}") from exc

    def _parse_hysteria2(self, uri: str) -> ProxyRecord:
        """Parse Hysteria2/HY2 URI format: hy2://password@host:port?params or hysteria2://..."""
        try:
            parsed = urlparse(uri)
            scheme = parsed.scheme

            password = parsed.username or parsed.path.split("@")[0] if "@" in parsed.path else ""
            host = parsed.hostname
            port = parsed.port or self.DEFAULT_PORTS.get(scheme, 443)

            if not host:
                raise ValueError("Не указан адрес сервера HY2")

            params = self._extract_params(parsed.query)

            return ProxyRecord(
                protocol=scheme,
                hostname=host,
                port=port,
                username=None,
                password=password if password else None,
                params=params,
                uri=uri,
            )
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError(f"Ошибка парсинга HY2: {exc}") from exc


@dataclass
class ProxyResult:
    proxy: ProxyRecord
    is_active: bool
    latency_ms: Optional[float]
    error: Optional[str] = None

    @property
    def status_label(self) -> str:
        return STATUS_ACTIVE if self.is_active else STATUS_INACTIVE


class ProxyTester:
    """Проверяет доступность прокси."""

    def __init__(self, test_url: str = TEST_URL, timeout: int = TIMEOUT_SECONDS) -> None:
        self.test_url = test_url
        self.timeout = timeout
        self._session = requests.Session()

    def test(self, proxy: ProxyRecord) -> ProxyResult:
        if proxy.protocol in SUPPORTED_REQUEST_SCHEMES:
            return self._test_via_requests(proxy)

        if proxy.protocol in {"vless", "trojan", "shadowsocks", "vmess", "hy2", "hysteria2"}:
            return self._probe_tcp(proxy)

        return ProxyResult(proxy=proxy, is_active=False, latency_ms=None, error="Неизвестный протокол")

    def _test_via_requests(self, proxy: ProxyRecord) -> ProxyResult:
        proxies = proxy.requests_mapping()
        start = time.perf_counter()
        try:
            response = self._session.get(
                self.test_url,
                timeout=self.timeout,
                proxies=proxies,
                allow_redirects=False,
            )
            latency = (time.perf_counter() - start) * 1000
            if 200 <= response.status_code < 400:
                return ProxyResult(proxy=proxy, is_active=True, latency_ms=latency)
            return ProxyResult(
                proxy=proxy,
                is_active=False,
                latency_ms=latency,
                error=f"HTTP {response.status_code}",
            )
        except requests.RequestException as exc:
            return ProxyResult(proxy=proxy, is_active=False, latency_ms=None, error=str(exc))

    def _probe_tcp(self, proxy: ProxyRecord) -> ProxyResult:
        start = time.perf_counter()
        try:
            with socket.create_connection((proxy.hostname, proxy.port), timeout=self.timeout):
                latency = (time.perf_counter() - start) * 1000
                return ProxyResult(proxy=proxy, is_active=True, latency_ms=latency)
        except OSError as exc:
            return ProxyResult(proxy=proxy, is_active=False, latency_ms=None, error=str(exc))


class ProxyDatabase:
    """Инкапсулирует работу с SQLite."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS proxies (
                    id INTEGER PRIMARY KEY,
                    protocol TEXT,
                    address TEXT,
                    uri TEXT,
                    status TEXT,
                    latency_ms FLOAT,
                    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def save_result(self, result: ProxyResult) -> None:
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                """
                INSERT INTO proxies (protocol, address, uri, status, latency_ms)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    result.proxy.protocol,
                    result.proxy.address,
                    result.proxy.uri,
                    result.status_label,
                    result.latency_ms,
                ),
            )

    def save_parse_error(self, raw_uri: str, message: str) -> None:
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                """
                INSERT INTO proxies (protocol, address, uri, status, latency_ms)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("unknown", "", f"{raw_uri} | {message}", STATUS_INACTIVE, None),
            )


def read_proxy_lines(path: Path) -> Iterable[str]:
    with path.open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            yield line


@dataclass
class Stats:
    total: int
    active: int = 0
    inactive: int = 0

    def record(self, is_active: bool) -> None:
        if is_active:
            self.active += 1
        else:
            self.inactive += 1


def print_progress(done: int, total: int, result: Optional[ProxyResult], prefix: str = "") -> None:
    if result is None:
        print(f"Проверено {done}/{total}: {prefix}")
        return

    latency = f"{result.latency_ms:.0f} мс" if result.latency_ms is not None else "-"
    error_info = f" ({result.error})" if result.error else ""
    icon = "✓" if result.is_active else "✗"
    print(
        f"Проверено {done}/{total}: [{result.proxy.protocol}] {result.proxy.address} "
        f"{icon} {result.status_label} — латентность {latency}{error_info}"
    )


def summarize(stats: Stats) -> None:
    print("\n" + "=" * 60)
    print("Итоги проверки")
    print("=" * 60)
    print(f"Всего записей: {stats.total}")
    print(f"Активных: {stats.active}")
    print(f"Неактивных: {stats.inactive}")
    print(f"Результаты сохранены в: {DATABASE_FILE.resolve()}")
    print("=" * 60)


def main() -> None:
    if not PROXIES_FILE.exists():
        print("Файл proxies.txt не найден в текущей директории.")
        sys.exit(1)

    proxy_lines = list(read_proxy_lines(PROXIES_FILE))
    total = len(proxy_lines)

    if total == 0:
        print("Файл proxies.txt пуст — нечего проверять.")
        sys.exit(0)

    print("=" * 60)
    print("CLI утилита проверки прокси")
    print("=" * 60)
    print(f"Будет обработано {total} прокси из {PROXIES_FILE.name}\n")

    parser = ProxyParser()
    tester = ProxyTester()
    database = ProxyDatabase(DATABASE_FILE)
    stats = Stats(total=total)
    processed = 0
    valid_records: list[ProxyRecord] = []

    for raw_uri in proxy_lines:
        try:
            record = parser.parse(raw_uri)
            valid_records.append(record)
        except ValueError as exc:
            processed += 1
            stats.record(False)
            database.save_parse_error(raw_uri, str(exc))
            print_progress(processed, total, None, prefix=f"{raw_uri} — ошибка парсинга ({exc})")

    if not valid_records:
        summarize(stats)
        return

    max_workers = min(32, len(valid_records), max(1, (os.cpu_count() or 1) * 4))
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_proxy = {executor.submit(tester.test, proxy): proxy for proxy in valid_records}
        for future in concurrent.futures.as_completed(future_to_proxy):
            proxy = future_to_proxy[future]
            try:
                result = future.result()
            except Exception as exc:  # pragma: no cover - зависит от сети
                result = ProxyResult(proxy=proxy, is_active=False, latency_ms=None, error=str(exc))

            processed += 1
            stats.record(result.is_active)
            database.save_result(result)
            print_progress(processed, total, result)

    summarize(stats)


if __name__ == "__main__":
    main()
