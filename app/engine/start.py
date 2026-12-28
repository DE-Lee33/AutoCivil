"""시작 상태 생성. 8주판 3절을 따르며, 같은 시드는 같은 마을을 만든다."""
import random
import sqlite3

from app import config

FEMALE_NAMES = ("서연", "지우", "하은", "수아", "지민", "채원", "예린", "다인", "소율", "유나")
MALE_NAMES = ("민준", "서준", "도윤", "예준", "시우", "하준", "주원", "지호", "건우", "현우")


def _next_number(conn: sqlite3.Connection, table: str) -> int:
    """ID는 도시가 달라도 겹치지 않고 재사용하지 않는다."""
    row = conn.execute(f"SELECT MAX(CAST(substr(id, 5) AS INTEGER)) FROM {table}").fetchone()
    return (row[0] or 0) + 1


def create_city(conn: sqlite3.Connection, city_id: str, seed: int, ai_type: str) -> None:
    rng = random.Random(f"{seed}:init")
    with conn:  # 중간에 실패하면 전부 롤백
        conn.execute(
            "INSERT INTO city (id, ai_type, seed, couple_rate) VALUES (?, ?, ?, ?)",
            (city_id, ai_type, seed, rng.uniform(*config.COUPLE["daily_rate"])),
        )

        jobs = [job for job, count in config.START_JOBS.items() for _ in range(count)]
        rng.shuffle(jobs)
        sexes = ["F"] * 10 + ["M"] * 10
        names = list(FEMALE_NAMES + MALE_NAMES)

        first = _next_number(conn, "resident")
        ids = {"F": [], "M": []}
        for i, (sex, name, job) in enumerate(zip(sexes, names, jobs)):
            resident_id = f"RES-{first + i:06d}"
            ids[sex].append(resident_id)
            conn.execute(
                "INSERT INTO resident (id, city_id, name, sex, age_months, job) VALUES (?, ?, ?, ?, ?, ?)",
                (resident_id, city_id, name, sex, rng.randint(18 * 12, 40 * 12 + 11),
                 None if job == "reserve" else job),
            )

        females = rng.sample(ids["F"], config.START_COUPLES)
        males = rng.sample(ids["M"], config.START_COUPLES)
        conn.executemany(
            "INSERT INTO couple (city_id, female_id, male_id, formed_day) VALUES (?, ?, ?, 0)",
            [(city_id, f, m) for f, m in zip(females, males)],
        )

        conn.executemany(
            "INSERT INTO resource (city_id, type, amount) VALUES (?, ?, ?)",
            [(city_id, kind, amount * config.RESOURCE_SCALE)
             for kind, amount in config.START_STOCK.items()],
        )

        types = [t for t, count in config.START_BUILDINGS.items() for _ in range(count)]
        first = _next_number(conn, "building")
        conn.executemany(
            "INSERT INTO building (id, city_id, type, status, queued_day, completed_day) "
            "VALUES (?, ?, ?, 'done', 0, 0)",
            [(f"BLD-{first + i:06d}", city_id, t) for i, t in enumerate(types)],
        )
