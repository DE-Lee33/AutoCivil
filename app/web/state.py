"""화면에 보여줄 마을 상태 조회. 읽기만 한다."""
import sqlite3

from app import config


def city_state(conn: sqlite3.Connection, city_id: str) -> dict | None:
    conn.execute("BEGIN")  # 날짜와 자원을 같은 시점에서 읽는다
    try:
        city = conn.execute("SELECT day, status FROM city WHERE id = ?", (city_id,)).fetchone()
        if city is None:
            return None
        (population,) = conn.execute(
            "SELECT COUNT(*) FROM resident WHERE city_id = ? AND death_day IS NULL", (city_id,)
        ).fetchone()
        stock = dict(conn.execute("SELECT type, amount FROM resource WHERE city_id = ?", (city_id,)))
    finally:
        conn.rollback()
    return {
        "city_id": city_id,
        "day": city[0],
        "status": city[1],
        "population": population,
        "resources": {
            kind: {"amount": stock.get(kind, 0) / config.RESOURCE_SCALE, "cap": cap}
            for kind, cap in config.STORAGE_CAP.items()
        },
    }
