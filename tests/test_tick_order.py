import pytest

# 하루 처리 순서별 테스트 항목 (1주차). 구현하면서 skip을 제거한다.


@pytest.mark.skip(reason="미구현")
def test_expire_requests_01():
    """만료된 요청은 AI 권장안으로 확정된다."""


@pytest.mark.skip(reason="미구현")
def test_roll_events_02():
    """같은 사건이 진행 중이면 다시 발생하지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_apply_plan_03():
    """노동 가능 인구를 넘는 직업 배정은 거부하고 이전 계획을 유지한다."""


@pytest.mark.skip(reason="미구현")
def test_apply_plan_04():
    """시설 정원 초과 인원은 예비로 전환한다."""


@pytest.mark.skip(reason="미구현")
def test_apply_plan_05():
    """범위 밖 배급량은 해당 값만 거부한다."""


@pytest.mark.skip(reason="미구현")
def test_produce_06():
    """저장 상한을 넘지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_produce_07():
    """가뭄이면 식량과 물 생산이 50%다."""


@pytest.mark.skip(reason="미구현")
def test_construct_08():
    """목재나 노동력이 부족하면 대기열에 남는다."""


@pytest.mark.skip(reason="미구현")
def test_consume_and_spoil_09():
    """재고는 음수가 되지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_consume_and_spoil_10():
    """식량은 하루 1% 부패한다."""


@pytest.mark.skip(reason="미구현")
def test_update_residents_11():
    """건강 0이면 사망 처리하고 기록은 남긴다."""


@pytest.mark.skip(reason="미구현")
def test_update_residents_12():
    """빈 주거가 없으면 임신하지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_update_residents_13():
    """배급 1 미만이면 건강이 회복되지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_check_requests_14():
    """같은 유형의 미해결 요청은 중복 생성하지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_check_requests_15():
    """처리 후 72일 안에는 다시 묻지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_check_requests_16():
    """자율형은 중대만 묻는다."""


@pytest.mark.skip(reason="미구현")
def test_save_state_and_report_17():
    """같은 도시와 날짜는 두 번 저장되지 않는다."""


@pytest.mark.skip(reason="미구현")
def test_save_state_and_report_18():
    """중간에 실패하면 하루 전체가 롤백된다."""
