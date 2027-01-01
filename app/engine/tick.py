"""하루 처리. 순서는 8주판 5절을 따른다.

현재 구현 범위: 생산 → 소비와 부패 → 저장. 나머지 단계는 아직 건너뛴다.
"""
import json
import random
import sqlite3
from fractions import Fraction

from app import config

STEPS = (
    "expire_requests",
    "roll_events",
    "apply_plan",
    "produce",
    "construct",
    "consume_and_spoil",
    "update_residents",
    "check_requests",
    "save_state_and_report",
)

# 직업 → (일하는 시설, 생산 자원, config.PRODUCTION 키)
WORKPLACES = {
    "farm": ("farm", "food", "farm"),
    "water": ("well", "water", "water"),
    "wood": ("lumberyard", "wood", "wood"),
}


def day_rng(seed: int, day: int) -> random.Random:
    """날짜별 난수. 재시작하거나 따라잡기를 해도 같은 결과가 나온다."""
    return random.Random(f"{seed}:{day}")


def _produce(conn: sqlite3.Connection, city_id: str, stock: dict) -> tuple[dict, dict]:
    """노동 가능 인원 중 시설 정원까지만 생산한다. 저장 상한 초과분은 버린다."""
    min_age, max_age = config.WORKING_AGE
    workers = dict(conn.execute(
        "SELECT job, COUNT(*) FROM resident "
        "WHERE city_id = ? AND death_day IS NULL AND age_months BETWEEN ? AND ? "
        "GROUP BY job",
        (city_id, min_age * 12, max_age * 12 + 11),
    ))
    facilities = dict(conn.execute(
        "SELECT type, COUNT(*) FROM building WHERE city_id = ? AND status = 'done' GROUP BY type",
        (city_id,),
    ))

    produced, discarded = {}, {}
    for job, (building, resource, rate_key) in WORKPLACES.items():
        slots = facilities.get(building, 0) * config.FACILITY_CAPACITY[building]
        amount = (min(workers.get(job, 0), slots)
                  * config.PRODUCTION[rate_key] * config.RESOURCE_SCALE)
        total = stock[resource] + amount
        stock[resource] = min(total, config.STORAGE_CAP[resource] * config.RESOURCE_SCALE)
        produced[resource] = amount
        discarded[resource] = total - stock[resource]
    return produced, discarded


def _consume_and_spoil(conn: sqlite3.Connection, city_id: str, stock: dict) -> tuple[dict, dict, int]:
    """재고만큼만 소비한 뒤 남은 식량을 부패시킨다."""
    (population,) = conn.execute(
        "SELECT COUNT(*) FROM resident WHERE city_id = ? AND death_day IS NULL", (city_id,)
    ).fetchone()

    consumed, shortage = {}, {}
    for resource, per_person in config.CONSUMPTION.items():
        need = population * per_person * config.RESOURCE_SCALE
        consumed[resource] = min(need, stock[resource])
        shortage[resource] = need - consumed[resource]
        stock[resource] -= consumed[resource]

    # 부패량은 1/100 단위에서 버림. 부동소수 오차를 피하려고 분수로 계산한다.
    spoiled = int(stock["food"] * Fraction(str(config.FOOD_SPOILAGE_RATE)))
    stock["food"] -= spoiled
    return consumed, shortage, spoiled


def run_day(conn: sqlite3.Connection, city_id: str, until: int | None = None) -> int | None:
    """도시의 하루를 진행하고 확정한 날짜를 돌려준다. 실패하면 하루 전체를 취소한다.

    until까지 이미 진행했으면 아무것도 바꾸지 않고 None을 돌려준다.
    """
    # 읽기 전에 쓰기 잠금을 잡아, 동시에 실행돼도 같은 재고를 두 번 읽지 않게 한다.
    conn.execute("BEGIN IMMEDIATE")
    try:
        row = conn.execute("SELECT day, status FROM city WHERE id = ?", (city_id,)).fetchone()
        if row is None:
            raise ValueError(f"없는 도시: {city_id}")
        if row[1] != "alive":
            raise ValueError(f"종료된 도시: {city_id}")
        if until is not None and row[0] >= until:  # 잠금 안에서 확인해야 앞서가지 않는다
            conn.rollback()
            return None
        day = row[0] + 1

        stock = dict(conn.execute("SELECT type, amount FROM resource WHERE city_id = ?", (city_id,)))
        produced, discarded = _produce(conn, city_id, stock)
        consumed, shortage, spoiled = _consume_and_spoil(conn, city_id, stock)

        conn.executemany(
            "UPDATE resource SET amount = ? WHERE city_id = ? AND type = ?",
            [(amount, city_id, kind) for kind, amount in stock.items()],
        )
        # 수치는 모두 1/100 단위 정수
        report = {
            "produced": produced,
            "discarded": discarded,
            "consumed": consumed,
            "shortage": shortage,
            "spoiled": {"food": spoiled},
            "stock": stock,
        }
        conn.execute(
            "INSERT INTO daily_report (city_id, day, data) VALUES (?, ?, ?)",
            (city_id, day, json.dumps(report, sort_keys=True)),
        )
        conn.execute("UPDATE city SET day = ? WHERE id = ?", (day, city_id))
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    return day
