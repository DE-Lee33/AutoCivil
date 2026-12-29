import sqlite3

import pytest

from app.db import connect
from app.engine.start import create_city


def make(seed=1):
    conn = connect(":memory:")
    create_city(conn, "CITY-0001", seed, "autonomous")
    return conn


def rows(conn, sql):
    return conn.execute(sql).fetchall()


def test_start_counts():
    conn = make()
    assert rows(conn, "SELECT COUNT(*) FROM resident") == [(20,)]
    assert rows(conn, "SELECT COUNT(*) FROM couple") == [(3,)]
    assert rows(conn, "SELECT COUNT(*) FROM building WHERE status='done'") == [(8,)]
    assert dict(rows(conn, "SELECT type, amount FROM resource")) == {
        "food": 20000, "water": 6000, "wood": 5000}
    assert dict(rows(conn, "SELECT IFNULL(job,'reserve'), COUNT(*) FROM resident GROUP BY job")) == {
        "farm": 7, "water": 3, "wood": 3, "build": 3, "care": 1, "reserve": 3}


def test_same_seed_same_city():
    assert list(make(7).iterdump()) == list(make(7).iterdump())
    assert list(make(7).iterdump()) != list(make(8).iterdump())


def test_second_city_gets_new_ids():
    conn = make()
    create_city(conn, "CITY-0002", 2, "cooperative")
    assert rows(conn, "SELECT COUNT(DISTINCT id) FROM resident") == [(40,)]


def test_duplicate_city_changes_nothing():
    conn = make()
    before = list(conn.iterdump())
    with pytest.raises(sqlite3.IntegrityError):
        create_city(conn, "CITY-0001", 1, "autonomous")
    assert list(conn.iterdump()) == before
