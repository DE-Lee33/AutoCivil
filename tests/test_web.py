from fastapi.testclient import TestClient

from app.db import connect
from app.engine.scheduler import ensure_city
from app.main import app


def test_city_state_api(tmp_path, monkeypatch):
    path = str(tmp_path / "web.db")
    monkeypatch.setenv("DB_PATH", path)
    conn = connect(path)
    ensure_city(conn, "CITY-0001", 1, "autonomous", now=0)
    conn.close()
    client = TestClient(app)

    body = client.get("/api/city/CITY-0001").json()
    assert body["day"] == 0 and body["population"] == 20
    assert body["resources"]["food"] == {"amount": 200, "cap": 600}
    assert client.get("/api/city/CITY-9999").status_code == 404
    assert "text/html" in client.get("/").headers["content-type"]
