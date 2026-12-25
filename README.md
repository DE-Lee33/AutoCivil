# AUTONOMOUS CIVILIZATION

AI 통치자가 운영하는 마을을 누구나 지켜보는 자율 문명 시뮬레이션. 현재 범위는 [8주 축소판](docs/plan-8weeks.pdf)이며, 전체 설계는 [v1.1](docs/design-v1.1.pdf)입니다.

## 원칙
- AI는 제안하고, 엔진이 검증하고 적용합니다.
- 하루 처리는 하나의 DB 트랜잭션입니다. LLM 호출은 트랜잭션 밖에서 합니다.
- 같은 상태·행동·시드는 같은 결과를 냅니다.

## 실행
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload    # http://127.0.0.1:8000/health
pytest
```

## 구조
| 경로 | 내용 |
|---|---|
| `app/config.py` | 8주판 수치 규칙 (4주차 조정 대상) |
| `app/schema.sql` | SQLite 테이블 |
| `app/engine/` | 하루 처리, 시작 상태 |
| `app/ai/` | 행동 계획 형식과 검증 |
| `app/web/` | 대시보드 (2주차) |
| `tests/` | 1주차 테스트 항목 |
| `docs/open-questions.md` | 확정이 필요한 사항 |

## 상태
1주차: 뼈대만 있습니다. 시뮬레이션 로직은 아직 구현하지 않았습니다.
