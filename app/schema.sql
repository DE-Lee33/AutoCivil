PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS city (
  id TEXT PRIMARY KEY,
  planet_id TEXT NOT NULL,
  ai_type TEXT NOT NULL CHECK (ai_type IN ('autonomous','cooperative')),
  seed INTEGER NOT NULL,
  day INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS resident (
  id TEXT PRIMARY KEY,
  city_id TEXT NOT NULL REFERENCES city(id),
  name TEXT NOT NULL,
  sex TEXT NOT NULL,
  age_months INTEGER NOT NULL,
  health INTEGER NOT NULL,
  job TEXT NOT NULL,
  spouse_id TEXT REFERENCES resident(id),
  pregnant_since INTEGER,
  born_day INTEGER,
  died_day INTEGER            -- 사망해도 행은 삭제하지 않는다
);
CREATE TABLE IF NOT EXISTS building (
  id TEXT PRIMARY KEY,
  city_id TEXT NOT NULL REFERENCES city(id),
  type TEXT NOT NULL,
  labor_done INTEGER NOT NULL DEFAULT 0,
  completed_day INTEGER
);
CREATE TABLE IF NOT EXISTS resource (
  city_id TEXT NOT NULL REFERENCES city(id),
  type TEXT NOT NULL,
  amount REAL NOT NULL CHECK (amount >= 0),
  PRIMARY KEY (city_id, type)
);
CREATE TABLE IF NOT EXISTS event (
  id TEXT PRIMARY KEY,
  city_id TEXT NOT NULL REFERENCES city(id),
  type TEXT NOT NULL,
  start_day INTEGER NOT NULL,
  end_day INTEGER,
  cause_event_id TEXT REFERENCES event(id),
  detail_json TEXT
);
CREATE TABLE IF NOT EXISTS ai_decision (
  id INTEGER PRIMARY KEY,
  city_id TEXT NOT NULL REFERENCES city(id),
  day INTEGER NOT NULL,
  raw_response TEXT,
  applied_json TEXT,
  rejections_json TEXT
);
CREATE TABLE IF NOT EXISTS human_request (
  id INTEGER PRIMARY KEY,
  city_id TEXT NOT NULL REFERENCES city(id),
  type TEXT NOT NULL,
  importance TEXT NOT NULL,
  created_day INTEGER NOT NULL,
  expires_at TEXT NOT NULL,
  options_json TEXT NOT NULL,
  recommendation TEXT NOT NULL,
  provisional TEXT,
  decision TEXT,
  decided_by TEXT             -- 'human' | 'ai' | NULL(대기)
);
-- 도시·날짜 유일 제약으로 같은 날의 중복 실행을 막는다
CREATE TABLE IF NOT EXISTS daily_report (
  city_id TEXT NOT NULL REFERENCES city(id),
  day INTEGER NOT NULL,
  report_json TEXT NOT NULL,
  UNIQUE (city_id, day)
);
CREATE TABLE IF NOT EXISTS world_state (
  city_id TEXT NOT NULL REFERENCES city(id),
  day INTEGER NOT NULL,
  state_json TEXT NOT NULL,
  UNIQUE (city_id, day)
);
