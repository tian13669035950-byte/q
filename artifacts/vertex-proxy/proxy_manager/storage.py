import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

PROJ_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJ_ROOT / "config" / "vertex_proxy.db"
DB_PATH = Path(os.environ.get("CONFIG_DB_PATH", str(DEFAULT_DB_PATH))).expanduser()
_initialized = False


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    global _initialized
    with _connect() as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS subscription_urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL UNIQUE,
                position INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS node_configurations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                position INTEGER NOT NULL DEFAULT 0,
                node_key TEXT,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS app_state (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
    _initialized = True


def ensure_db() -> None:
    if not _initialized:
        init_db()


def _load_json_file(path: Path | str, fallback: Any) -> Any:
    json_path = Path(path)
    try:
        if json_path.exists():
            return json.loads(json_path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return fallback


def _get_state(key: str, fallback: Any) -> Any:
    ensure_db()
    with _connect() as conn:
        row = conn.execute("SELECT value FROM app_state WHERE key = ?", (key,)).fetchone()
        if row:
            try:
                return json.loads(row["value"])
            except Exception:
                return fallback
    return fallback


def _set_state(key: str, value: Any) -> None:
    ensure_db()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO app_state(key, value, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
            """,
            (key, json.dumps(value, ensure_ascii=False), _now()),
        )


def get_subscription_urls(default_urls: list[str]) -> list[str]:
    ensure_db()
    with _connect() as conn:
        count = conn.execute("SELECT COUNT(*) AS c FROM subscription_urls").fetchone()["c"]
        if count == 0:
            now = _now()
            for index, url in enumerate(default_urls):
                conn.execute(
                    "INSERT OR IGNORE INTO subscription_urls(url, position, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (url, index, now, now),
                )
        rows = conn.execute("SELECT url FROM subscription_urls ORDER BY position ASC, id ASC").fetchall()
    return [row["url"] for row in rows]


def save_subscription_urls(urls: list[str]) -> None:
    ensure_db()
    unique_urls = list(dict.fromkeys(url for url in urls if isinstance(url, str) and url.strip()))
    with _connect() as conn:
        conn.execute("DELETE FROM subscription_urls")
        now = _now()
        for index, url in enumerate(unique_urls):
            conn.execute(
                "INSERT INTO subscription_urls(url, position, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (url, index, now, now),
            )


def get_cached_nodes(file_fallback: Path | str | None = None) -> list[dict[str, Any]]:
    ensure_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT payload FROM node_configurations WHERE source = 'subscription' ORDER BY position ASC, id ASC"
        ).fetchall()
    nodes: list[dict[str, Any]] = []
    for row in rows:
        try:
            payload = json.loads(row["payload"])
            if isinstance(payload, dict):
                nodes.append(payload)
        except Exception:
            continue
    if nodes:
        return nodes
    if file_fallback:
        data = _load_json_file(file_fallback, [])
        if isinstance(data, list):
            save_cached_nodes(data)
            return data
    return []


def save_cached_nodes(nodes: list[dict[str, Any]]) -> None:
    ensure_db()
    safe_nodes = [{k: v for k, v in node.items() if k != "raw"} for node in nodes if isinstance(node, dict)]
    with _connect() as conn:
        conn.execute("DELETE FROM node_configurations WHERE source = 'subscription'")
        now = _now()
        for index, node in enumerate(safe_nodes):
            node_key = str(node.get("server") or node.get("address") or node.get("name") or index)
            conn.execute(
                """
                INSERT INTO node_configurations(source, position, node_key, payload, created_at, updated_at)
                VALUES ('subscription', ?, ?, ?, ?, ?)
                """,
                (index, node_key, json.dumps(node, ensure_ascii=False), now, now),
            )


def get_active_node(file_fallback: Path | str | None = None) -> dict[str, Any] | None:
    value = _get_state("active_node", None)
    if isinstance(value, dict):
        return value
    if file_fallback:
        data = _load_json_file(file_fallback, None)
        if isinstance(data, dict):
            save_active_node(data)
            return data
    return None


def save_active_node(record: dict[str, Any]) -> None:
    _set_state("active_node", record)


def get_custom_nodes(file_fallback: Path | str | None = None) -> list[dict[str, Any]]:
    value = _get_state("custom_nodes", None)
    if isinstance(value, list):
        return value
    if file_fallback:
        data = _load_json_file(file_fallback, [])
        if isinstance(data, list):
            save_custom_nodes(data)
            return data
    return []


def save_custom_nodes(nodes: list[dict[str, Any]]) -> None:
    _set_state("custom_nodes", nodes)


def get_settings(default_settings: dict[str, Any], file_fallback: Path | str | None = None) -> dict[str, Any]:
    value = _get_state("settings", None)
    if isinstance(value, dict):
        return value
    if file_fallback:
        data = _load_json_file(file_fallback, None)
        if isinstance(data, dict):
            save_settings(data)
            return data
    return default_settings


def save_settings(settings: dict[str, Any]) -> None:
    _set_state("settings", settings)


def describe_database() -> dict[str, Any]:
    ensure_db()
    with _connect() as conn:
        sub_count = conn.execute("SELECT COUNT(*) AS c FROM subscription_urls").fetchone()["c"]
        node_count = conn.execute("SELECT COUNT(*) AS c FROM node_configurations").fetchone()["c"]
        state_count = conn.execute("SELECT COUNT(*) AS c FROM app_state").fetchone()["c"]
    return {
        "path": str(DB_PATH),
        "subscription_urls": sub_count,
        "node_configurations": node_count,
        "state_records": state_count,
    }
