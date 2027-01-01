import sqlite3

from app.db import SCHEMA, connect
from app.engine.scheduler import catch_up, ensure_city

CITY = "CITY-0001"


def make():
    conn = connect(":memory:")
    ensure_city(conn, CITY, 1, "autonomous", now=1000)
    return conn


def day(conn):
    return conn.execute("SELECT day FROM city").fetchone()[0]


def test_one_day_per_hour():
    conn = make()
    assert catch_up(conn, CITY, now=1000 + 3599) == 0
    assert catch_up(conn, CITY, now=1000 + 3600) == 1
    assert day(conn) == 1


def test_catch_up_missed_days_once():
    conn = make()
    assert catch_up(conn, CITY, now=1000 + 5 * 3600) == 5
    assert catch_up(conn, CITY, now=1000 + 5 * 3600) == 0
    assert day(conn) == 5


def test_restart_keeps_city_and_start_time():
    conn = make()
    before = list(conn.iterdump())
    ensure_city(conn, CITY, 1, "autonomous", now=999999)
    assert list(conn.iterdump()) == before


def test_old_database_gets_start_time(tmp_path):
    path = str(tmp_path / "old.db")
    old = sqlite3.connect(path)
    old.executescript("".join(
        line for line in SCHEMA.read_text(encoding="utf-8").splitlines(True)
        if not line.strip().startswith("started_at")))
    old.execute("INSERT INTO city (id, ai_type, seed, couple_rate, day) "
                "VALUES (?, 'autonomous', 1, 0.005, 3)", (CITY,))
    old.commit()
    old.close()

    conn = connect(path)
    ensure_city(conn, CITY, 1, "autonomous", now=100000)
    assert conn.execute("SELECT started_at FROM city").fetchone() == (100000 - 3 * 3600,)
