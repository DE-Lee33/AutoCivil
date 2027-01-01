"""8주 축소판 수치 규칙. 모두 검증 전 초깃값이며 4주차에 조정한다."""

CONSUMPTION = {"food": 1, "water": 1}                 # 1인 하루
PRODUCTION = {"farm": 4, "water": 8, "wood": 2}       # 노동자 1인 하루
FACILITY_CAPACITY = {"farm": 8, "well": 4, "lumberyard": 4}
STORAGE_CAP = {"food": 600, "water": 100, "wood": 200}
FOOD_SPOILAGE_RATE = 0.01
HEALTH = {"max": 100, "no_food": -10, "no_water": -25, "satisfied": 5}
MONTHS_PER_DAY = 1
WORKING_AGE = (15, 65)
HOUSE_CAPACITY = 4
BIRTH = {"daily_chance": 0.03, "food_days_required": 10, "pregnancy_days": 9,
         "mother_age": (20, 45)}                        # 만 나이, 46세부터 불가
OLD_AGE = {"from_age": 60, "daily_chance": 0.005}     # 연령별 증가폭은 미정
BUILD_COST = {  # (목재, 인일)
    "house": (30, 12), "well": (15, 6), "farm": (20, 8), "lumberyard": (20, 8),
}
EVENTS = {
    "drought": {"chance": 0.01, "days": 10, "food": 0.5, "water": 0.5},
    "good_harvest": {"chance": 0.01, "days": 10, "food": 1.5},
    "epidemic": {"chance": 0.005, "days": 5, "health": -8, "health_with_care": -4},
}
START_JOBS = {"farm": 7, "water": 3, "wood": 3, "build": 3, "care": 1, "reserve": 3}
START_STOCK = {"food": 200, "water": 60, "wood": 50}
START_BUILDINGS = {"house": 5, "well": 1, "farm": 1, "lumberyard": 1}
REQUEST_EXPIRY_DAYS = 24                                # 시뮬레이션 일수
REQUEST_COOLDOWN_DAYS = 72
DAY_SECONDS = 3600              # 현실 1시간 = 1일
TICK_CHECK_SECONDS = 60         # 밀린 날짜를 확인하는 간격
LLM_PERIOD_DAYS = 7
LLM_MAX_CALLS_PER_REAL_DAY = 6
REQUEST_LEAD_DAYS = 30          # 식량 예상 고갈이 이 일수 이하면 배급 요청
START_COUPLES = 3               # 20명의 30%(6명)
COUPLE = {"min_age": 18, "daily_rate": (0.001, 0.01)}   # 마을 시드로 범위 안에서 결정
RESOURCE_SCALE = 100                                    # DB에는 1/100 단위 정수, 버림
EXPAND_FOOD_MARGIN = 1.2                                # 생산 < 소비 x 1.2면 여유 부족
BALANCE_TARGET = {"seeds": 100, "min_survivors": 95, "days": 1000}
