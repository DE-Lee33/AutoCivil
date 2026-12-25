import os
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or os.getenv("DB_PATH", "data/civ.db"))
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    return conn
