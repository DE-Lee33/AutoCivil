-- AutoCivil 데이터 모델 v0.2 (SQLite)
-- 자원량은 1/100 단위 정수, 나이는 개월, day는 시뮬레이션 일수
-- 난수는 상태를 저장하지 않고 (city.seed, day, 용도)로 매번 생성
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS city (
  id          TEXT PRIMARY KEY,               -- CITY-0001
  planet_id   TEXT NOT NULL DEFAULT 'PLANET-0001',
  ai_type     TEXT NOT NULL CHECK (ai_type IN ('autonomous','cooperative')),
  seed        INTEGER NOT NULL,
  couple_rate REAL NOT NULL CHECK (couple_rate BETWEEN 0.001 AND 0.01),
  day         INTEGER NOT NULL DEFAULT 0,     -- 마지막으로 확정된 날
  started_at  INTEGER,                        -- 0일의 현실 시각(UTC epoch 초)
  status      TEXT NOT NULL DEFAULT 'alive' CHECK (status IN ('alive','extinct'))
);

CREATE TABLE IF NOT EXISTS resident (
  id            TEXT PRIMARY KEY,             -- RES-000001
  city_id       TEXT NOT NULL REFERENCES city(id),
  name          TEXT NOT NULL,
  sex           TEXT NOT NULL CHECK (sex IN ('F','M')),
  age_months    INTEGER NOT NULL CHECK (age_months >= 0),
  health        INTEGER NOT NULL DEFAULT 100 CHECK (health BETWEEN 0 AND 100),
  job           TEXT CHECK (job IN ('farm','water','wood','build','care')), -- NULL = 예비
  mother_id     TEXT REFERENCES resident(id), -- 비혈족 판정용
  father_id     TEXT REFERENCES resident(id),
  birth_day     INTEGER,                      -- 초기 주민은 NULL
  due_day       INTEGER,                      -- 임신 중일 때 출산 예정일
  pregnancy_father_id TEXT REFERENCES resident(id),
  death_day     INTEGER,                      -- NULL = 생존. 행은 삭제하지 않음
  death_cause   TEXT
);

CREATE TABLE IF NOT EXISTS couple (
  id         INTEGER PRIMARY KEY,
  city_id    TEXT NOT NULL REFERENCES city(id),
  female_id  TEXT NOT NULL REFERENCES resident(id),
  male_id    TEXT NOT NULL REFERENCES resident(id),
  formed_day INTEGER NOT NULL,
  ended_day  INTEGER                          -- 사별 시 기록
);
CREATE UNIQUE INDEX IF NOT EXISTS one_couple_f ON couple(female_id) WHERE ended_day IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS one_couple_m ON couple(male_id)   WHERE ended_day IS NULL;

CREATE TABLE IF NOT EXISTS building (
  id            TEXT PRIMARY KEY,             -- BLD-000001
  city_id       TEXT NOT NULL REFERENCES city(id),
  type          TEXT NOT NULL CHECK (type IN ('house','well','farm','lumberyard')),
  status        TEXT NOT NULL CHECK (status IN ('queued','building','done')),
  labor_done    INTEGER NOT NULL DEFAULT 0,   -- 인일
  queued_day    INTEGER NOT NULL,
  completed_day INTEGER
);

CREATE TABLE IF NOT EXISTS resource (
  city_id TEXT NOT NULL REFERENCES city(id),
  type    TEXT NOT NULL CHECK (type IN ('food','water','wood')),
  amount  INTEGER NOT NULL CHECK (amount >= 0),
  PRIMARY KEY (city_id, type)
);

CREATE TABLE IF NOT EXISTS event (
  id             TEXT PRIMARY KEY,            -- EVT-000001
  city_id        TEXT NOT NULL REFERENCES city(id),
  type           TEXT NOT NULL,
  start_day      INTEGER NOT NULL,
  end_day        INTEGER NOT NULL,
  cause_event_id TEXT REFERENCES event(id),
  detail         TEXT                         -- JSON
);

CREATE TABLE IF NOT EXISTS ai_decision (
  id        INTEGER PRIMARY KEY,
  city_id   TEXT NOT NULL REFERENCES city(id),
  day       INTEGER NOT NULL,
  source    TEXT NOT NULL CHECK (source IN ('llm','rule')),
  raw       TEXT,                             -- LLM 응답 원문(재현용)
  plan      TEXT,                             -- 실제 적용한 JSON
  rejected  TEXT,                             -- 거부 항목, 사유, 대체 행동
  called_at TEXT,                             -- LLM 현실 하루 6회 제한용(UTC)
  model         TEXT,                         -- 비용 계산용
  input_tokens  INTEGER,
  output_tokens INTEGER,
  latency_ms    INTEGER,
  fallback_reason TEXT                        -- 규칙 기반으로 대체한 경우의 사유
);

CREATE TABLE IF NOT EXISTS human_request (
  id           INTEGER PRIMARY KEY,
  city_id      TEXT NOT NULL REFERENCES city(id),
  type         TEXT NOT NULL CHECK (type IN ('ration','expand','wanderer')),
  created_day  INTEGER NOT NULL,
  expires_day  INTEGER NOT NULL,              -- created_day + 24
  options      TEXT NOT NULL,                 -- JSON: 선택지, 권장안, 임시 결정
  choice       TEXT,
  decided_by   TEXT CHECK (decided_by IN ('operator','expired')),
  resolved_day INTEGER                        -- NULL = 미해결. 72일 재요청 제한 기준
);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_request ON human_request(city_id, type) WHERE resolved_day IS NULL;

CREATE TABLE IF NOT EXISTS daily_report (
  city_id TEXT NOT NULL REFERENCES city(id),
  day     INTEGER NOT NULL,
  data    TEXT NOT NULL,                      -- JSON: 생산, 소비, 부패, 출생, 사망 등
  PRIMARY KEY (city_id, day)                  -- 같은 날 중복 처리 방지
);

CREATE TABLE IF NOT EXISTS world_state (
  city_id  TEXT NOT NULL REFERENCES city(id),
  day      INTEGER NOT NULL,
  snapshot TEXT NOT NULL,                     -- JSON
  PRIMARY KEY (city_id, day)
);
