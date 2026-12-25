"""LLM 행동 계획 형식. 형식 오류나 허용하지 않은 키는 규칙 기반 계획으로 대체한다."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, NonNegativeInt


class Jobs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    farm: NonNegativeInt
    water: NonNegativeInt
    wood: NonNegativeInt
    build: NonNegativeInt
    care: NonNegativeInt


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    jobs: Jobs
    build_queue: list[Literal["house", "well", "farm", "lumberyard"]]
    ration: float = Field(ge=0.5, le=1.0)
    reason: str = Field(min_length=1)

# TODO(5주차): 8주판 6절의 부분 거부.
# 인원 초과는 직업 배정만 거부, 배급 범위 오류는 해당 값만 거부해야 한다.
# 위 모델을 그대로 쓰면 계획 전체가 거부되므로 항목별 검증으로 바꿔야 한다.
