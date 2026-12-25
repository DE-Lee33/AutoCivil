"""하루 처리. 순서는 8주판 5절을 따른다."""
import random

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


def day_rng(seed: int, day: int) -> random.Random:
    """날짜별 난수. 재시작하거나 따라잡기를 해도 같은 결과가 나온다."""
    return random.Random(f"{seed}:{day}")


def run_day(conn, city_id: str) -> None:
    raise NotImplementedError("3주차에 구현")
