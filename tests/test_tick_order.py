import json
import sqlite3

import pytest

from app.db import connect
from app.engine.start import create_city
from app.engine.tick import run_day

CITY = "CITY-0001"


def make():
    conn = connect(":memory:")
    create_city(conn, CITY, 1, "autonomous")
    return conn


def stock(conn):
    return dict(conn.execute("SELECT type, amount FROM resource"))


def set_stock(conn, **amounts):
    with conn:
        conn.executemany("UPDATE resource SET amount = ? WHERE type = ?",
                         [(v, k) for k, v in amounts.items()])


def report(conn, day):
    (data,) = conn.execute("SELECT data FROM daily_report WHERE day = ?", (day,)).fetchone()
    return json.loads(data)

# 하루 처리 순서별 테스트 항목 (1주차). 구현하면서 skip을 제거한다.


@pytest.mark.skip(reason="미구현")
def test_expire_requests_01():
    """만료된 요청은 AI 권장안으로 확정된다."""


@pytest.mark.skip(reason="미구현")
def test_roll_events_02():
    """같은 사건이 진행 중이면 다시 발생하지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_apply_plan_03():
    """노동 가능 인구를 넘는 직업 배정은 거부하고 이전 계획을 유지한다."""


@pytest.mark.skip(reason="미구현")
def test_apply_plan_04():
    """시설 정원 초과 인원은 예비로 전환한다."""


@pytest.mark.skip(reason="미구현")
def test_apply_plan_05():
    """범위 밖 배급량은 해당 값만 거부한다."""


def test_produce_06():
    """저장 상한을 넘지 않는다."""
    conn = make()
    set_stock(conn, food=60000, water=10000, wood=20000)
    run_day(conn, CITY)
    assert report(conn, 1)["discarded"] == {"food": 2800, "water": 2400, "wood": 600}
    # 상한까지 채운 뒤 소비(20)와 부패(1%)
    assert stock(conn) == {"food": 57420, "water": 8000, "wood": 20000}


@pytest.mark.skip(reason="미구현")
def test_produce_07():
    """가뭄이면 식량과 물 생산이 50%다."""


@pytest.mark.skip(reason="미구현")
def test_construct_08():
    """목재나 노동력이 부족하면 대기열에 남는다."""


def test_consume_and_spoil_09():
    """재고는 음수가 되지 않는다."""
    conn = make()
    with conn:
        conn.execute("UPDATE resident SET job = NULL")  # 생산 없음
    set_stock(conn, food=500, water=0)
    run_day(conn, CITY)
    assert stock(conn) == {"food": 0, "water": 0, "wood": 5000}
    assert report(conn, 1)["shortage"] == {"food": 1500, "water": 2000}


def test_consume_and_spoil_10():
    """식량은 하루 1% 부패한다."""
    conn = make()
    run_day(conn, CITY)
    # 식량 200 + 28 - 20 = 208, 부패 2.08
    assert report(conn, 1)["spoiled"] == {"food": 208}
    assert stock(conn) == {"food": 20592, "water": 6400, "wood": 5600}


@pytest.mark.skip(reason="미구현")
def test_update_residents_11():
    """건강 0이면 사망 처리하고 기록은 남긴다."""


@pytest.mark.skip(reason="미구현")
def test_update_residents_12():
    """빈 주거가 없으면 임신하지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_update_residents_13():
    """배급 1 미만이면 건강이 회복되지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_check_requests_14():
    """같은 유형의 미해결 요청은 중복 생성하지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_check_requests_15():
    """처리 후 72일 안에는 다시 묻지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_check_requests_16():
    """자율형은 중대만 묻는다."""


def test_save_state_and_report_17():
    """같은 도시와 날짜는 두 번 저장되지 않는다."""
    conn = make()
    with conn:
        conn.execute("INSERT INTO daily_report VALUES (?, 1, '{}')", (CITY,))
    before = list(conn.iterdump())
    with pytest.raises(sqlite3.IntegrityError):
        run_day(conn, CITY)
    assert list(conn.iterdump()) == before


def test_save_state_and_report_18():
    """중간에 실패하면 하루 전체가 롤백된다."""
    conn = make()
    conn.execute("CREATE TRIGGER fail BEFORE UPDATE OF day ON city "
                 "BEGIN SELECT RAISE(ABORT, 'boom'); END")  # 마지막 쓰기에서 실패
    before = list(conn.iterdump())
    with pytest.raises(sqlite3.IntegrityError):
        run_day(conn, CITY)
    assert list(conn.iterdump()) == before


def test_days_advance_and_repeat_identically():
    a, b = make(), make()
    for expected in range(1, 31):
        assert run_day(a, CITY) == expected
        run_day(b, CITY)
    assert a.execute("SELECT day FROM city").fetchone() == (30,)
    assert list(a.iterdump()) == list(b.iterdump())


def test_workers_over_capacity_do_not_produce():
    conn = make()
    with conn:
        conn.execute("UPDATE resident SET job = 'water'")  # 우물 정원 4명
    run_day(conn, CITY)
    assert report(conn, 1)["produced"] == {"food": 0, "water": 3200, "wood": 0}
