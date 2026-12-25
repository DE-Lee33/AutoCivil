from fastapi.testclient import TestClient

from app.ai.plan import Plan
from app.db import connect
from app.engine.tick import STEPS, day_rng
from app.main import app


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_schema_loads():
    conn = connect(":memory:")
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"city", "resident", "daily_report", "world_state"} <= names


def test_day_rng_is_reproducible():
    assert day_rng(1, 5).random() == day_rng(1, 5).random()


def test_step_count():
    assert len(STEPS) == 9


def test_sample_plan_is_valid():
    Plan.model_validate({
        "jobs": {"farm": 7, "water": 3, "wood": 3, "build": 3, "care": 1},
        "build_queue": ["house"], "ration": 1.0, "reason": "주거 여유 없음",
    })
