"""
로또 API 클라이언트 테스트
"""
import pytest
import asyncio
from app.core.lotto_client import LottoAPIClient
from app.core.exceptions import DrawNotFoundError, NetworkError


@pytest.fixture
def client():
    """로또 클라이언트 픽스처"""
    return LottoAPIClient()


@pytest.mark.asyncio
async def test_fetch_draw_success(client):
    """정상적인 회차 조회 테스트"""
    # 1회차 조회 (반드시 존재)
    draw = await client.fetch_draw(1)

    assert draw is not None
    assert draw["draw_number"] == 1
    assert len(draw["numbers"]) == 6
    assert all(1 <= num <= 45 for num in draw["numbers"])
    assert 1 <= draw["bonus_number"] <= 45
    assert "draw_date" in draw


@pytest.mark.asyncio
async def test_fetch_draw_not_found(client):
    """존재하지 않는 회차 조회 테스트"""
    # 매우 큰 회차 번호 (존재하지 않음)
    with pytest.raises(DrawNotFoundError):
        await client.fetch_draw(99999)


@pytest.mark.asyncio
async def test_fetch_latest_draw_number(client):
    """최신 회차 번호 조회 테스트"""
    latest = await client.fetch_latest_draw_number()

    assert latest > 0
    assert latest >= 1000  # 현재 1000회 이상


@pytest.mark.asyncio
async def test_fetch_range(client):
    """범위 조회 테스트"""
    # 1-5회차 조회
    draws = await client.fetch_range(1, 5, batch_size=2)

    assert len(draws) == 5
    assert draws[0]["draw_number"] == 1
    assert draws[4]["draw_number"] == 5


@pytest.mark.asyncio
async def test_response_validation(client):
    """응답 검증 테스트"""
    draw = await client.fetch_draw(1)

    # 필수 필드 확인
    required_fields = [
        "draw_number", "draw_date", "numbers",
        "bonus_number", "first_prize_amount",
        "first_prize_winners", "total_sell_amount"
    ]

    for field in required_fields:
        assert field in draw


def test_client_initialization():
    """클라이언트 초기화 테스트"""
    client = LottoAPIClient()

    assert client.base_url is not None
    assert client.timeout > 0
    assert client.max_retries > 0
    assert client.rate_limit_delay > 0
