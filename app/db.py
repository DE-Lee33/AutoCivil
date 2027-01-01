import os
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or os.getenv("DB_PATH", "data/civ.db"))
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    _migrate(conn)
    return conn


def _migrate(conn: sqlite3.Connection) -> None:
    """CREATE TABLE IF NOT EXISTS는 기존 테이블에 컬럼을 더하지 않는다."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(city)")}
    if "started_at" not in columns:
        with conn:
            conn.execute("ALTER TABLE city ADD COLUMN started_at INTEGER")
