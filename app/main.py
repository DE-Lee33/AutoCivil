import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse

from app import config
from app.db import connect
from app.engine.scheduler import catch_up, ensure_city
from app.web.state import city_state

CITY_ID = "CITY-0001"
PAGE = Path(__file__).with_name("web") / "index.html"
log = logging.getLogger("uvicorn.error")


def tick_once() -> int:
    day_seconds = int(os.getenv("DAY_SECONDS", config.DAY_SECONDS))
    conn = connect()  # SQLite 연결은 만든 스레드에서만 쓴다
    try:
        ensure_city(conn, CITY_ID, int(os.getenv("CITY_SEED", "1")),
                    os.getenv("AI_TYPE", "cooperative"), day_seconds=day_seconds)
        return catch_up(conn, CITY_ID, day_seconds=day_seconds)
    finally:
        conn.close()


async def tick_forever() -> None:
    while True:
        try:
            done = await asyncio.to_thread(tick_once)
            if done:
                log.info("%d일 진행", done)
        except Exception:  # 한 번 실패해도 다음 확인 때 다시 시도한다
            log.exception("하루 처리 실패")
        await asyncio.sleep(config.TICK_CHECK_SECONDS)


@asynccontextmanager
async def lifespan(_: FastAPI):
    task = asyncio.create_task(tick_forever())
    yield
    task.cancel()


app = FastAPI(title="Autonomous Civilization", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def home() -> RedirectResponse:
    return RedirectResponse(f"/city/{CITY_ID}")


@app.get("/city/{city_id}")
def city_page(city_id: str) -> FileResponse:
    return FileResponse(PAGE)


@app.get("/api/city/{city_id}")
def city_api(city_id: str) -> dict:
    conn = connect()
    try:
        state = city_state(conn, city_id)
    finally:
        conn.close()
    if state is None:
        raise HTTPException(404, "없는 마을")
    return state
