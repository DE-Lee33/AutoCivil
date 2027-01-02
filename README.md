# AUTONOMOUS CIVILIZATION

AI 통치자가 운영하는 마을을 누구나 지켜보는 자율 문명 시뮬레이션.
배포(30일 trial 상태) https://autocivil-production.up.railway.app/city/CITY-0001

## 원칙
- AI는 제안하고, 엔진이 검증하고 적용합니다.
- 하루 처리는 하나의 DB 트랜잭션입니다. LLM 호출은 트랜잭션 밖에서 합니다.
- 같은 상태·행동·시드는 같은 결과를 냅니다.

## 실행
```bash
python -m venv .venv && .venv\Scripts\activate # macOS, Linux는 source .venv/bin/activate
pip install -r requirements.txt
python -m pytest

cp .env.example .env
uvicorn app.main:app --reload --env-file .env    # http://127.0.0.1:8000/health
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

## 문서
개발기록 https://app.notion.com/p/AUTONOMOUS-CIVILIZATION-44141a2e0ed6817d965dfbdf4ac3cca4?source=copy_link

