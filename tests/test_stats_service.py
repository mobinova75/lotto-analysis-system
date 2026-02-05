"""
통계 서비스 테스트
"""
import pytest
from app.services.data_service import DataService
from app.services.stats_service import StatisticsService
from unittest.mock import Mock, MagicMock


@pytest.fixture
def mock_data_service():
    """모의 데이터 서비스"""
    service = Mock(spec=DataService)

    # 샘플 데이터
    sample_draws = [
        {
            "draw_number": 1,
            "draw_date": "2002-12-07",
            "numbers": [10, 23, 29, 33, 37, 40],
            "bonus_number": 16,
            "first_prize_amount": 863604600,
            "first_prize_winners": 0,
            "total_sell_amount": 3681782000
        },
        {
            "draw_number": 2,
            "draw_date": "2002-12-14",
            "numbers": [9, 13, 21, 25, 32, 42],
            "bonus_number": 2,
            "first_prize_amount": 1028328800,
            "first_prize_winners": 1,
            "total_sell_amount": 4023048000
        }
    ]

    service.get_all_draws.return_value = sample_draws
    return service


@pytest.fixture
def stats_service(mock_data_service):
    """통계 서비스 픽스처"""
    return StatisticsService(mock_data_service)


def test_calculate_number_frequency(stats_service):
    """번호 빈도 계산 테스트"""
    frequency = stats_service.calculate_number_frequency()

    assert isinstance(frequency, dict)
    assert len(frequency) == 45  # 1-45번
    assert all(1 <= num <= 45 for num in frequency.keys())
    assert all(count >= 0 for count in frequency.values())


def test_get_most_frequent_numbers(stats_service):
    """최다 출현 번호 테스트"""
    most_frequent = stats_service.get_most_frequent_numbers(5)

    assert len(most_frequent) <= 5
    assert all("number" in item and "count" in item for item in most_frequent)

    # 내림차순 정렬 확인
    if len(most_frequent) > 1:
        for i in range(len(most_frequent) - 1):
            assert most_frequent[i]["count"] >= most_frequent[i + 1]["count"]


def test_get_least_frequent_numbers(stats_service):
    """최소 출현 번호 테스트"""
    least_frequent = stats_service.get_least_frequent_numbers(5)

    assert len(least_frequent) <= 5
    assert all("number" in item and "count" in item for item in least_frequent)

    # 오름차순 정렬 확인
    if len(least_frequent) > 1:
        for i in range(len(least_frequent) - 1):
            assert least_frequent[i]["count"] <= least_frequent[i + 1]["count"]


def test_analyze_odd_even_ratio(stats_service):
    """홀짝 비율 분석 테스트"""
    ratio = stats_service.analyze_odd_even_ratio()

    assert isinstance(ratio, dict)
    expected_keys = ["6:0", "5:1", "4:2", "3:3", "2:4", "1:5", "0:6"]
    assert all(key in ratio for key in expected_keys)
    assert all(count >= 0 for count in ratio.values())


def test_analyze_number_ranges(stats_service):
    """번호 구간 분석 테스트"""
    ranges = stats_service.analyze_number_ranges()

    assert isinstance(ranges, dict)
    expected_ranges = ["1-10", "11-20", "21-30", "31-40", "41-45"]
    assert all(r in ranges for r in expected_ranges)
    assert all(count >= 0 for count in ranges.values())


def test_analyze_consecutive_patterns(stats_service):
    """연속 번호 패턴 분석 테스트"""
    patterns = stats_service.analyze_consecutive_patterns()

    assert isinstance(patterns, dict)
    assert all(str(i) in patterns for i in range(6))
    assert all(count >= 0 for count in patterns.values())


def test_analyze_bonus_numbers(stats_service):
    """보너스 번호 분석 테스트"""
    bonus_freq = stats_service.analyze_bonus_numbers()

    assert isinstance(bonus_freq, dict)
    assert len(bonus_freq) == 45
    assert all(1 <= num <= 45 for num in bonus_freq.keys())


def test_get_statistics_summary(stats_service):
    """전체 통계 요약 테스트"""
    summary = stats_service.get_statistics_summary()

    assert "total_draws" in summary
    assert "number_frequency" in summary
    assert "most_frequent" in summary
    assert "least_frequent" in summary
    assert "consecutive_patterns" in summary
    assert "odd_even_ratio" in summary
    assert "number_ranges" in summary
    assert "bonus_frequency" in summary

    assert summary["total_draws"] == 2
