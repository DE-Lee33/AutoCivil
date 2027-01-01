"""자동 진행. 경과한 현실 시간으로 목표 날짜를 구하고, 밀린 날을 순서대로 처리한다."""
import sqlite3
import time

from app import config
from app.engine.start import create_city
from app.engine.tick import run_day


def ensure_city(conn: sqlite3.Connection, city_id: str, seed: int, ai_type: str,
                now: float | None = None, day_seconds: int = config.DAY_SECONDS) -> None:
    """도시가 없으면 만든다. 기준 시각이 없으면 현재 날짜에 맞춰 채운다."""
    now = int(time.time() if now is None else now)
    if conn.execute("SELECT 1 FROM city WHERE id = ?", (city_id,)).fetchone() is None:
        create_city(conn, city_id, seed, ai_type)
    with conn:
        conn.execute(
            "UPDATE city SET started_at = ? - day * ? WHERE id = ? AND started_at IS NULL",
            (now, day_seconds, city_id),
        )


def catch_up(conn: sqlite3.Connection, city_id: str, now: float | None = None,
             day_seconds: int = config.DAY_SECONDS) -> int:
    """목표 날짜까지 진행하고 처리한 일수를 돌려준다."""
    now = time.time() if now is None else now
    started_at, status = conn.execute(
        "SELECT started_at, status FROM city WHERE id = ?", (city_id,)
    ).fetchone()
    if status != "alive":
        return 0
    target = int(now - started_at) // day_seconds
    done = 0
    while run_day(conn, city_id, until=target) is not None:
        done += 1
    return done
